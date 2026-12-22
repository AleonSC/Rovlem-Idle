"""Herblore at work in strip mode (WorkScene.cs; mockups/herblore-strip): the brewer, their cauldron and the potion rack. The
places behind are brew_strip.py; Cooking's teas keep the small cauldron and the "brew" pose (anim.py), as do Herblore's
"_idle" and "_hit" (the fallback).

"player_brew_strip"  the brewer, 26 frames (chore_poses.py: 24 of wind-up, the impact, the recovery), WPX px square, their own 48 px
                     frame at the bottom left: throws the herbs in, stirs with the paddle (its band is the tool tier), dips a
                     flask, holds it up and throws it to the rack. Idle: hands at rest
Per potion, "brew_<potion>_...":
  "work"    what's worked, frame for frame with the brewer: the cauldron and the recipe's herbs. "rest": it alone
  "glow"    over it, never tinted by the hour: the brew (murk that turns the potion's colour), its light, and the flask in hand
  "simmer"  over that, a loop by the clock: the fire, the swirl, and what rises off this potion (RISES)
  "creel"   the 0-5 potions on the rack ("brew_rack", one for all: the hour tints it, not them). "find0".."find4": the new one
            flies to its place; the fifth makes all sparkle
  "burst"   a click's splash
All are drawn on one canvas CW wide, the brewer's frame starting PX in; you are seen at 3x, where only the lowest 42 px show."""
import math

from PIL import Image, ImageDraw

from . import arms
from .chore_poses import AT, BURST, IMPACT, RECOVER, bits, lerp, outline, shade
from .core import hexc
from .herblore import POTIONS

HANDS, STAGES, SIMMER, FLY = RECOVER + 1, 5, 16, 5
CW, PX, WPX = 112, 12, 64
RACK_AT, FIND_AT, FIND_PX = 52, 36, 64  # WorkScene.cs RackAt, FlaskAt, FlaskPx: where the "creel" and "find" frames start in the brewer's
POT, RIM, RX, RACK = 59, 27, 12, 79  # the cauldron's middle, its rim's y and half its mouth; the rack's left post
IRON, WOOD, SWAMP, TAU = (62, 60, 74), (150, 104, 66), (92, 104, 84), math.tau
VERB = "brew_strip"
#  potion: what goes in (as ContentDb.Herblore.cs's rows), what rises off it
BREWS = {
    "nettle_draught": (("weeds",), "leaf"), "ashen_draught": (("ash",), "ember"), "berry_brawn": (("wild_berries", "bones"), "bubble"),
    "barkskin_tonic": (("bark_basic",), "leaf"), "sage_focus": (("sage",), "leaf"), "mint_mending": (("mint",), "leaf"),
    "mushroom_might": (("mushroom", "bones"), "bubble"), "thyme_haste": (("thyme",), "bubble"),
    "lavender_focus": (("lavender", "feather"), "leaf"), "moonleaf_fortune": (("moonleaf",), "star"),
    "sunfruit_vigor": (("sunfruit", "mint"), "ember"), "glowcap_fury": (("glowcap", "hide_wyvern"), "ember"),
    "starfruit_swiftness": (("starfruit", "thyme"), "star"), "starbloom_elixir": (("starbloom", "hide_drake"), "star"),
}


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a[:3], b[:3]))


def blank():
    return Image.new("RGBA", (CW, 48))


