"""Thieving in strip mode (WorkScene.cs; mockups/thieving-strip): the thief, the mark, chest or front they work, and the loot
sack. The places behind are thief_strip.py; the small clips (anim.py npc_clips, verb "steal") stay as a fallback.

Four motions (VERBS; WorkScene.TheftVerb picks by TheftKind), 40 frames each like the angler's (fish_poses.py): 24 of wind-up,
the impact, the recovery, then 14 by the clock.
  creep_strip  a pocket: hide, creep out, freeze when they look round, reach, and away with the purse; over the progress
  pick_strip   a chest: kneel at the lock, a click for each pin
  pry_strip    a break-in: a crowbar on the shutters (the smugglers' stash: on a crate)
  wheel_strip  a heist: heave the wheel round (the dragon's hoard: a chest out of the gold)
The last three can take a minute, so their wind-up is a 2 s loop played by the clock (WorkScene.Pose), not by the progress.
Per job: "work" has the same frames as the worker's; "rest" nobody at it; "caught" they noticed; "find" the loot on its way to
the sack; "burst" a glint (a click); "creel" what the thief hides behind, and the sack with 0-5 hauls in it.
Everything is drawn on one CANVAS px square, the worker's 48 px frame at OX, OY in it. You are seen at 3x (WorkScene.cs close-scene), where only the lowest 42 px
show: nothing that matters may stand higher. The clips' frames are cut from it at
WORK, SACK and BURST (left edge from the worker's, size; standing on the same ground), which WorkScene.cs knows too."""
import math
import random

from PIL import Image, ImageDraw

from . import arms
from .chore_poses import outline, shade
from .living_thieving import JOBS
from .townsfolk import EYE

WIND, IMPACT, RECOVER, CAST = 24, 24, 25, 14
FRAMES = WIND + 2 + CAST
VERBS = ("creep_strip", "pick_strip", "pry_strip", "wheel_strip")
CANVAS, OX, OY = 96, 22, 48
WORK, SACK, BURST = (18, 56), (-20, 56), (-22, 96)
FLOOR = OY + 47
MARK = 32  # where the mark's (or chest's) own 48 px frame starts
SACK_X, COVER_X = -5, 8
FIND = 16  # frames of the loot's flight, at WorkScene.TargetHitFps (14)
HIDE, HALF, REACH = -8, -3, 7
TAU = math.tau
INK, GOLD, PALE = (24, 16, 12), (250, 208, 96), (255, 250, 220)
VIOLET, AQUA = (190, 120, 240), (120, 226, 240)
COVERS = {"farmstead": "hay", "docks": "barrel", "guardhouse": "crate", "market": "barrel", "warehouses": "crate", "estate": "bush",
          "bank": "urn", "barracks": "barrel", "tower": "books", "palace": "urn",
          "cove": "barrel", "lair": "gold"}
# A break-in's front: wall, roof, shutters, what's inside. A heist's: wall, trim, door, the wheel's hub.
FRONTS = {
    "breakin_townhouse": ((232, 206, 168), (176, 82, 58), (74, 116, 122), (230, 236, 244)),
    "breakin_warehouse": ((166, 96, 74), (96, 98, 112), (134, 96, 62), (214, 176, 122)),
    "breakin_jeweller": ((216, 206, 196), (62, 92, 144), (52, 72, 116), (120, 226, 240)),
    "breakin_barracks": ((140, 136, 148), (84, 78, 92), (104, 62, 56), (214, 222, 234)),
    "breakin_estate": ((232, 222, 200), (72, 116, 88), (92, 74, 128), (232, 190, 92)),
}
VAULTS = {
    "heist_bank_vault": ((120, 122, 138), (232, 190, 92), (164, 170, 186), (232, 190, 92)),
    "heist_wizard_tower": ((122, 108, 160), (84, 62, 150), (92, 84, 142), (120, 236, 244)),
    "heist_royal_treasury": ((236, 226, 212), (238, 192, 84), (226, 178, 74), (184, 44, 56)),
}


def verb(job):
    return VERBS[("npc", "che", "bre", "hei").index(job[:3])]


def place(job):
    return next(p for p, jobs in JOBS.items() if job in jobs)


def _blank():
    return Image.new("RGBA", (CANVAS, CANVAS))


def _outlined(im, fn):
    l = _blank()
    fn(ImageDraw.Draw(l))
    im.alpha_composite(outline(l))


def cut(im, box):
    return im.crop((OX + box[0], CANVAS - box[1], OX + box[0] + box[1], CANVAS))


# ---------------------------------------------------------------- the thief

