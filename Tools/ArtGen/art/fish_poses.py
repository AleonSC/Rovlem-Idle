"""Fishing in strip mode (WorkScene.cs; mockups/fishing-strip): the angler, the line and float, the catch and the creel.
The waters behind are fish_strip.py; the small spot clips (anim.py spot_clips) stay for the profile.

A worker clip and its spot's "work" clip share their frames (WorkScene.Pose): WIND frames over the action's progress (the
wait, then the bite bending the rod), the impact and the recovery, then CAST frames played by the clock while the fish lands
and the line goes out again. "burst" is the splash, "find" the same with the fish flying into the creel, "creel" the basket
with 0-5 fish in it. The shrimp spot hauls a pot on a rope instead (POT). Drawn in the worker's 48 px frame; the spot's
frames start AT px in (chore_poses.py)."""
import math
import random

from PIL import Image, ImageDraw

from . import arms
from .chore_poses import AT, CW, INK, outline, shade

WIND, IMPACT, RECOVER, CAST = 24, 24, 25, 14
FRAMES = WIND + 2 + CAST
POT = "spot_shrimp"
VERBS = ("fish_strip", POT + "_strip")  # WorkScene.StripVerb: the spot's own, else the skill's
FX, FY = 62, 36  # the float
CREEL = 29
ROD = 23
FOAM, SPRAY, LINE, ROPE = (240, 250, 252), (180, 218, 234), (238, 238, 230), (226, 204, 158)
BITE = [35, 29, 23, 18]
OUT = [96, 96, 96, 96, 97, 106, 118, 126, 104, 66, 38, 32, 37, 42]  # held up while the fish lands, back, and cast
BIG = ("spot_mirror_deeps", "spot_catfish", "spot_sturgeon", "spot_sturgeon_falls", "spot_anglerfish", "spot_leviathan_pool")


def rod(f):
    """The rod at frame f: (angle, how far its tip is dragged down, the body's dip)."""
    if f < WIND - 4:
        return 42, 0, 0
    if f < WIND:
        k = f - WIND + 4
        return BITE[k], (2, 4, 6, 7)[k], k % 2
    if f == IMPACT:
        return 70, 3, 0
    if f == RECOVER:
        return 88, 1, 0
    return OUT[f - RECOVER - 1], 0, 0


def points(f):
    """The hand, the rod's middle and its tip, worker px."""
    ang, bend, dip = rod(f)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    x, y = max(21, 20 + ca * 8), 29 + dip - sa * 6
    return a, (x, y), (x + ca * ROD * .55, y - sa * ROD * .55), (x + ca * ROD + (bend if f >= IMPACT else 0), max(1, y - sa * ROD + bend))


def hauling(f):
    """The pot's height over the water (px, below 0: under) and the hands on its rope, at frame f."""
    a, b = (28, 22 + f * 2 % 9), (27, 22 + (f * 2 + 4) % 9)
    if f < 12:
        return -9, [(27, 31), (26, 34)]
    if f < WIND:
        return -9 + (f - 11) * 23 // 12, [b, a]
    if f <= RECOVER + 5:
        return 15, [(28, 26), (27, 30)]
    return max(-9, 15 - (f - RECOVER - 5) * 4), [b, a]


def _outlined(fn):
    im = Image.new("RGBA", (CW, 48))
    fn(ImageDraw.Draw(im))
    return outline(im)