def lay(*fns):
    """Each drawn on one layer, outlined as one."""
    im = blank()
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def keys(f, ks):
    """The values at frame f between key frames (frame, value...)."""
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [math.floor(lerp(p, q, k) + 0.5) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


# ---------------------------------------------------------------- the brewer

THROW = [(0, 37, 29), (2, 43, 20), (3, 48, 19), (5, 48, 21)]  # the hand with the herbs, up to frame 5
FLASK = [(17, 44, 24), (18, 50, 30), (19, 51, 31), (21, 46, 21), (23, 44, 21)]  # and with the flask, from 17
STIR = (6, 17)
DIPS = (6, 9, 12, 15, 18)  # frames the body leans into the paddle


def paddle(f):
    """The paddle at frame f: (its top's x, y, its blade's x, y)."""
    a = (f - STIR[0]) / (STIR[1] - STIR[0]) * TAU * 2
    return 42 + 3 * math.cos(a), 15 + 1.5 * math.sin(a), POT + 8 * math.cos(a), RIM - 2 + 1.4 * math.sin(a)


def worker(f, body, skin, steel, bob=0, idle=False):
    """One WPX px frame. body(dy, kneel): draws the brewer without arms, dy px lower."""
    im = blank()
    im.alpha_composite(body(bob + (0 if idle else int(f in DIPS)), False), (PX, 0))
    if idle:
        hands = [(36, 32), (32, 32)]
    elif f < STIR[0]:
        hands = [(38, 26 if f > 1 else 31), keys(f, THROW)]
    elif f < STIR[1]:
        hx, hy, tx, ty = paddle(f)
        on = lambda k: (lerp(hx, tx, k), lerp(hy, ty, k))
        im.alpha_composite(lay(lambda d: d.line((int(hx) - 2, int(hy) - 4, int(tx), int(ty)), fill=WOOD, width=2),
                               lambda d: d.line(tuple(int(v) for v in on(.72) + on(.86)), fill=steel, width=2)))
        hands = [tuple(math.floor(v + .5) for v in on(k)) for k in (.42, 0)]
    elif f < IMPACT:
        x, y = keys(f, FLASK)
        hands = [(38, 31), (x - 1, y - 9) if f in (18, 19) else (x, y - 1)]  # in the brew, it's held by the neck
    else:
        hands = [(38, 31), (52, 19) if f == IMPACT else (47, 24)]
    sx, sy = 17 + PX, 29 + bob
    for hx, hy in hands:
        px = arms.hand_pixels(hx, hy, skin, way=(hx - sx, hy - sy))  # floating hands, the crew's as yours
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    out = Image.new("RGBA", (WPX, WPX))
    out.alpha_composite(im.crop((PX, 0, PX + WPX, 48)), (0, WPX - 48))
    return out


# ---------------------------------------------------------------- the cauldron

def flask(d, x, y, shape, c, full=True):
    """A flask 7 px wide, its foot at y, x its middle."""
    glass = (206, 230, 238)
    if shape == "tall":
        d.rectangle((x - 2, y - 8, x + 2, y), fill=glass)
        if full:
            d.rectangle((x - 2, y - 6, x + 2, y), fill=c)
            d.line((x - 2, y - 6, x + 2, y - 6), fill=shade(c, 1.35))
    else:
        d.rectangle((x - 1, y - 8, x + 1, y - 5), fill=glass)
        for k, w in enumerate((2, 3, 3, 3, 2)):
            d.line((x - w, y - 4 + k, x + w, y - 4 + k), fill=c if full and k else glass)
        if full:
            d.line((x - 3, y - 3, x + 3, y - 3), fill=shade(c, 1.3))
    d.line((x - 1, y - 3, x - 1, y - 2), fill=(255, 255, 255))
    if full:
        d.rectangle((x - 1, y - 11 + (shape == "tall"), x + 1, y - 9), fill=(243, 205, 117) if shape == "elixir" else (168, 116, 70))


def spark(d, x, y, c, r=2):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)


def pot():
    im = blank()
    ImageDraw.Draw(im).rectangle((40, 45, 76, 47), fill=(20, 20, 18, 150))
    im.alpha_composite(lay(lambda d: [d.line((POT - 11 + q * 5, 46, POT - 3 + q * 5, 44), fill=(110, 72, 48), width=2) for q in range(4)]))

    def iron(d):
        for q in (-9, 9):
            d.line((POT + q, 38, POT + q + (1 if q > 0 else -1), 45), fill=IRON, width=2)
        d.pieslice((POT - 14, RIM - 11, POT + 14, RIM + 15), 0, 180, fill=IRON)
        d.rectangle((POT - 14, RIM, POT + 14, RIM + 3), fill=IRON)
        d.arc((POT - 12, RIM - 8, POT + 12, RIM + 13), 100, 165, fill=shade(IRON, 1.7))
        d.arc((POT - 13, RIM - 10, POT + 13, RIM + 14), 10, 80, fill=shade(IRON, .62), width=2)
        d.arc((POT - 11, RIM - 9, POT + 11, RIM + 14), 60, 120, fill=(150, 84, 60))  # the fire on its belly
        d.rectangle((POT - 15, RIM - 1, POT + 15, RIM + 1), fill=shade(IRON, 1.45))
        d.line((POT - 15, RIM - 1, POT + 15, RIM - 1), fill=shade(IRON, 2))
        for q in (-16, 16):
            d.rectangle((POT + q - 1, RIM + 3, POT + q + 1, RIM + 6), fill=(190, 150, 84))
        d.ellipse((POT - RX - 1, RIM - 5, POT + RX + 1, RIM + 1), fill=shade(IRON, .7))
    im.alpha_composite(lay(iron))
    return im