def creeping(f):
    """At frame f: how far along, how many px ducked, up on tiptoe, and the hand (worker px)."""
    if f < 8:
        x, duck, up = HIDE, 4, 0
    elif f < 13:
        x, duck, up = HIDE + f - 7, 2, f % 2
    elif f < 18:
        x, duck, up = HALF, 5 if f > 13 else 2, 0
    elif f < WIND:
        x, duck, up = HALF + (f - 17) * (REACH - HALF) // 6, 1, f % 2
    elif f < RECOVER + 3:
        x, duck, up = REACH, 0, 0
    elif f < RECOVER + 11:
        x, duck, up = REACH - (f - RECOVER - 2) * (REACH - HIDE) // 8, 1, f % 2
    else:
        x, duck, up = HIDE, 4, 0
    if f in (IMPACT, RECOVER):
        hand = (27 + x, 30)
    elif RECOVER < f < RECOVER + 3:
        hand = (24 + x, 28)
    elif RECOVER + 3 <= f < RECOVER + 11:
        hand = (22 + x, 27)
    elif 21 <= f < WIND:
        hand = (20 + x + (f - 20) * 2, 33 - (f - 20))
    elif 18 <= f < 21:
        hand = (22 + x, 30 + f % 2)
    else:
        hand = (21 + x, 34 + min(duck, 3))
    return x, duck, up, hand


def _wave(f, turns):
    return math.sin(TAU * turns * (f % WIND) / WIND)


def _figure(im, body, x=0, up=0, duck=0):
    """The body x px along and up px off the ground, ducked by taking rows out of the legs."""
    if duck:
        q = Image.new("RGBA", (48, 48))
        q.paste(body.crop((0, 0, 48, 38 - duck)), (0, duck))
        q.paste(body.crop((0, 38, 48, 48)), (0, 38))
        body = q
    im.alpha_composite(body, (OX + x, OY - up))


def _hand(im, x, y, skin, sx=17, sy=29):
    x, y = round(x), round(y)
    px = arms.hand_pixels(OX + x, OY + y, skin, way=(x - sx, y - sy))
    _outlined(im, lambda d: [d.point(q, fill=c) for q, c in px.items()])


def _tool(im, x, y, a, long):
    """A lockpick, or a crowbar, from the hand at (x, y)."""
    ca, sa, n = math.cos(a), math.sin(a), 13 if long else 5

    def draw(d):
        d.line((OX + x - ca * 3, OY + y + sa * 3, OX + x + ca * n, OY + y - sa * n), fill=(84, 90, 106) if long else (214, 222, 232), width=2 if long else 1)
        if long:
            d.point((OX + x + ca * n, OY + y - sa * n - 1), fill=(196, 202, 216))
    _outlined(im, draw)


def worker(v, f, body, skin, bob=0, idle=False):
    """One 48 px frame. body: the thief without arms."""
    im = _blank()
    done = f >= IMPACT
    if idle:
        _figure(im, body, 0, -bob)
        _hand(im, 20, 33 + bob, skin)
    elif v == VERBS[0]:
        x, duck, up, h = creeping(f)
        _figure(im, body, x, up, duck)
        _hand(im, h[0], h[1], skin, 17 + x)
    elif v == VERBS[1]:
        _figure(im, body, 3, 0, 2 if done and f < FRAMES - 3 else 5)
        if not done or f >= FRAMES - 3:
            w = _wave(f, 5)
            _tool(im, 30, 38 + w * .5, .1 + w * .16, False)
            _hand(im, 28, 38 + w * .5, skin, 20, 33)
        else:  # scooping it out
            k = f - IMPACT
            _hand(im, 29 - (k if k < 6 else max(0, 12 - k)) * .8, 31 if k < 6 else 33, skin, 20, 31)
    else:
        s = _wave(f, 2)
        if done:
            _figure(im, body, 5, 0, 1)
            _hand(im, 30 - min(f - IMPACT, 6) * 1.2, 28, skin, 22)
        else:
            lean = round(1.4 * s)
            _figure(im, body, 5 + lean, 0, 1 if s > 0 else 0)
            if v == VERBS[2]:
                _tool(im, 31 + lean, 27, .25 + .3 * s, True)
                _hand(im, 30 + lean, 27, skin, 22 + lean)
            else:
                for y, q in ((25, 4), (33, 3)):
                    _hand(im, 33 + lean, y + q * s, skin, 22 + lean)
    return im.crop((OX, OY, OX + 48, OY + 48))


# ---------------------------------------------------------------- what they work

def _glint(d, x, y, k, c=(255, 240, 170)):
    if 0 <= k < 5:
        q = (1, 3, 4, 3, 1)[k]
        d.line((OX + x - q, OY + y, OX + x + q, OY + y), fill=c)
        d.line((OX + x, OY + y - q, OX + x, OY + y + q), fill=c)
        d.point((OX + x, OY + y), fill=(255, 255, 255))