def _hand(im, x, y, skin, cloth, sx=17, sy=29):
    if arms.floats(cloth):  # the player: only the hand
        px = arms.hand_pixels(round(x), round(y), skin, way=(x - sx, y - sy))
        im.alpha_composite(_outlined(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
        return
    along = lambda t: (sx + (x - sx) * t, sy + (y - sy) * t)

    def draw(d):
        d.line((sx, sy, x, y), fill=skin, width=2)
        d.line((sx, sy) + along(.70), fill=cloth, width=3)
        d.line(along(.58) + along(.70), fill=arms.tone((cloth, .6)), width=3)
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=skin)
    im.alpha_composite(_outlined(draw))


def _rod(im, f, steel):
    a, h, mid, tip = points(f)
    ca, sa = math.cos(a), math.sin(a)

    def draw(d):
        g = (h[0] - ca * 5, h[1] + sa * 5)
        d.line([g, h, mid, tip], fill=(152, 102, 60))
        d.line([g, (h[0] + ca * 3, h[1] - sa * 3)], fill=(96, 62, 42), width=2)
        x, y = h[0] + ca * 5, h[1] - sa * 5
        d.rectangle((x - 1, y, x + 1, y + 1), fill=tuple(steel[:3]))  # the reel, in the tool's metal
    im.alpha_composite(_outlined(draw))


def worker(verb, f, body, skin, cloth, steel, bob=0, idle=False):
    """One 48 px frame. body(dy): the worker without arms, dy px lower."""
    im = Image.new("RGBA", (CW, 48))
    if verb != VERBS[0]:
        hands = [(27, 31), (26, 34)] if idle else hauling(f)[1]
        im.alpha_composite(body(bob + (1 if not idle and 12 <= f < WIND and f % 4 > 1 else 0)))
        d = ImageDraw.Draw(im)
        d.line((*hands[0], 24, 44), fill=ROPE)
        d.line((21, 45, 27, 45), fill=ROPE)
        for x, y in hands:
            _hand(im, x, y + (bob if idle else 0), skin, cloth)
        return im.crop((0, 0, 48, 48))
    if idle:  # reeled in, the float hanging off the tip
        f = RECOVER + 1
    im.alpha_composite(body(bob + rod(f)[2]))
    if idle:
        tip = points(f)[3]
        ImageDraw.Draw(im).line((*tip, tip[0], tip[1] + 6), fill=LINE)
        _float(ImageDraw.Draw(im), tip[0], tip[1] + 9)
    _rod(im, f, steel)
    _hand(im, *points(f)[1], skin, cloth)
    return im.crop((0, 0, 48, 48))


# ---------------------------------------------------------------- the spot's side

def _ring(d, r, c=FOAM):
    if r > 0:
        d.arc((FX - r, FY - r * .35, FX + r, FY + r * .35), 0, 360, fill=c)


def _float(d, x, y):
    x, y = round(x), round(y)
    d.rectangle((x - 1, y - 3, x + 1, y - 2), fill=(230, 74, 58))
    d.rectangle((x - 1, y - 1, x + 1, y), fill=(250, 246, 236))


def work(node, f, fish, steel=(154, 160, 168)):
    """The line, the float and what the water does, at the worker clip's frame f."""
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    if node == POT:
        up, hands = hauling(f)
        if up < 6:
            for i in range(2):
                _ring(d, (f + i * 5) % 10 * .9)
        y = FY + 5 - up
        d.line((*hands[0], FX, FY if up < 0 else y - 10), fill=ROPE)
        if up >= 0:
            _pot(im, FX, y, fish if f != RECOVER and WIND - 12 <= f <= IMPACT else None)
            im.paste((0, 0, 0, 0), (0, FY + 1, CW, 48))
            for i in range(5):
                q = y + 2 + (f * 2 + i * 3) % 9
                if q < FY:
                    d.point((FX - 6 + i * 3, q), fill=FOAM)
        return im.crop((AT, 0, CW, 48))
    tip = points(f)[3]
    if tip[0] > 46:  # the rod's end, past the worker's frame
        _rod(im, f, steel)
    cast = f - RECOVER - 1  # out: 0-3 the catch on the line (find), 4-8 the float off the tip, 9-11 flying
    if WIND - 4 <= f < WIND:  # a bite
        k, r = f - WIND + 4, 9 if node in BIG else 6
        d.ellipse((FX - r, FY + 1, FX + r, FY + 4), fill=(14, 24, 36, 130))
        _ring(d, k % 3 * 3 + 2)
        _ring(d, k % 3 * 3 - 1)
        d.line((*tip, FX, FY), fill=LINE)
    elif f in (IMPACT, RECOVER) or 0 <= cast < 4:
        pass
    elif 4 <= cast < 9:
        d.line((*tip, tip[0] - 1, tip[1] + 5), fill=LINE)
        _float(d, tip[0] - 1, tip[1] + 8)
    else:
        u = (cast - 8) / 3 if 9 <= cast < 11 else 1
        x, y = tip[0] + (FX - tip[0]) * u, tip[1] + (FY - tip[1]) * u * u - 5 * math.sin(math.pi * u)
        sag = 5 if u == 1 else 2
        d.line([(tip[0] + (x - tip[0]) * i / 9, tip[1] + (y - 2 - tip[1]) * i / 9 + sag * 4 * i / 9 * (1 - i / 9)) for i in range(10)], fill=LINE)
        if u == 1:
            k = cast - 11 if cast >= 0 else f % 6
            _ring(d, 2 + k * (2 if cast >= 0 else 1.2), FOAM if cast >= 0 else (214, 234, 240))
        _float(d, x, y - (1 if u == 1 and f % 4 < 2 else 0))
    return im.crop((AT, 0, CW, 48))


def _pot(im, x, y, fish):
    d = ImageDraw.Draw(im)
    if fish:
        im.alpha_composite(fish, (x - 6, y - 8))
        im.alpha_composite(fish, (x - 1, y - 9))
    d.rectangle((x - 7, y - 10, x + 7, y), outline=(184, 134, 84))
    for q in (-3, 1, 5):
        d.line((x + q, y - 10, x + q, y), fill=(150, 104, 66))
    d.line((x - 7, y - 5, x + 7, y - 5), fill=(208, 160, 104))
    d.rectangle((x - 8, y - 11, x + 8, y + 1), outline=INK)


def _splash(node, k):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    if node == POT and k > 5:
        return im
    for i in range(2):
        if k < 8:
            _ring(d, k * 1.5 + 2 - i * 4)
    r = random.Random(3)
    for i in range(18):
        vx, vy, u = r.uniform(-1.5, 1.5), r.uniform(1.4, 3.6), k + .6
        x, y = FX + vx * k * 1.2, FY - vy * u * 1.25 + .5 * u * u
        if y < FY:
            d.rectangle((x, y, x + i % 2, y), fill=FOAM if i % 3 else SPRAY)
    if k < 3 and node != POT:
        for q in range(-4, 5):
            d.line((FX + q, FY, FX + q * 1.4, FY - (7 - k * 2) * (1 - abs(q) / 6)), fill=FOAM if q % 2 else SPRAY)
    return im


def _landing(node, k, fish):
    """The catch k frames after it left the water, on its way into the creel."""
    im, u = _splash(node, k), k / 8
    if k > 8:
        return im
    if node == POT:  # tipped out of the pot
        for i in range(3):
            v = max(0, min(1, u * 1.3 - i * .12))
            x, y = FX - 4 + (CREEL + 6 - FX + 4) * v, 18 + 18 * v * v - 9 * math.sin(math.pi * v)
            if v < 1:
                im.alpha_composite(fish.rotate(k * 50 + i * 90, Image.NEAREST), (int(x) - 5, max(0, int(y) - 5)))
        return im
    v = .12 + u * .88
    x, y = FX + (CREEL + 7 - FX) * u, FY - 2 - 30 * math.sin(math.pi * v)
    d = ImageDraw.Draw(im)
    if k < 7:  # on the line, off the rod as it stands by then (frames of 14 fps)
        tip = points(IMPACT if k < 2 else RECOVER if k < 3 else RECOVER + 1)[3]
        d.line((*tip, x, y), fill=LINE)
    b = fish.rotate(-80 + k * 9 + (10 if k % 2 else -10), Image.NEAREST, expand=True)
    im.alpha_composite(b, (max(0, int(x - b.width / 2)), max(0, int(y - 2))))
    for i in range(4):  # dripping
        q = y + 8 + i * 4 + k % 3
        if q < FY:
            d.point((x + i * 5 % 7 - 3 + k, q), fill=(200, 232, 244))
    return im


def creel(n, fish):
    """The basket on the bank, the tails of n fish poking out."""
    im, x, y = Image.new("RGBA", (CW, 48)), CREEL, 46
    ImageDraw.Draw(im).ellipse((x - 2, y - 1, x + 15, y + 1), fill=(20, 24, 14, 90))
    for i in range(n):
        b = fish.rotate((70, 105, 80, 95, 88)[i], Image.NEAREST, expand=True)
        im.alpha_composite(b, (x - 3 + (0, 5, 2, 7, 4)[i], y - 15 - (0, 1, 2, 1, 4)[i]))

    def box(d):
        d.polygon([(x - 1, y - 7), (x + 13, y - 7), (x + 11, y), (x + 1, y)], fill=(176, 130, 78))
        d.line((x - 1, y - 7, x + 13, y - 7), fill=(220, 178, 116))
        for q in range(x + 1, x + 12, 3):
            d.line((q, y - 5, q, y - 1), fill=(136, 96, 60))
        d.line((x + 1, y - 3, x + 11, y - 3), fill=(202, 156, 98))
    im.alpha_composite(_outlined(box))
    return im.crop((AT, 0, CW, 48))


def spot_clips(node, small):
    """The spot's clips in strip mode. small(px): its catch as a sprite that size."""
    cut = lambda im: im.crop((AT, 0, CW, 48))
    on = small(9 if node == POT else 20 if node in BIG else 16)
    return {"work": [work(node, f, on) for f in range(FRAMES)], "burst": [cut(_splash(node, k)) for k in range(9)],
            "find": [cut(_landing(node, k, on)) for k in range(9)], "creel": [creel(n, small(12)) for n in range(6)]}