def work(potion, f, small):
    """The cauldron, and the herbs: the first in the hand, then all falling in. small(item, px): the item's sprite, px big."""
    im = pot()
    if f < STIR[0]:
        x, y = keys(f, THROW)
        for i, item in enumerate(BREWS[potion][0]):
            if i == 0 and f < 4:
                h, at = small(item, 13), None
                im.alpha_composite(h, (x - h.width // 2 + 2, max(0, y - h.height)))
            elif f >= 4 - 2 * i:
                h, fy = small(item, 11), (15, 19)[f - 4] if i == 0 else (8, 11, 15, 19)[f - 2]
                im.alpha_composite(h.crop((0, 0, h.width, max(1, min(h.height, RIM - 3 - fy)))), (POT - h.width // 2 - 3 + i * 9, fy))
    return im


def glow(potion, f):
    col, shape = hexc(POTIONS[potion][0])[:3], POTIONS[potion][1]
    k = min(1, max(0, (f - 5) / 11)) if f < IMPACT else .6 if f == IMPACT else .3  # how far the brew has turned
    brew, im = mix(SWAMP, col, .25 + .75 * k), blank()
    for q, a in ((17, 22), (13, 30), (9, 38)):  # its light on the air
        g = blank()
        ImageDraw.Draw(g).ellipse((POT - q, RIM - 4 - q, POT + q, RIM), fill=shade(brew, 1.25) + (int(a * (.4 + .6 * k)),))
        im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    d.ellipse((POT - RX, RIM - 4, POT + RX, RIM), fill=brew)
    d.arc((POT - RX, RIM - 4, POT + RX, RIM), 180, 360, fill=shade(brew, .74))
    if 5 <= f <= 7:  # the splash
        u = (f - 4) / 3
        for q in range(9):
            x, y = int(POT + (q - 4) * (1 + 1.6 * u)), int(RIM - 5 - (9 - abs(q - 4) * 1.5) * math.sin(u * 2.4))
            d.rectangle((x, y, x + 1, y + 1), fill=shade(brew, 1.5))
    if STIR[1] <= f < IMPACT:
        x, y = keys(f, FLASK)
        if f in (18, 19):  # dipped: only what's above the brew shows
            fl = lay(lambda d: flask(d, x + 3, y - 2, shape, col, f == 19))
            fl.paste((0, 0, 0, 0), (0, RIM - 1, CW, 48))
            im.alpha_composite(fl)
        else:
            im.alpha_composite(lay(lambda d: flask(d, x + 2, y - 2, shape, col, f > 19)))
        if f > 20:
            spark(ImageDraw.Draw(im), 51, 12, (255, 252, 226), 1 + f % 2)
    return im


def simmer(potion, i):
    """Frame i of the fire and the bubbling brew."""
    col, rises = hexc(POTIONS[potion][0])[:3], BREWS[potion][1]
    im, t = blank(), i / SIMMER
    d = ImageDraw.Draw(im)
    for q in range(7):
        h = 4 + math.floor(2.4 * math.sin(TAU * t * 3 + q * 2.1) + .5) + (3 - abs(q - 3)) // 2
        x = POT - 9 + q * 3
        d.polygon([(x - 2, 45), (x + 2, 45), (x, 44 - h)], fill=(240, 98, 40))
        d.line((x, 45, x, 45 - h // 2), fill=(255, 206, 92))
    for q in range(9):  # the swirl
        a = TAU * t + q * .55
        for s, k in ((1, 1.5), (-1, 1.3)):
            d.point((int(POT + s * (2 + q) * math.cos(a) + .5), int(RIM - 2 + s * (2 + q) * .14 * math.sin(a) + .5)), fill=shade(col, k))
    c = shade(col, 1.4)
    for q in range(6):  # what rises
        u = (t + q / 6) % 1
        x, y = int(POT - 9 + q * 41 % 19 + 2.5 * math.sin(u * 7 + q)), int(RIM - 4 - u * 21)
        if rises == "star":
            spark(d, x, y, mix(c, (255, 255, 240), .5), 1 if u < .3 or u > .75 else 2)
        elif rises == "ember":
            d.rectangle((x, y, x + (u < .5), y + (u < .5)), fill=(255, int(210 - 110 * u), 80))
        elif rises == "leaf":
            d.line((x, y, x + 2, y - 1), fill=c)
            d.point((x + 1, y - q % 2), fill=shade(col, 1.15))
        elif u < .85:
            r = 1 + q % 2
            d.ellipse((x - r, y - r, x + r, y + r), outline=c)
    return im


# ---------------------------------------------------------------- the rack

SLOTS = [(RACK + 5, 25), (RACK + 14, 25), (RACK + 23, 25), (RACK + 9, 40), (RACK + 18, 40)]


def rack():
    im = blank()
    ImageDraw.Draw(im).rectangle((77, 45, 107, 47), fill=(20, 20, 18, 150))

    def shelves(d):
        for x in (RACK, RACK + 26):
            d.rectangle((x, 13, x + 1, 45), fill=WOOD)
        d.rectangle((RACK + 2, 14, RACK + 25, 42), fill=(70, 48, 40))
        for y in (26, 41):
            d.rectangle((RACK - 1, y, RACK + 28, y + 1), fill=shade(WOOD, 1.3))
            d.line((RACK - 1, y + 2, RACK + 28, y + 2), fill=shade(WOOD, .7))
        d.polygon([(RACK - 2, 13), (RACK + 1, 9), (RACK + 26, 9), (RACK + 29, 13)], fill=shade(WOOD, 1.15))
        d.line((RACK + 1, 9, RACK + 26, 9), fill=shade(WOOD, 1.5))
    im.alpha_composite(lay(shelves))
    return window(im, RACK_AT)


def shelved(potion, n):
    col, shape = hexc(POTIONS[potion][0])[:3], POTIONS[potion][1]
    im = blank()
    for x, y in SLOTS[:n]:
        im.alpha_composite(lay(lambda d: flask(d, x, y, shape, col)))
    return im


def find(potion, slot):
    """The new potion flies to its place, then a ring of its colour; the fifth sets the whole rack sparkling."""
    col, shape = hexc(POTIONS[potion][0])[:3], POTIONS[potion][1]
    ex, ey, out = SLOTS[slot][0], SLOTS[slot][1], []
    last = slot == STAGES - 1
    for i in range(FLY + (10 if last else 5)):
        im, u = blank(), min(1, (i + 1) / FLY)
        x, y = int(lerp(50, ex, u) + .5), int(max(11, lerp(16, ey, u) - 5 * math.sin(math.pi * u)) + .5)
        im.alpha_composite(lay(lambda d: flask(d, x, y, shape, col)))
        if i >= FLY:
            d, k = ImageDraw.Draw(im), i - FLY
            if k < 5:
                for q in range(8):
                    a = q * TAU / 8
                    d.point((int(ex + math.cos(a) * (4 + k * 1.2) + .5), int(ey - 5 + math.sin(a) * (4 + k * 1.2) + .5)), fill=mix(col, (255, 250, 220), .6))
            if last:
                for q, (sx, sy) in enumerate(SLOTS):
                    spark(d, sx + 2, sy - 8, (255, 248, 210), 1 + (q + k // 2) % 2)
        out.append(window(im, FIND_AT, FIND_PX))
    return out


# ---------------------------------------------------------------- the clips

def window(im, at, px=48):
    """The px square frame that starts `at` px into the brewer's, its foot on the ground."""
    out = Image.new("RGBA", (px, px))
    out.alpha_composite(im.crop((PX + at, 0, PX + at + px, 48)), (0, px - 48))
    return out


def splash(potion, k):
    im = Image.new("RGBA", (FIND_PX, FIND_PX))
    col = hexc(POTIONS[potion][0])[:3]
    bits(im, [col, shade(col, 1.4)], POT - PX - FIND_AT, RIM - 5 + FIND_PX - 48, k + 1, 9, 4)
    return im


def clips(potion, small):
    at = lambda im: window(im, AT)
    out = {
        "work": [at(work(potion, f, small)) for f in range(HANDS)], "rest": [at(pot())],
        "glow": [at(glow(potion, f)) for f in range(HANDS)], "simmer": [at(simmer(potion, i)) for i in range(SIMMER)],
        "creel": [window(shelved(potion, n), RACK_AT) for n in range(STAGES + 1)],
        "burst": [splash(potion, k) for k in range(BURST)],
    }
    out.update(("find%d" % s, find(potion, s)) for s in range(STAGES))
    return out
