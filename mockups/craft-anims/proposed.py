"""Crafting, Fletching, Inscription and Herblore: work-scene animation rework mockup (current vs proposed).

Proposed: the worker stands in front of the station and the tool touches the work: knife strokes on the piece with
curls of wood peeling off (Crafting), a stave shaved, a feather set on and the arrow sighted (Fletching), the quill
dipped in the ink pot and written across the tablet, the stroke staying on it (Inscription), the paddle stirring in
the cauldron, a swirl on the brew, a herb dropped in (Herblore). The body dips on every stroke.
Same 7-frame contract as every verb: frames 0-4 run with the action's progress, 5 lands on completion, 6 recovers.
Run: python3 mockups/craft-anims/proposed.py   (writes PNGs/GIFs next to this file)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
from art import wardrobe  # noqa: E402
from artgen import hexc, shade, OUTLINE  # noqa: E402

A = os.path.join(HERE, "../../Assets/Resources/Art/Anim")
W, X0, OFF = 84, 8, 22          # scene crop width, worker x, target offset (TREE_OFFSET)
LOOK = anim.LOOKS["player"]
SKIN, CLOTH = hexc(LOOK["skin"]), hexc(LOOK["cloth"])
STEEL = hexc(anim.AXE_METALS["bronze"])
WOOD, CURL, CURL2 = hexc("#7a5130"), hexc("#f4e2b8"), hexc("#d9b77c")
QUILL, INKC = hexc("#efe8da"), hexc("#1c2340")

SKILLS = [  # skill, verb, node shown, its frame keys
    ("crafting", "carve", "craft_blank_staff_oak"),
    ("fletching", "fletch", "fletch_arrow_bronze"),
    ("inscription", "inscribe", "inscribe_air"),
    ("herblore", "brew", "brew_mint_mending"),
]


def strip(n):
    s = Image.open(os.path.join(A, n + ".png")).convert("RGBA")
    h = s.height
    return [s.crop((i * h, 0, i * h + h, h)) for i in range(s.width // h)]


def N(x, y):
    """Scene px -> the worker frame's 0..1 canvas."""
    return ((x - X0) / 48.0, y / 48.0)


def arm(c, hand, bob, far=False):
    sx, sy = N(X0 + 0.36 * 48, 0.60 * 48 + bob)
    hx, hy = N(*hand)
    skin = shade(SKIN, 0.8) if far else SKIN
    sl = shade(wardrobe.sleeve(CLOTH), 0.8) if far else wardrobe.sleeve(CLOTH)
    c.line([(sx, sy), (hx, hy)], skin, 0.06)
    c.line([(sx, sy), (sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45)], sl, 0.07)


def hand(c, p, far=False):
    x, y = N(*p)
    c.circle(x, y, 0.03, shade(SKIN, 0.8) if far else SKIN)


def seg(c, a, b, col, w):
    c.line([N(*a), N(*b)], col, w)


def worker(bob, off_hand, main_hand, tool):
    """The body (anim.player_pose without its arm), the far arm, the near arm and what it holds (tool(c))."""
    body = anim.player_pose(0, bob, "player", None, "chop", arm=False)

    def draw(c):
        if off_hand:
            arm(c, off_hand, bob, far=True)
            hand(c, off_hand, far=True)
        body(c)
        arm(c, main_hand, bob)
        tool(c)
        hand(c, main_hand)
    return anim.render48(draw)


# ---- Crafting: knife strokes along the piece on the bench, curls peel off, then a firm cut ----
#   (hand, knife tip, bob, curl: None / (x, y) flying, pile on the bench)
CARVE = [((36, 29), (41, 30), 0, None, 0),
         ((39, 30), (45, 31), 1, (45, 28), 0),
         ((36, 28), (41, 28), 0, (43, 31), 1),
         ((39, 30), (45, 31), 1, (46, 28), 1),
         ((36, 23), (40, 19), 0, (43, 31), 2),
         ((39, 31), (44, 33), 1, None, 2),
         ((36, 27), (41, 26), 0, None, 2)]


def knife(h, t, long=1.0):
    def draw(c):
        dx, dy = t[0] - h[0], t[1] - h[1]
        n = math.hypot(dx, dy) or 1
        seg(c, (h[0] - dx / n * 2, h[1] - dy / n * 2), h, WOOD, 0.045)
        seg(c, h, t, STEEL, 0.035)
        seg(c, h, t, shade(STEEL, 1.4), 0.012)
    return draw


def curl_px(d, x, y):
    """A curl of wood peeling off: a 3px hook."""
    d.point([(x, y), (x + 1, y - 1)], fill=CURL)
    d.point((x + 2, y), fill=CURL2)


def carve(i):
    h, t, bob, _, _ = CARVE[i]
    return worker(bob, (35, 32), h, knife(h, t))