def _asks(im, x, y):
    """A "?" over their head."""
    x, y = OX + x, OY + y
    _outlined(im, lambda d: [d.rectangle((x + a, y + b, x + c, y + e), fill=(255, 250, 236))
                             for a, b, c, e in ((0, 0, 4, 1), (4, 1, 5, 3), (2, 4, 4, 4), (2, 4, 3, 5), (2, 7, 3, 8), (0, 0, 1, 2))])


def _shouts(im, x, y):
    x, y = OX + x, OY + y
    _outlined(im, lambda d: [d.rectangle((x, y + a, x + 2, y + b), fill=(232, 66, 52)) for a, b in ((0, 5), (7, 8))])


def _turned(spr):
    """Their eyes go to the thief, one px left. The knight's are behind his visor."""
    im = spr.copy()
    p = im.load()
    for y in range(1, 32):
        for x in range(9, 32):
            if p[x, y] == EYE and p[x - 1, y][3]:
                p[x - 1, y], p[x, y] = p[x, y], p[x - 1, y]
    return im


def _pocket(im, spr, f, up=0, look=False):
    if f == "caught":
        im.alpha_composite(_turned(spr), (OX + MARK, OY - up))
    else:
        im.alpha_composite(_turned(spr) if look else spr, (OX + MARK, OY))


def _chest(im, spr, k):
    """k: frames since the lid sprang, or None while it's shut."""
    x0, y0, x1, y1 = spr.getbbox()
    X, lid = OX + MARK, y0 + 9
    if k is None:
        im.alpha_composite(spr, (X, OY))
        return
    up = (5, 8, 9, 9, 9, 9, 9, 9, 9, 9, 8, 7, 5, 3, 1, 1)[k]
    glow, s = _blank(), max(0, 1 - k / 14)
    d = ImageDraw.Draw(glow)
    for w, a in ((15, 40), (11, 66), (7, 96)):  # light out of it
        d.polygon([(X + x0 + 4, OY + lid), (X + x1 - 4, OY + lid), (X + x1 - 4 + w * .5, OY + lid - 9 - w), (X + x0 + 4 - w * .5, OY + lid - 9 - w)],
                  fill=(255, 226, 130, int(a * s)))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    im.alpha_composite(spr.crop((x0, y0, x1, lid)), (X + x0, OY + y0 - up))
    d.rectangle((X + x0 + 2, OY + lid - up, X + x1 - 3, OY + lid), fill=(52, 34, 30))
    r = random.Random(3)
    for i in range(9 if up > 4 else 0):
        q = X + x0 + 4 + i * (x1 - x0 - 9) // 8
        d.ellipse((q - 1, OY + lid - 1 - r.randint(0, 2), q + 2, OY + lid + 2), fill=GOLD if i % 3 else AQUA)
    im.alpha_composite(spr.crop((x0, lid, x1, y1)), (X + x0, OY + lid))


def _wall(d, job, X, top, wall, vault):
    r = random.Random(5)
    d.rectangle((X, top, X + 33, FLOOR), fill=wall)
    if job in ("breakin_warehouse", "breakin_barracks", "heist_wizard_tower"):  # courses of brick or stone
        h = 3 if job == "breakin_warehouse" else 6
        for i, y in enumerate(range(top + 2, FLOOR, h)):
            d.line((X, y, X + 33, y), fill=shade(wall, .85))
            for q in range(X + (i % 2) * 4, X + 33, 8):
                d.line((q, y, q, y + h - 1), fill=shade(wall, .85))
    else:
        for _ in range(24):
            q, y = X + r.randint(1, 26), r.randint(top + 2, FLOOR - 4)
            d.line((q, y, q + 3, y), fill=shade(wall, r.choice((.9, 1.08))))
    d.rectangle((X + 31, top, X + 33, FLOOR), fill=shade(wall, .78))
    if not vault:
        d.rectangle((X, FLOOR - 4, X + 33, FLOOR), fill=(136, 128, 130))


