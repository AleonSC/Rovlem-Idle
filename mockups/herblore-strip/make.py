"""Mockup: Herblore's animation bar as a living strip (run from the repo's root, about a minute)."""
import functools
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arms  # noqa: E402
from art.chore_poses import lerp, outline  # noqa: E402
from art.herblore import POTIONS  # noqa: E402
from artgen import hexc  # noqa: E402

import places  # noqa: E402

A, OUT = "Assets/Resources/Art/", "mockups/herblore-strip/"
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
#  potion: name, level, place, what goes in, what rises off the brew
BREWS = dict(
    nettle_draught=("Nettle Draught", 1, "cottage", ["weeds"], "leaf"), ashen_draught=("Ashen Draught", 8, "burners", ["ash"], "ember"),
    berry_brawn=("Berry Brawn", 10, "cottage", ["wild_berries", "bones"], "bubble"), barkskin_tonic=("Barkskin Tonic", 20, "deepwood", ["bark_basic"], "leaf"),
    sage_focus=("Sage Focus", 30, "physic", ["sage"], "leaf"), mint_mending=("Mint Mending", 35, "physic", ["mint"], "leaf"),
    mushroom_might=("Mushroom Might", 42, "deepwood", ["mushroom", "bones"], "bubble"), thyme_haste=("Thyme Haste", 48, "physic", ["thyme"], "bubble"),
    lavender_focus=("Lavender Focus", 55, "physic", ["lavender", "feather"], "leaf"), moonleaf_fortune=("Moonleaf Fortune", 58, "circle", ["moonleaf"], "star"),
    sunfruit_vigor=("Sunfruit Vigor", 66, "stillhouse", ["sunfruit", "mint"], "ember"), glowcap_fury=("Glowcap Fury", 80, "deepwood", ["glowcap", "hide_wyvern"], "ember"),
    starfruit_swiftness=("Starfruit Swiftness", 88, "stillhouse", ["starfruit", "thyme"], "star"), starbloom_elixir=("Starbloom Elixir", 95, "circle", ["starbloom", "hide_drake"], "star"))
SECS = lambda b: 3.0 + BREWS[b][1] / 25  # ContentDb.Herblore.cs
CW, PX = 112, 12  # a lane's canvas, and where the worker's 48 px frame starts on it
POT, RIM, RX = 59, 27, 12  # the cauldron's middle, its rim's y, half its mouth
RACK = 79
IRON, WOODC, SWAMP = (62, 60, 74), (150, 104, 66), (92, 104, 84)
sh = places.shade
mix = lambda a, b, k: tuple(int(p + (q - p) * k) for p, q in zip(a[:3], b[:3]))


def lay(*fns, edge=True):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im) if edge else im


def keys(f, ks):
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(lerp(p, q, k)) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


@functools.lru_cache(None)
def body(who, dy):
    return anim.render48(anim.player_pose(0, dy, who, None, "harvest", arm=False))


def hand(im, who, x, y):
    """A hand at canvas x, y (yours floats; the others' have an arm)."""
    look = anim.LOOKS[who]
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    sx, sy = 17 + PX, 29
    if arms.floats(cloth):
        px = arms.hand_pixels(x, y, skin, way=(x - sx, y - sy))
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
        return
    al = lambda t: (sx + (x - sx) * t, sy + (y - sy) * t)
    im.alpha_composite(lay(lambda d: d.line((sx, sy, x, y), fill=skin, width=2), lambda d: d.line((sx, sy) + al(0.7), fill=cloth, width=3),
                           lambda d: d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=skin)))


@functools.lru_cache(None)
def herb(name, px=13):
    """The real item, small enough to hold."""
    im = op("Items/%s.png" % name)
    im = im.crop(im.getbbox())
    k = px / max(im.size)
    a = np.asarray(im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)).copy()
    a[..., 3] = np.where(a[..., 3] > 120, 255, 0)
    return Image.fromarray(a, "RGBA")


def flask(d, x, y, shape, c, full=True):
    """A flask 7 px wide, its foot at y, x its middle."""
    glass = (206, 230, 238)
    if shape == "tall":
        d.rectangle((x - 2, y - 8, x + 2, y), fill=glass)
        if full:
            d.rectangle((x - 2, y - 6, x + 2, y), fill=c)
            d.line((x - 2, y - 6, x + 2, y - 6), fill=sh(c, 1.35))
    else:
        d.rectangle((x - 1, y - 8, x + 1, y - 5), fill=glass)
        for k, w in enumerate((2, 3, 3, 3, 2)):
            d.line((x - w, y - 4 + k, x + w, y - 4 + k), fill=c if full and k else glass)
        if full:
            d.line((x - 3, y - 3, x + 3, y - 3), fill=sh(c, 1.3))
    d.line((x - 1, y - 3, x - 1, y - 2), fill=(255, 255, 255))
    if full:
        d.rectangle((x - 1, y - 11 + (shape == "tall"), x + 1, y - 9), fill=(243, 205, 117) if shape == "elixir" else (168, 116, 70))