def carve_fx(img, i):
    d = ImageDraw.Draw(img)
    _, _, _, curl, pile = CARVE[i]
    for k in range(pile):  # shavings gathering at the bench's foot
        x = 37 + k * 3
        d.point([(x, 31), (x + 1, 31)], fill=CURL2)
    if curl:
        curl_px(d, *curl)


# ---- Fletching: shave the stave held upright, set a feather on it, sight along the arrow ----
STAVE_BOT, STAVE_TOP = (35, 33), (40, 17)
FLETCH = [((40, 19), 0, None),
          ((39, 23), 1, (41, 22)),
          ((37, 28), 1, (40, 28)),
          ((40, 19), 0, (42, 31)),
          ((31, 31), 0, "feather"),     # picks a feather off the bench
          ((39, 20), 1, "press"),       # presses it on: a glint
          (None, 0, "sight")]           # holds the arrow up to the eye


def fletch(i):
    h, bob, what = FLETCH[i]
    if what == "sight":  # both hands lift the arrow level at the eye
        ah, af = (36, 22), (29, 23)

        def tool(c):
            seg(c, (27, 23), (44, 21), WOOD, 0.03)
            seg(c, (43, 20), (46, 21), STEEL, 0.04)
            seg(c, (26, 22), (29, 24), QUILL, 0.05)
        return worker(0, af, ah, tool)

    def tool(c):
        seg(c, STAVE_BOT, STAVE_TOP, WOOD, 0.03)
        if what == "feather":
            seg(c, (h[0], h[1]), (h[0] + 1, h[1] - 4), QUILL, 0.05)
        elif what == "press":
            seg(c, (39, 19), (40, 23), QUILL, 0.05)
        else:
            knife(h, (h[0] + 3, h[1] + 4))(c)
    return worker(bob, (36, 29), h, tool)


def fletch_fx(img, i):
    d = ImageDraw.Draw(img)
    _, _, what = FLETCH[i]
    if isinstance(what, tuple):
        curl_px(d, *what)
    if what == "press":
        d.point([(42, 18), (43, 17), (44, 18), (43, 19)], fill=hexc("#fff3b0"))


# ---- Inscription: dip the quill, write across the tablet (the stroke stays), a flourish on the finish ----
INKPOT = (36, 29)  # moved to the desk's near end so the quill reaches it (desk_frame)
INSCRIBE = [((33, 25), (37, 29), 0, 0),
            ((34, 21), (38, 24), 0, 0),       # lifted, a drop falls back
            ((39, 25), (42, 28), 1, 1),
            ((41, 24), (45, 27), 1, 2),
            ((40, 26), (44, 30), 1, 3),
            ((43, 19), (48, 16), 0, 3),       # flourish
            ((35, 23), (38, 22), 0, 3)]
STROKE = [(42, 28), (45, 27), (44, 30)]


def quill(h, t):
    def draw(c):
        dx, dy = t[0] - h[0], t[1] - h[1]
        n = math.hypot(dx, dy) or 1
        back = (h[0] - dx / n * 3.5, h[1] - dy / n * 3.5)
        seg(c, back, h, QUILL, 0.04)
        seg(c, back, t, QUILL, 0.025)
        seg(c, (t[0] - dx / n * 1.5, t[1] - dy / n * 1.5), t, STEEL, 0.03)
    return draw


def inscribe(i):
    h, t, bob, _ = INSCRIBE[i]
    return worker(bob, (40, 33), h, quill(h, t))


def inscribe_target(f, col):
    """The desk with its ink pot moved to the near end, over the old one."""
    f = f.copy()
    d = ImageDraw.Draw(f)
    cx, base = anim.PIVOT
    d.rectangle([cx + 6, base - 19, cx + 10, base - 14], fill=(0, 0, 0, 0))
    return f


def inscribe_fx(img, i, col):
    d = ImageDraw.Draw(img)
    x, y = INKPOT
    d.rectangle([x - 2, y - 2, x + 2, y + 3], fill=OUTLINE)
    d.rectangle([x - 1, y - 1, x + 1, y + 2], fill=hexc("#2a3a6a"))
    n = INSCRIBE[i][3]
    pts = STROKE[:n]
    if len(pts) >= 2:
        d.line(pts, fill=col)
    elif n == 1:
        d.point(pts[0], fill=col)
    if i == 1:
        d.point((38, 27), fill=INKC)
    if i == 5:
        d.point([(49, 15), (50, 14), (47, 14)], fill=(255, 255, 255, 255))


# ---- Herblore: the paddle stirs inside the cauldron, a swirl on the brew, a herb dropped in ----
POT = (47, 26)  # the brew's surface centre (cauldron_frame)
STIR = [(-4, 0, 0), (0, 1, 1), (4, 0, 0), (0, -1, 1), None, "splash", (-3, 0, 0)]