def _front(im, job, k, rattle=0):
    """A stretch of the building's own wall, its shutters shut, or open k frames. (Yours is seen close up: only the lowest 42 px show.)"""
    wall, roof, sh, prize = FRONTS[job]
    X, top = OX + 35, OY + 10
    op = 0 if k is None else (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .85, .6, .35, .15)[k]

    def house(d):
        _wall(d, job, X, top, wall, False)
        if job == "breakin_barracks":  # battlements
            for q in range(X - 1, X + 34, 7):
                d.rectangle((q, top - 6, q + 3, top), fill=shade(wall, 1.1))
            d.rectangle((X - 1, top - 1, X + 34, top + 1), fill=shade(wall, 1.1))
        else:
            d.polygon([(X - 3, top), (X + 36, top), (X + 33, top - 7), (X, top - 7)], fill=roof)
            for y in range(top - 6, top, 3):
                d.line((X - 1, y, X + 34, y), fill=shade(roof, .76))
        d.rectangle((X + 6, OY + 15, X + 26, OY + 36), fill=(74, 52, 40))
        d.rectangle((X + 5, OY + 36, X + 27, OY + 38), fill=(110, 78, 56))
        if job == "breakin_jeweller":  # a striped awning
            for i in range(5):
                d.rectangle((X + 4 + i * 5, OY + 11, X + 8 + i * 5, OY + 14), fill=(244, 236, 220) if i % 2 else roof)
        elif job == "breakin_barracks":  # crossed swords
            d.line((X + 1, OY + 17, X + 5, OY + 24), fill=(214, 222, 234))
            d.line((X + 5, OY + 17, X + 1, OY + 24), fill=(214, 222, 234))
        elif job == "breakin_estate":  # ivy, a flower box
            r = random.Random(8)
            for i in range(26):
                q, y = X + r.choice((r.randint(0, 4), r.randint(28, 30))), r.randint(top + 1, FLOOR - 6)
                d.rectangle((q, y, q + 1, y + 1), fill=(74, 128, 72) if i % 3 else (108, 164, 90))
            d.rectangle((X + 6, OY + 37, X + 26, OY + 39), fill=(150, 104, 66))
            for q in range(X + 7, X + 26, 3):
                d.rectangle((q, OY + 35, q + 1, OY + 36), fill=(226, 96, 120) if q % 2 else (246, 206, 110))
        elif job == "breakin_warehouse":  # the hoist's beam
            d.rectangle((X + 15, OY + 11, X + 17, OY + 13), fill=(96, 68, 48))
    _outlined(im, house)
    d = ImageDraw.Draw(im)
    d.rectangle((X + 7, OY + 16, X + 25, OY + 35), fill=(255, 206, 120) if op else (52, 40, 44))
    if op:
        d.rectangle((X + 11, OY + 29, X + 21, OY + 35), fill=(150, 92, 60))
        for i, q in enumerate((12, 16, 19)):
            d.rectangle((X + q, OY + 26 - i % 2, X + q + 1, OY + 28), fill=prize if i != 1 else GOLD)
        d.line((X + 9, OY + 21, X + 23, OY + 21), fill=(176, 116, 72))
        for q in (10, 14, 21):
            d.rectangle((X + q, OY + 18, X + q + 1, OY + 20), fill=prize)
    w = round(9 * (1 - op))
    for q0, way in ((X + 7, 1), (X + 25, -1)):
        q1 = q0 - way * (5 if op > .6 else 2) if op else q0 + way * w
        a, b = sorted((q0 + rattle * way, q1))
        d.rectangle((a, OY + 16, b, OY + 35), fill=sh, outline=INK)
        for y in range(OY + 19, OY + 34, 3):
            d.line((a + 1, y, b - 1, y), fill=shade(sh, .74))
        if job in ("breakin_barracks", "breakin_warehouse"):  # iron straps
            for y in (OY + 19, OY + 31):
                d.line((a + 1, y, b - 1, y), fill=(150, 154, 168))


def _vault(im, job, k, turn):
    """A round door with a wheel in it: shut (k None, the wheel turned), or open k frames."""
    wall, trim, door, hub = VAULTS[job]
    X, top, cx, cy = OX + 35, OY + 7, OX + 51, OY + 26
    op = 0 if k is None else (.4, .8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .85, .6, .35, .15)[k]

    def house(d):
        _wall(d, job, X, top, wall, True)
        if job == "heist_wizard_tower":
            d.polygon([(X - 2, top), (X + 35, top), (X + 28, top - 7), (X + 5, top - 7)], fill=trim)
            d.line((X - 2, top, X + 35, top), fill=(226, 184, 92))
        else:
            d.rectangle((X - 1, top - 1, X + 34, top + 1), fill=trim)
            d.rectangle((X, FLOOR - 1, X + 33, FLOOR), fill=trim)
        for y in (top + 4, FLOOR - 5):
            for q in range(X + 3, X + 32, 5):
                d.point((q, y), fill=shade(wall, 1.5) if job == "heist_bank_vault" else trim)
    _outlined(im, house)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=INK)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=shade(trim, .8))
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(255, 214, 110) if op else (60, 58, 72))
    if op:
        r = random.Random(2)
        cols = {"heist_wizard_tower": [AQUA, VIOLET, PALE]}.get(job, [(255, 236, 150), (226, 166, 60), (250, 206, 90)])
        for _ in range(26):
            q, y = cx + r.randint(-8, 6), cy + 9 - r.randint(0, 11)
            d.rectangle((q, y, q + 2, y + 1), fill=r.choice(cols))
    w = 12 * (1 - op * .74)  # the door, swung aside on its hinge
    q = cx + 11 * op
    d.ellipse((q - w, cy - 12, q + w, cy + 12), fill=door, outline=INK)
    d.arc((q - w + 2, cy - 10, q + w - 2, cy + 10), 160, 290, fill=shade(door, 1.35))
    spoke = (120, 236, 244) if job == "heist_wizard_tower" else shade(door, .45)
    for i in range(6):
        a = turn + i * TAU / 6
        d.line((q, cy, q + math.cos(a) * w * .66, cy + math.sin(a) * 8), fill=spoke)
    d.ellipse((q - w * .66, cy - 8, q + w * .66, cy + 8), outline=spoke)
    d.ellipse((q - max(1, w * .2), cy - 2, q + max(1, w * .2), cy + 2), fill=hub, outline=INK)