def spark(d, x, y, c, r=2):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)


def slot(i):  # three on the top shelf, two under
    return (RACK + 5 + i * 9, 25) if i < 3 else (RACK + 9 + (i - 3) * 9, 40)


def lane(b, who, at, shelf=True):
    """A worker at time `at`: five potions fill the rack. -> [(layer, does it take the hour's tint)], seconds since the last."""
    secs = SECS(b)
    done, since = int(at / secs), at % secs
    p = since / secs
    f = 24 if done and since < .1 else 25 if done and since < .22 else min(23, int(p * 24))
    n = done % 5
    if done and n == 0 and since < .9:
        n = 5  # the full rack is shown a moment
    fly = since if done else None
    col, shape = hexc(POTIONS[b][0])[:3], POTIONS[b][1]
    things, rises = BREWS[b][3], BREWS[b][4]
    # the brew turns from murk to the potion's colour as it is stirred
    k = 0 if f < 5 else min(1, (f - 5) / 11) if f < 24 else 1
    brew = mix(SWAMP, col, .25 + .75 * k) if f < 24 else mix(col, SWAMP, .2)
    dy = 1 if f in (6, 9, 12, 15, 18) else 0
    out = []
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((40, 45, 104, 47), fill=(20, 20, 18, 150))

    # the rack
    def rack(d):
        for x in (RACK, RACK + 26):
            d.rectangle((x, 13, x + 1, 45), fill=WOODC)
        d.rectangle((RACK + 2, 14, RACK + 25, 42), fill=(70, 48, 40))
        for y in (26, 41):
            d.rectangle((RACK - 1, y, RACK + 28, y + 1), fill=sh(WOODC, 1.3))
            d.line((RACK - 1, y + 2, RACK + 28, y + 2), fill=sh(WOODC, .7))
        d.polygon([(RACK - 2, 13), (RACK + 1, 9), (RACK + 26, 9), (RACK + 29, 13)], fill=sh(WOODC, 1.15))
        d.line((RACK + 1, 9, RACK + 26, 9), fill=sh(WOODC, 1.5))
    if shelf:
        im.alpha_composite(lay(rack))
    # the cauldron on its fire
    im.alpha_composite(lay(lambda d: [d.line((POT - 11 + q * 5, 46, POT - 3 + q * 5, 44), fill=(110, 72, 48), width=2) for q in range(4)]))
    out.append((im, True))
    em = Image.new("RGBA", (CW, 48))  # gives its own light
    d = ImageDraw.Draw(em)
    for q in range(7):
        h = 4 + round(2.4 * math.sin(at * 11 + q * 2.1)) + (3 - abs(q - 3)) // 2
        x = POT - 9 + q * 3
        d.polygon([(x - 2, 45), (x + 2, 45), (x, 44 - h)], fill=(240, 98, 40))
        d.line((x, 45, x, 45 - h // 2), fill=(255, 206, 92))
    out.append((em, False))

    im = Image.new("RGBA", (CW, 48))

    def pot(d):
        for q in (-9, 9):
            d.line((POT + q, 38, POT + q * 1.15, 45), fill=IRON, width=2)
        d.pieslice((POT - 14, RIM - 11, POT + 14, RIM + 15), 0, 180, fill=IRON)
        d.rectangle((POT - 14, RIM, POT + 14, RIM + 3), fill=IRON)
        d.arc((POT - 12, RIM - 8, POT + 12, RIM + 13), 100, 165, fill=sh(IRON, 1.7))
        d.arc((POT - 13, RIM - 10, POT + 13, RIM + 14), 10, 80, fill=sh(IRON, .62), width=2)
        d.arc((POT - 11, RIM - 9, POT + 11, RIM + 14), 60, 120, fill=(150, 84, 60))  # the fire on its belly
        d.rectangle((POT - 15, RIM - 1, POT + 15, RIM + 1), fill=sh(IRON, 1.45))
        d.line((POT - 15, RIM - 1, POT + 15, RIM - 1), fill=sh(IRON, 2))
        for q in (-16, 16):
            d.rectangle((POT + q - 1, RIM + 3, POT + q + 1, RIM + 6), fill=(190, 150, 84))
        d.ellipse((POT - RX - 1, RIM - 5, POT + RX + 1, RIM + 1), fill=sh(IRON, .7))
    im.alpha_composite(lay(pot))
    im.alpha_composite(body(who, dy), (PX, 0))
    out.append((im, True))

    em = Image.new("RGBA", (CW, 48))
    g = Image.new("RGBA", (CW, 48))
    gd = ImageDraw.Draw(g)
    for q, a in ((17, 22), (13, 30), (9, 38)):  # its light on the air
        gd.ellipse((POT - q, RIM - 4 - q, POT + q, RIM), fill=sh(brew, 1.25) + (int(a * (.4 + .6 * k)),))
        em.alpha_composite(g)
        g.paste((0, 0, 0, 0), (0, 0, CW, 48))
    d = ImageDraw.Draw(em)
    d.ellipse((POT - RX, RIM - 4, POT + RX, RIM), fill=brew)
    d.arc((POT - RX, RIM - 4, POT + RX, RIM), 180, 360, fill=sh(brew, .74))
    a = at * 5  # the swirl
    for q in range(9):
        r = 2 + q
        d.point((POT + r * math.cos(a + q * .55), RIM - 2 + r * .14 * math.sin(a + q * .55)), fill=sh(brew, 1.5))
        d.point((POT - r * math.cos(a + q * .55), RIM - 2 - r * .14 * math.sin(a + q * .55)), fill=sh(brew, 1.3))
    for q in range(7):  # what rises off it
        u = (at * .7 + q * .143) % 1
        x, y = POT - 9 + q * 41 % 19 + 2.5 * math.sin(u * 7 + q), RIM - 4 - u * 21
        c = sh(brew, 1.4)
        if rises == "star" and k > .4:
            spark(d, x, y, mix(c, (255, 255, 240), .5), 1 if u < .3 or u > .75 else 2)
        elif rises == "ember" and k > .4:
            d.rectangle((x, y, x + (u < .5), y + (u < .5)), fill=(255, int(210 - 110 * u), 80))
        elif rises == "leaf" and k > .4:
            d.line((x, y, x + 2, y - 1), fill=c)
            d.point((x + 1, y - 1 if q % 2 else y), fill=sh(brew, 1.15))
        elif u < .8:
            r = 1 + q % 2
            d.ellipse((x - r, y - r, x + r, y + r), outline=c)
    if 5 <= f <= 7:  # the splash
        for q in range(9):
            u = (f - 4) / 3
            x = POT + (q - 4) * (1 + 1.6 * u)
            d.rectangle((x, RIM - 5 - (9 - abs(q - 4) * 1.5) * math.sin(u * 2.4), x + 1, RIM - 4 - (9 - abs(q - 4) * 1.5) * math.sin(u * 2.4)), fill=sh(brew, 1.5))
    out.append((em, False))

    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    if f < 6:  # the herbs go in, one hand each
        two = len(things) > 1
        x, y = keys(f, [(0, 37, 29), (2, 43, 20), (3, 48, 19), (5, 48, 21)])
        if f < 4:
            h = herb(things[0])
            im.alpha_composite(h, (x - h.width // 2 + 2, max(0, y - h.height)))
        for i, th in enumerate(things):  # falling
            if f >= 4 - i or (i and not f < 1):
                h = herb(th, 11)
                fy = [11, 15, 19][min(2, max(0, f - 3))] if i == 0 else [8, 11, 15, 19][min(3, max(0, f - 2))]
                if f < 6 and (i == 0 or f >= 2):
                    im.alpha_composite(h.crop((0, 0, h.width, max(1, min(h.height, RIM - 3 - fy)))), (POT - h.width // 2 - 3 + i * 9, fy))
        hand(im, who, x, y)
        hand(im, who, 38, 26 if two and f > 1 else 31)
    elif f < 17:  # stirring: the paddle goes round in the mouth
        a = (f - 6) / 11 * TAU2
        tx, ty = POT + 8 * math.cos(a), RIM - 2 + 1.4 * math.sin(a)
        hx, hy = 42 + 3 * math.cos(a), 15 + 1.5 * math.sin(a)
        steel = (184, 192, 206)
        im.alpha_composite(lay(lambda d: d.line((hx - 2, hy - 4, tx, ty), fill=WOODC, width=2),
                               lambda d: d.line((lerp(hx, tx, .72), lerp(hy, ty, .72), lerp(hx, tx, .86), lerp(hy, ty, .86)), fill=steel, width=2)))
        ImageDraw.Draw(im).line((tx - 3, ty + 1, tx + 3, ty + 1), fill=sh(brew, 1.5))
        hand(im, who, round(lerp(hx, tx, .42)), round(lerp(hy, ty, .42)))
        hand(im, who, round(hx), round(hy))
    else:  # a flask dipped, held up to the light, set on the rack
        if f < 24:
            x, y = keys(f, [(17, 44, 24), (18, 50, 30), (19, 51, 31), (21, 46, 21), (23, 44, 21)])
            full = f >= 19
            if f in (18, 19):
                fl = lay(lambda d: flask(d, x + 3, y - 2, shape, col, full))
                ImageDraw.Draw(fl).rectangle((0, RIM - 1, CW, 48), fill=(0, 0, 0, 0))
                im.alpha_composite(fl)
                hand(im, who, x - 1, y - 9)
            else:
                im.alpha_composite(lay(lambda d: flask(d, x + 2, y - 2, shape, col, full)))
                hand(im, who, x, y - 1)
            hand(im, who, 38, 31)
        else:
            hand(im, who, 52, 19)
            hand(im, who, 38, 31)
    out.append((im, True))
    im = Image.new("RGBA", (CW, 48))  # the potions keep their colour after dark
    landed = fly is None or fly > .34
    for i in range(0 if not shelf else n if landed else max(0, n - 1)):
        im.alpha_composite(lay(lambda d: flask(d, *slot(i), shape, col)))
    if not landed and shelf:
        u = min(1, fly / .32)
        ex, ey = slot((n or 5) - 1)
        im.alpha_composite(lay(lambda d: flask(d, round(lerp(50, ex, u)), round(max(11, lerp(16, ey, u) - 5 * math.sin(math.pi * u))), shape, col)))
    out.append((im, False))

    em = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(em)
    if 21 <= f < 24:
        spark(d, 51, 12, (255, 252, 226), 1 + f % 2)
    if shelf and fly is not None and .32 < fly < .8:
        x, y = slot((n or 5) - 1)
        u = (fly - .32) / .48
        for q in range(8):
            a = q * TAU2 / 16
            d.point((x + math.cos(a) * (4 + 5 * u), y - 5 + math.sin(a) * (4 + 5 * u)), fill=mix(col, (255, 250, 220), .6))
        if n == 5:
            for i in range(5):
                x, y = slot(i)
                spark(d, x + 2, y - 8, (255, 248, 210), 1 + (i + int(fly * 12)) % 2)
    out.append((em, False))
    return out, since


TAU2 = math.tau * 2


@functools.lru_cache(500)
def place(pl, look, i):
    im = op("FarmStrip/sky_%s.png" % look).copy()
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0.png"))
    im.alpha_composite(m.tinted(op("FarmStrip/clouds_light.png"), look))
    im.alpha_composite(places.scene(pl, look, i / 24))
    return im


def bar(w, b, crew, look, t, OFF=17, bt=None):
    """You at 3x, workers at 2x further back, the place at 3x: WorkScene.PlaceLanes' close-up numbers."""
    H, portrait, Z = 144, w < 700, 3
    name, secs = BREWS[b][0], SECS(b)
    im = Image.new("RGBA", (w, H))
    bg = place(BREWS[b][2], look, int((t if bt is None else bt) * 6) % 24)
    vis = w / Z
    x0 = int(480 - vis / 2)
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = 70 if portrait and crew > 1 else 92
    total = sum(units * s for s in scales)
    spare = W - total
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        layers, since = lane(b, m.WHO[i], t + i * 1.63 * secs, not (i and portrait))
        l, y = X - PX * sc, floor - 48 * sc
        for a, tint in layers:
            a = a.resize((CW * sc, 48 * sc), 0)
            a = m.tinted(a, look) if tint else a
            im.alpha_composite(a.crop((max(0, -l), max(0, -y), min(a.width, w - l), a.height)), (max(0, l), max(0, y)))
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * since / secs), y + 18), fill=(110, 88, 45))
            ic = m.item(b, 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += units * sc + gap
    if not portrait:
        f, tx = m.font(11), name.upper()
        x1 = w - 54
        x0 = x1 - d.textlength(tx, font=f) - 34
        d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + 13
        d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
        d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


def today(w, b, t):
    """Today's scene, laid out from the game's art: the cellar wall at 3x, you and the small cauldron."""
    im = Image.new("RGBA", (w, 144))
    bg = op("Anim/bg_herblore.png").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    since = t % SECS(b)
    k = 5 if since < .1 else 6 if since < .22 else min(4, int(since / SECS(b) * 5))
    x = w // 2 - 105
    n = op("Anim/brew_%s_idle.png" % b).crop((0, 0, 48, 48)).resize((144, 144), 0)
    im.alpha_composite(n, (x + 78, 0))
    im.alpha_composite(op("Anim/player_brew_iron.png").crop((k * 48, 0, k * 48 + 48, 48)).resize((144, 144), 0), (x, 0))
    return m.frame_card(im.convert("RGB"), 1)


SHOW = [("nettle_draught", "day"), ("ashen_draught", "dusk"), ("mushroom_might", "day"), ("lavender_focus", "dawn"), ("sunfruit_vigor", "day"), ("starbloom_elixir", "night")]
if __name__ == "__main__":
    m.OUT = OUT[:-1]
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    at = lambda b, n, p: SECS(b) * (n + p)
    if what in ("all", "1"):
        m.sheet([("Today", today(1250, "berry_brawn", 1.5)), ("New", bar(1250, "berry_brawn", 1, "day", at("berry_brawn", 3, .55)))], "1-before-after.png", 1)
    if what in ("all", "2"):
        m.sheet([(BREWS[b][0], bar(1250, b, 1, l, at(b, 1 + i % 4, (.1, .5, .62, .9, .4, .93)[i]))) for i, (b, l) in enumerate(SHOW)], "2-every-place.png", 1)
    if what in ("all", "3"):
        rows = [("glowcap_fury", 5, "night"), ("sage_focus", 4, "day"), ("starfruit_swiftness", 3, "dusk"), ("moonleaf_fortune", 5, "dawn"), ("barkskin_tonic", 2, "dusk")]
        m.sheet([(BREWS[b][0] + ", %d workers" % (k - 1) if k > 2 else BREWS[b][0] + ", 1 worker", bar(1250, b, k, l, at(b, 3, .5 + .08 * i))) for i, (b, k, l) in enumerate(rows)], "3-full-crew.png", 1)
    if what in ("all", "4"):
        im = Image.new("RGB", (3 * 400 + 12, 2 * 170 + 12), (18, 16, 14))
        for i, (b, k, l) in enumerate([("berry_brawn", 1, "day"), ("thyme_haste", 1, "dawn"), ("starbloom_elixir", 1, "night"), ("ashen_draught", 3, "day"), ("mushroom_might", 3, "dusk"), ("sunfruit_vigor", 5, "day")]):
            im.paste(bar(374, b, k, l, at(b, 3, .3 + .1 * i)), (12 + i % 3 * 400, 12 + i // 3 * 170))
        im.save(OUT + "4-phone.png")
    if what in ("all", "5"):  # one potion from herb to rack, for all 14
        im = Image.new("RGB", (6 * 236 + 12, 14 * 122 + 12), (74, 86, 82))
        d = ImageDraw.Draw(im)
        for j, b in enumerate(BREWS):
            d.text((12, 8 + j * 122), ("%s, level %d" % BREWS[b][:2]).upper(), font=m.font(11), fill=(250, 230, 180))
            for i, (n, p) in enumerate(((1, .14), (1, .24), (2, .5), (3, .78), (3, .95), (5, .1))):
                for a, _ in lane(b, "player", at(b, n, p))[0]:
                    a = a.resize((CW * 2, 96), 0)
                    im.paste(a, (12 + i * 236, 22 + j * 122), a)
        im.save(OUT + "5-every-potion.png")
    if what in ("all", "gif"):
        frames = []
        for k in range(96):
            rows = []
            for b, l in SHOW:  # sped up so that three potions make a loop, from two on the rack to all five
                rows.append(bar(540, b, 1, l, SECS(b) * (2 + 1e-6 + (k * 5 / 96)), bt=k * 8 / 96))
            im = Image.new("RGB", (rows[0].width * 2 + 8, 3 * (rows[0].height + 8)), (18, 16, 14))
            for i, r in enumerate(rows):
                im.paste(r, (i % 2 * (r.width + 8), i // 2 * (r.height + 8)))
            frames.append(im)
        tall = Image.new("RGB", (frames[0].width, frames[0].height * 3))
        for i, q in enumerate((3, 40, 70)):
            tall.paste(frames[q], (0, i * frames[0].height))
        pal = tall.quantize(255, dither=0)
        fr = [f.quantize(palette=pal, dither=0) for f in frames]
        fr[0].save(OUT + "6-moving.gif", save_all=True, append_images=fr[1:], duration=120, loop=0, optimize=False)