def paddle(tip):
    hx, hy = tip[0] - 6, tip[1] - 8

    def draw(c):
        seg(c, (hx - 1, hy - 1.3), tip, WOOD, 0.04)
        seg(c, (hx + 2, hy + 2.7), (hx + 3, hy + 4), STEEL, 0.06)
    return (hx, hy), draw


def brew(i):
    s = STIR[i]
    if s is None or s == "splash":  # the paddle rests on the rim; the far hand lifts a herb over the pot
        h, tool = paddle((43, 25))
        herb = (45, 17) if s is None else (47, 21)

        def t2(c):
            tool(c)
            if s is None:
                seg(c, (herb[0], herb[1] + 1), (herb[0] + 2, herb[1] - 2), hexc("#5fa84a"), 0.05)
        return worker(0 if s is None else 1, herb, h, t2)
    tip = (POT[0] + s[0], POT[1] + s[1])
    h, tool = paddle(tip)
    return worker(s[2], None, h, tool)


def brew_fx(img, i, liquid):
    d = ImageDraw.Draw(img)
    s = STIR[i]
    lite = shade(liquid, 1.5)
    if isinstance(s, tuple):  # a swirl round the paddle
        a = (i * 90) % 360
        d.arc([POT[0] - 6, POT[1] - 2, POT[0] + 6, POT[1] + 2], a, a + 120, fill=lite)
    if s == "splash":
        for dx, dy in ((-3, -3), (0, -5), (3, -3), (-1, -2)):
            d.point((POT[0] + dx, POT[1] + dy), fill=lite)
        d.point((47, 23), fill=hexc("#5fa84a"))


# ---- composing ----
POSES = {"carve": carve, "fletch": fletch, "inscribe": inscribe, "brew": brew}


def scene(bg, tgt, wkr, front=True):
    img = Image.new("RGBA", (W, 48))
    img.alpha_composite(bg.crop((24, 0, 24 + W, 48)))
    if front:
        img.alpha_composite(tgt, (X0 + OFF, 0))
        img.alpha_composite(wkr, (X0, 0))
    else:  # these verbs draw the worker behind the station today (WorkScene.WorkerInFront)
        img.alpha_composite(wkr, (X0, 0))
        img.alpha_composite(tgt, (X0 + OFF, 0))
    return img


def frames(skill, verb, node, proposed):
    bg = Image.open(os.path.join(A, "bg_" + skill + ".png")).convert("RGBA")
    idle, hit = strip(node + "_idle"), strip(node + "_hit")
    if not proposed:
        w = strip("player_" + verb)
        return [scene(bg, idle[i % len(idle)], w[i], False) for i in range(5)] + \
               [scene(bg, hit[i], w[min(5 + i, 6)], False) for i in range(4)]
    out = []
    col = hexc(anim.artgen.GLYPHS.get(node[len("inscribe_"):], "#6f86d6")) if verb == "inscribe" else None
    liquid = hexc(anim.artgen.POTIONS[node[len("brew_"):]][0]) if verb == "brew" else None
    for k in range(9):
        i = k if k < 5 else min(5 + (k - 5), 6)
        tgt = idle[k % len(idle)] if k < 5 else hit[k - 5]
        if verb == "inscribe":
            tgt = inscribe_target(tgt, col)
        img = scene(bg, tgt, POSES[verb](i))
        if verb == "carve":
            carve_fx(img, i)
        elif verb == "fletch":
            fletch_fx(img, i)
        elif verb == "inscribe":
            inscribe_fx(img, i, col)
        else:
            brew_fx(img, i, liquid)
        out.append(img)
    return out


DUR = [380, 380, 380, 380, 380, 110, 110, 160, 300]  # wind-up with progress; the landing quick


def main():
    rows = []
    for skill, verb, node in SKILLS:
        cur, new = frames(skill, verb, node, False), frames(skill, verb, node, True)
        rows.append((verb, cur, new))
        gif = [Image.new("RGBA", (W * 2 + 4, 48), (20, 16, 14, 255)) for _ in cur]
        for g, a, b in zip(gif, cur, new):
            g.alpha_composite(a, (0, 0))
            g.alpha_composite(b, (W + 4, 0))
        big = [g.resize((g.width * 4, g.height * 4), Image.NEAREST).convert("RGB") for g in gif]
        big[0].save(os.path.join(HERE, verb + ".gif"), save_all=True, append_images=big[1:], duration=DUR, loop=0)
    pad = 4
    sheet = Image.new("RGBA", (9 * (W + pad), len(rows) * 2 * (48 + pad)), (20, 16, 14, 255))
    for r, (verb, cur, new) in enumerate(rows):
        for i, f in enumerate(cur):
            sheet.alpha_composite(f, (i * (W + pad), (2 * r) * (48 + pad)))
        for i, f in enumerate(new):
            sheet.alpha_composite(f, (i * (W + pad), (2 * r + 1) * (48 + pad)))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(HERE, "storyboard.png"))


if __name__ == "__main__":
    main()