def _stash(im, k, rattle):
    """A smugglers' crate on the sand, kegs behind it: nailed shut, its lid working loose, or open k frames."""
    X, top = OX + 40, OY + 25
    op = 0 if k is None else (.5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .85, .6, .35, .15)[k]
    wood = (176, 128, 78)

    def kegs(d):
        for q, b in ((22, FLOOR - 1), (17, FLOOR - 12)):
            d.ellipse((X + q, b - 13, X + q + 13, b), fill=(134, 88, 54))
            d.ellipse((X + q + 2, b - 11, X + q + 11, b - 2), fill=(158, 106, 64))
            d.line((X + q + 5, b - 10, X + q + 5, b - 3), fill=(112, 72, 46))
            d.line((X + q + 8, b - 10, X + q + 8, b - 3), fill=(112, 72, 46))
            d.point((X + q + 7, b - 6), fill=(238, 196, 120))
    _outlined(im, kegs)
    if op:  # the lamp's light on what is inside
        glow = _blank()
        d = ImageDraw.Draw(glow)
        for w, a in ((13, 44), (9, 70), (5, 104)):
            d.polygon([(X + 3, top + 1), (X + 24, top + 1), (X + 24 + w * .5, top - 6 - w), (X + 3 - w * .5, top - 6 - w)], fill=(255, 226, 130, int(a * op)))
        im.alpha_composite(glow)

    def goods(d):
        r = random.Random(4)
        for i in range(8):
            q = X + 3 + i * 2.6
            d.rectangle((q, top - r.randint(0, 2), q + 2, top + 3), fill=GOLD if i % 3 else PALE)
        d.rectangle((X + 5, top - 4, X + 12, top - 1), fill=(172, 52, 62))  # a bolt of cloth, a sapphire
        d.line((X + 5, top - 4, X + 12, top - 4), fill=(224, 104, 96))
        d.rectangle((X + 17, top - 3, X + 19, top - 1), fill=(84, 144, 240))
        d.point((X + 17, top - 3), fill=(224, 240, 255))
    if op:
        _outlined(im, goods)

    def box(d):
        d.rectangle((X, top, X + 26, FLOOR), fill=wood)
        for y in range(top + 4, FLOOR, 5):
            d.line((X, y, X + 26, y), fill=shade(wood, .72))
            d.line((X, y + 1, X + 26, y + 1), fill=shade(wood, 1.16))
        for q in (X, X + 23):
            d.rectangle((q, top, q + 3, FLOOR), fill=shade(wood, 1.12))
            d.line((q + 3, top, q + 3, FLOOR), fill=shade(wood, .66))
            for y in (top + 3, FLOOR - 3):
                d.point((q + 1, y), fill=(86, 88, 100))
        d.line((X + 5, FLOOR - 2, X + 21, top + 5), fill=shade(wood, .8), width=2)
        d.rectangle((X + 9, top + 8, X + 17, top + 13), fill=(70, 48, 40))  # their mark, burned in: an anchor
        d.line((X + 13, top + 9, X + 13, top + 12), fill=(222, 186, 128))
        d.line((X + 11, top + 12, X + 15, top + 12), fill=(222, 186, 128))
    _outlined(im, box)

    def lid(d):
        c = shade(wood, 1.08)
        if op > .6:  # thrown back against the kegs
            d.polygon([(X + 24, top + 1), (X + 27, top + 2), (X + 34, top - 15), (X + 31, top - 16)], fill=c)
            d.line((X + 24, top + 1, X + 31, top - 16), fill=shade(wood, 1.3))
        else:
            z = 6 if op else 1 + rattle * 2
            d.polygon([(X - 2, top - z), (X + 28, top), (X + 28, top - 4), (X - 2, top - 4 - z)], fill=c)
            d.line((X - 2, top - 4 - z, X + 28, top - 4), fill=shade(wood, 1.32))
            for q in (3, 23):
                d.point((X + q, top - 3 - round(z * (1 - q / 28))), fill=(86, 88, 100))
    _outlined(im, lid)


def _hoard(im, k, s, red):
    """A drift of gold with a king's chest stuck fast in it: heaved at (s: how far over), or out and away for k frames."""
    X, r = OX + 34, random.Random(6)
    gone = 0 if k is None else (.3, .8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .7, .4, .15)[k]
    ramp = [shade(c, .9) if red else c for c in ((122, 70, 24), (190, 126, 34), (238, 184, 58), (255, 224, 122), (255, 248, 206))]
    crest = lambda q: FLOOR - (26 * math.sin(min(1, (q + 5) / 30) * math.pi * .5) - .012 * max(0, q - 22) ** 2 * 1.4 + 1.2 * math.sin(q * .9))

    def chest(d):
        x, y, tilt = X + 3 + round(1.6 * s), FLOOR - 20 - abs(round(1.4 * s)), round(1.5 * s)
        for i in range(21):  # its lid, then its box, leaning as it is rocked
            z = round(tilt * (i - 10) / 10)
            h = round(5 * math.sqrt(max(0, 1 - ((i - 10) / 11) ** 2)))
            d.line((x + i, y - h + z, x + i, y + 3 + z), fill=(150, 44, 52) if i % 5 else (108, 28, 40))
            d.point((x + i, y - h + z), fill=(226, 96, 84))
            d.line((x + i, y + 4 + z, x + i, y + 17 + z), fill=(124, 36, 46) if i % 5 else (92, 24, 36))
            d.line((x + i, y + 3 + z, x + i, y + 4 + z), fill=GOLD)
            if i in (0, 1, 19, 20):
                d.line((x + i, y - h + z, x + i, y + 17 + z), fill=GOLD if i in (0, 19) else (200, 142, 50))
        d.rectangle((x + 8, y + 2, x + 12, y + 8), fill=GOLD)
        d.point((x + 10, y + 5), fill=INK)
        for q, c in ((4, AQUA), (16, VIOLET)):
            d.rectangle((x + q, y + 8, x + q + 1, y + 9), fill=c)
    if gone < .5:
        _outlined(im, chest)

    def gold(d):
        for q in range(0, 40):
            y0 = crest(q)
            if 2 < q < 26:  # the hollow it sits in, running in once it is out
                y0 += 13 * math.sin((q - 2) / 24 * math.pi) * (.75 if gone < .5 else .75 * (1 - min(1, (k or 0) / 7)))
            for y in range(int(y0), FLOOR + 1):
                v = 1.2 + 2.3 * (((q * 7 + y * 13 + (q // 3) * (y // 2) * 5) % 17) / 17) + (1.1 if y < y0 + 1 else 0)
                d.point((X + q, y), fill=ramp[max(0, min(4, int(v)))])
        for i in range(9):
            q, y = r.randint(2, 37), FLOOR - r.randint(1, 9)
            d.rectangle((X + q, y, X + q + 1, y + 1), fill=((255, 90, 110), (90, 226, 140), (110, 186, 255))[i % 3])
        d.line((X + 33, FLOOR - 6, X + 37, FLOOR - 31), fill=(214, 224, 240))  # a sword someone left
        d.line((X + 34, FLOOR - 6, X + 38, FLOOR - 31), fill=(130, 140, 166))
        d.line((X + 32, FLOOR - 27, X + 40, FLOOR - 25), fill=GOLD)
        d.rectangle((X + 27, FLOOR - 25, X + 33, FLOOR - 21), fill=GOLD)  # a cup
        d.line((X + 27, FLOOR - 25, X + 33, FLOOR - 25), fill=PALE)
        d.line((X + 30, FLOOR - 20, X + 30, FLOOR - 17), fill=(200, 142, 50))
    _outlined(im, gold)
    d = ImageDraw.Draw(im)
    if k is None and abs(s) > .6:  # coins shaken loose
        for i in range(3):
            d.rectangle((X + 1 + i * 11, crest(1 + i * 11) - 3 - i % 2 * 2, X + 2 + i * 11, crest(1 + i * 11) - 2 - i % 2 * 2), fill=GOLD)
    if red:  # its breath, over the gold
        for i in range(9):
            q = 1 + i % 4
            d.ellipse((X + 38 - i * 4 - q, OY + 13 + i * 5 % 7 - q, X + 38 - i * 4 + q, OY + 13 + i * 5 % 7 + q), fill=((255, 96, 40), (255, 176, 60), (255, 236, 150))[i % 3])


def target(job, spr, f, up=0):
    """The mark, chest or front on the canvas: f a frame of "work", or "rest" (0, 1) or "caught"."""
    im, v = _blank(), verb(job)
    moving = isinstance(f, int)
    k = f - IMPACT if moving and f >= IMPACT else None
    if v == VERBS[0]:
        look = moving and 13 <= f < 19
        s = spr
        if moving and not look and f % 12 > 5:  # breathing
            s = Image.new("RGBA", (48, 48))
            s.paste(spr, (0, 1))
        _pocket(im, s, f, up, look)
        if look and f < 18:
            _asks(im, 46, 7 - (f < 15))
        if k is not None:
            _glint(ImageDraw.Draw(im), 44, 32, k)
    elif v == VERBS[1]:
        _chest(im, spr, k)
        for at in (3, 11, 19) if moving else ():  # a click for each pin
            _glint(ImageDraw.Draw(im), MARK + 17, 34, f - at)
    elif job == "breakin_smugglers_stash":
        _stash(im, k, 1 if moving and k is None and _wave(f, 2) > .3 else 0)
        if moving and k is None:
            _glint(ImageDraw.Draw(im), 43, 23, f % 12 - 3)
    elif job == "heist_dragons_hoard":
        _hoard(im, k, _wave(f, 2) if moving and k is None else 0, f == "caught")
    elif v == VERBS[2]:
        _front(im, job, k, 1 if moving and k is None and f % 6 == 3 else 0)
        if moving and k is None:
            _glint(ImageDraw.Draw(im), 51, 25, f % 12 - 3)
    else:
        _vault(im, job, k, (f if moving else 0) * TAU / 3 / WIND)
    if f == "caught":
        _shouts(im, 48 if v == VERBS[1] else 36 if v == VERBS[0] else 32, (12 if v == VERBS[1] else 13 if v == VERBS[0] else 16) - up)
    return cut(im, WORK)


# ---------------------------------------------------------------- the loot and the sack

def _worker_frame(k):
    """The thief's frame at the find clip's frame k (14 fps after the impact)."""
    t = k / 14
    return IMPACT if t < .1 else RECOVER if t < .22 else min(FRAMES - 1, RECOVER + 1 + int((t - .22) * 12))


def _purse(d, x, y, c=(150, 92, 56)):
    x, y = OX + x, OY + y
    d.ellipse((x - 3, y - 2, x + 3, y + 4), fill=c, outline=INK)
    d.line((x - 1, y - 3, x + 1, y - 3), fill=INK)
    d.point((x - 1, y), fill=shade(c, 1.4))
    d.point((x + 1, y + 1), fill=GOLD)


def _find(job, k):
    im = _blank()
    d = ImageDraw.Draw(im)
    if k > 11:
        _glint(d, SACK_X + 1, 36, k - 12)
    if verb(job) == VERBS[0]:  # in the hand all the way back, then tossed in
        h = creeping(_worker_frame(k))[3]
        if k < 10:
            _purse(d, h[0] + 3, h[1] + 3)
        elif k < 13:
            u, h = (k - 9) / 4, creeping(_worker_frame(9))[3]
            _purse(d, round(h[0] + (SACK_X - h[0]) * u), round(h[1] + (36 - h[1]) * u - 9 * math.sin(math.pi * u)))
        return im
    x0, y0 = (MARK + 16, 30) if verb(job) == VERBS[1] else (49, 28)
    cols = [GOLD, VIOLET, AQUA] if "royal" in job or "wizard" in job or "noble" in job or "jewel" in job or "dragon" in job else [GOLD, (236, 176, 70), (214, 222, 234)]
    for i in range(6):
        u = (k - i) / 7
        if 0 <= u < 1:
            x, y = x0 + (SACK_X - x0) * u, y0 + (38 - y0) * u - 26 * math.sin(math.pi * u)
            d.rectangle((OX + x - 1, OY + y - 1, OX + x + 1, OY + y + 1), fill=cols[i % 3])
            d.point((OX + x - 1, OY + y - 1), fill=PALE)
    return im


def _cover(im, kind):
    x, b = OX + COVER_X, FLOOR - 1

    def draw(d):
        if kind == "barrel":
            d.rectangle((x - 6, b - 11, x + 6, b), fill=(146, 98, 58))
            d.line((x - 4, b - 11, x - 4, b), fill=(182, 124, 74))
            d.rectangle((x + 4, b - 11, x + 6, b), fill=(108, 72, 44))
            for y in (b - 9, b - 3):
                d.line((x - 6, y, x + 6, y), fill=(98, 98, 108))
            d.line((x - 5, b - 12, x + 5, b - 12), fill=(112, 76, 46))
        elif kind == "crate":
            c = (176, 128, 78)
            d.rectangle((x - 7, b - 13, x + 7, b), fill=c, outline=shade(c, .58))
            d.line((x - 6, b - 1, x + 6, b - 12), fill=shade(c, .74))
            d.line((x - 6, b - 12, x + 6, b - 12), fill=shade(c, 1.2))
        elif kind == "hay":
            d.rectangle((x - 9, b - 11, x + 9, b), fill=(226, 184, 86))
            for i in range(22):
                q, y = x - 9 + i * 7 % 18, b - 10 + i * 5 % 10
                d.line((q, y, q + 1, y), fill=(188, 142, 58) if i % 2 else (246, 214, 124))
            for q in (x - 4, x + 4):
                d.line((q, b - 11, q, b), fill=(150, 96, 54))
        elif kind == "bush":
            for q, y, z in ((-6, -5, 5), (6, -5, 5), (0, -7, 6)):
                d.ellipse((x + q - z, b + y - z, x + q + z, b + y + z - 1), fill=(58, 112, 62))
            for i in range(26):
                a = i * 2.4
                d.point((x + math.cos(a) * (i % 9), b - 6 + math.sin(a) * (i % 6)), fill=(98, 156, 84) if i % 3 else (232, 120, 140))
        elif kind == "books":
            for i, (c, o, w) in enumerate((((150, 62, 74), 0, 8), ((72, 104, 160), 1, 7), ((196, 150, 70), -1, 7), ((94, 74, 142), 0, 6))):
                y = b - i * 3
                d.rectangle((x - w + o, y - 2, x + w + o, y), fill=c)
                d.line((x - w + o + 1, y - 1, x + w + o - 2, y - 1), fill=(240, 230, 204))
        elif kind == "gold":
            for q in range(-9, 10):
                h = 12 * math.sqrt(max(0, 1 - (q / 10) ** 2))
                for y in range(int(b - h), b + 1):
                    z = ((q * 7 + y * 13) % 17) / 17
                    d.point((x + q, y), fill=((190, 126, 34), (238, 184, 58), (255, 224, 122), PALE)[min(3, int(z * 3.2 + (y < b - h + 1)))])
        else:  # an urn of flowers
            d.polygon([(x - 7, b - 10), (x + 7, b - 10), (x + 4, b), (x - 4, b)], fill=(206, 200, 206))
            d.polygon([(x + 2, b - 10), (x + 7, b - 10), (x + 4, b), (x + 1, b)], fill=(164, 156, 170))
            d.rectangle((x - 8, b - 12, x + 8, b - 10), fill=(228, 222, 226))
            d.line((x - 5, b - 6, x + 5, b - 6), fill=(226, 184, 92))
    _outlined(im, draw)


def _sack(job, n):
    im, x, b = _blank(), OX + SACK_X, FLOOR - 1
    if verb(job) == VERBS[0]:
        _cover(im, COVERS[place(job)])

    def draw(d):
        w, h, c = 4 + n * .55, 6 + n * .8, (178, 142, 96)
        d.ellipse((x - w, b - h, x + w, b), fill=c)
        d.rectangle((x - w + 1, b - 2, x + w - 1, b), fill=c)
        d.ellipse((x + w * .2, b - h + 1, x + w, b - 1), fill=shade(c, .8))
        d.line((x - w + 2, b - h + 3, x - w + 2, b - 3), fill=shade(c, 1.22))
        for i in range(n):
            q = x - 2 + i * 1.2
            d.rectangle((q, b - h - i % 2 - 1, q + 1, b - h), fill=GOLD if i % 2 == 0 or verb(job) == VERBS[0] else VIOLET)
        d.line((x - 3, b - h + 1, x + 3, b - h + 1), fill=(120, 78, 50))
    _outlined(im, draw)
    return cut(im, SACK)


def _tap(job, k):
    im = _blank()
    _glint(ImageDraw.Draw(im), *((44, 32) if verb(job) == VERBS[0] else (MARK + 17, 34) if verb(job) == VERBS[1] else (51, 27)), k)
    return im


def loot_clips(job):
    """What flies off the job, and its cover and sack (a quest step borrows them: quest_work.py)."""
    return {"find": [cut(_find(job, k), BURST) for k in range(FIND)], "burst": [cut(_tap(job, k), BURST) for k in range(5)],
            "creel": [_sack(job, n) for n in range(6)]}


def job_clips(job, spr):
    """The job's clips in strip mode. spr: its own 48 px sprite (anim.py npc_clips)."""
    low = Image.new("RGBA", (48, 48))
    low.paste(spr, (0, 1))
    calm = [spr, low if verb(job) == VERBS[0] else spr]
    return dict({"work": [target(job, spr, f) for f in range(FRAMES)], "rest": [target(job, s, "rest") for s in calm],
                 "caught": [target(job, spr, "caught", up if verb(job) in VERBS[:2] else 0) for up in (3, 4, 3, 1, 0, 0, 0, 0, 0)]}, **loot_clips(job))
