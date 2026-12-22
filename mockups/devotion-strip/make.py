"""Mockup: Devotion's animation bar as living strips (run from the repo's root). make.py [1-6]: just that picture."""
import functools
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arms  # noqa: E402
from art import thief_strip as ts  # noqa: E402
from art.chore_poses import lerp, outline, shade  # noqa: E402
from art.devotion import FLAME, GREEN_FLAME, INCENSE, PYRE_WOODS  # noqa: E402
from artgen import hexc  # noqa: E402

import places  # noqa: E402,F401  adds the shrines to thief_strip

A, OUT = "Assets/Resources/Art/", "mockups/devotion-strip/"
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
SECS, CW, PX, TAU, FIRE_X = 3.2, 112, 12, math.tau, 82  # a lane's canvas, the worker's frame on it, the pyre's middle
STEEL, STONE = (176, 184, 198), (142, 136, 134)
# god: name, colour, what is burned, a pyre's wood
GODS = {"none": ("No patron", (255, 236, 190), "potato", "normal"), "solenne": ("Solenne", (255, 214, 96), "wheat", "oak"), "aurel": ("Aurel", (255, 236, 150), "bar_gold", "maple"),
        "meridane": ("Meridane", (84, 214, 226), "raw_salmon", "willow"), "varkhul": ("Varkhul", (255, 92, 40), "bar_iron", "ironwood"), "pellwick": ("Pellwick", (150, 240, 110), "ruby", "maple"),
        "korrath": ("Korrath", (255, 70, 58), "iron_sword", "yew"), "morvaine": ("Morvaine", (186, 150, 255), "bones", "elderwood")}


def rgb(h):
    return tuple(hexc(h)[:3])


def lay(*fns):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def keys(f, ks):
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(lerp(p, q, k)) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


@functools.lru_cache(None)
def body(who, dy):
    return anim.render48(anim.player_pose(0, dy, who, None, "harvest", arm=False))


def hand(im, who, x, y, far=False, way=(1, 0)):
    px = arms.hand_pixels(x + PX, y, hexc(anim.LOOKS[who]["skin"]), way=way, far=far)
    im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))


@functools.lru_cache(None)
def small(name, px=14):
    return op("Items/%s.png" % name).resize((px, px), Image.BOX if px == 16 else Image.NEAREST)


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(20, 24, 14, 255))


def log(d, x, y, wood, w=30):
    """A log lying along the pyre, its cut ends showing."""
    bark, end = rgb(PYRE_WOODS[wood][0]), rgb(PYRE_WOODS[wood][1])
    d.rectangle((x, y, x + w, y + 3), fill=bark)
    d.line((x, y, x + w, y), fill=shade(bark, 1.35))
    d.line((x, y + 3, x + w, y + 3), fill=shade(bark, .7))
    for q in (x - 1, x + w - 1):
        d.rectangle((q, y, q + 2, y + 3), fill=end)
        d.point((q + 1, y + 1), fill=shade(end, .7))


def cross(d, x, y, wood):
    """The layer laid the other way: only the ends are seen."""
    bark, end = rgb(PYRE_WOODS[wood][0]), rgb(PYRE_WOODS[wood][1])
    for q in range(3):
        d.rectangle((x + q * 11, y, x + q * 11 + 4, y + 3), fill=end)
        d.line((x + q * 11, y + 3, x + q * 11 + 4, y + 3), fill=bark)
        d.point((x + q * 11 + 2, y + 1), fill=shade(end, .7))


def flames(im, cx, base, h, w, cols, t, seed=0):
    """Tongues of fire, column by column: tall in the middle, licking at the edges."""
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        s = 1 - i * .24
        for x in range(-int(w * s), int(w * s) + 1):
            u = x / (w * s + .5)
            lick = .72 + .2 * math.sin(x * 1.1 + t * 13 + seed) + .14 * math.sin(x * .63 - t * 19 + seed)
            y = h * s * s ** .3 * (1 - abs(u) ** 1.5) * lick
            if y >= 1:
                d.line((cx + x, base - y, cx + x, base), fill=c)


def sigil(god, k, c):
    """The god's sign, in light."""
    im = op("Gods/god_%s.png" % god).resize((24, 24), Image.BOX)
    a = np.asarray(im).astype(np.float64)
    on = a[..., 3] > 120
    lum = a[..., :3].mean(-1)
    lum = np.clip((lum - lum[on].min()) / max(1, np.ptp(lum[on])), 0, 1)[..., None]
    a[..., :3] = np.where(lum < .5, np.array(c) * (.35 + 1.1 * lum), np.array(c) * (1.8 - 1.8 * lum) + 255 * (1.8 * lum - .8).clip(0))
    p = np.pad(on, 1)
    rim = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~on
    a[rim, :3] = (255, 252, 232)
    a[..., :3] = a[..., :3].clip(0, 255)
    a[..., 3] = (on | rim) * 255 * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def pyre(god, who, f, n, fly, t):
    """(the lane, what glows on it, how bright the fire is): lay a log, swing the censer, throw the offering on."""
    _, col, gift, wood = GODS[god]
    im, glow = Image.new("RGBA", (CW, 48)), Image.new("RGBA", (CW, 48))
    fire = [rgb(c) for c in (GREEN_FLAME if wood == "elderwood" else FLAME)]
    shadow(im, 60, 104)
    # the pyre: two courses to start with, one more a burn
    laid = n + (1 if f >= 11 and n < 5 and f < 24 else 0)
    courses = 2 + min(laid, 5) * .4
    im.alpha_composite(lay(lambda d: (d.rectangle((62, 42, 102, 46), fill=STONE), d.line((62, 42, 102, 42), fill=shade(STONE, 1.3)), [d.line((q, 43, q, 46), fill=shade(STONE, .7)) for q in (71, 82, 93)])))
    top = 42
    for i in range(int(courses)):
        top -= 4
        im.alpha_composite(lay(lambda d: log(d, 67, top, wood) if i % 2 == 0 else cross(d, 69, top, wood)))
    # the fire: embers, then taller each time; the fifth roars and then burns away
    since = fly if fly is not None else 9
    burst = max(0, 1 - abs(since - .5) / .5) if since > .25 else 0
    h = [8, 14, 19, 23, 27, 31][n] + burst * 6
    if n == 5 and since > .55:
        h = max(9, 31 - (since - .55) * 50)
    tint = burst if since > .25 else 0
    cols = [mix(c, col, min(1, tint * 1.4) * (.85 if i < 2 else .35)) for i, c in enumerate(fire)]
    flames(glow, FIRE_X, top + 5, h, 13 if n else 10, cols, t, len(who))
    d = ImageDraw.Draw(glow)
    for i in range(4 + n * 2):  # sparks
        u = (t * .8 + i * .37) % 1
        x, y = FIRE_X + (i * 7 % 21 - 10) + 3 * math.sin(u * 7 + i), top + 2 - u * (18 + h)
        if y > 0:
            d.point((x, y), fill=cols[2] if i % 2 else cols[1])
    # the worker
    dy = keys(f, [(0, 0), (4, 3), (6, 3), (9, 0), (24, 0), (25, 1)])[0]
    sx, sy, sw = 28, 19 + dy, math.sin(t * TAU / 1.6) * (.95 if 11 < f < 23 else .35)
    cx, cy = sx + PX + 5 + math.sin(sw) * 11, sy + 1 + math.cos(sw) * 11
    im.alpha_composite(body(who, dy), (PX, 0))
    smoke = Image.new("RGBA", (CW, 48))
    ds = ImageDraw.Draw(smoke)
    for i in range(7):  # the censer's smoke, left along its swing
        u = (t * .7 + i / 7) % 1
        x, y, r = cx + 4 * math.sin(u * 5 + i) + u * 5, cy - 4 - u * 22, 1 + u * 1.6
        ds.ellipse((x - r, y - r, x + r, y + r), fill=mix((222, 218, 212), col, .35) + (int(190 * (1 - u)),))
    im.alpha_composite(smoke)
    im.alpha_composite(lay(lambda d: d.line((sx + PX + 5, sy + 1, cx, cy - 3), fill=STEEL),
                           lambda d: (d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=STEEL), d.line((cx - 3, cy, cx + 3, cy), fill=shade(STEEL, .55)), d.line((cx - 1, cy - 4, cx + 1, cy - 4), fill=shade(STEEL, 1.3)))))
    ImageDraw.Draw(glow).point([(cx - 1, cy), (cx + 1, cy)], fill=(255, 150, 60))
    hand(im, who, sx + 4, sy, True)
    if f < 13:  # a log from the pile by the feet
        x, y = keys(f, [(0, 28, 32), (4, 32, 40), (6, 32, 40), (9, 34, 28), (11, 43, top - 6), (13, 38, 30)])
        if f <= 11:
            lx, ly = (30 + PX, 42) if f < 5 else (x + PX - 6, y - 1)
            im.alpha_composite(lay(lambda d: log(d, lx, ly, wood, 18)))
        hand(im, who, x, y)
    else:  # the offering: from the belt, back over the shoulder, thrown
        x, y = keys(f, [(13, 38, 30), (15, 24, 34), (17, 22, 34), (21, 4, 29), (22, 3, 28), (24, 38, 16), (25, 36, 25)])
        if 15 <= f < 24:
            g = small(gift)
            im.alpha_composite(g, (max(0, x + PX - 7), max(0, y - 13)))
        hand(im, who, x, y)
    if fly is not None and fly < .3:  # through the air
        u = fly / .3
        g = small(gift).rotate(-200 * u)
        im.alpha_composite(g, (round(lerp(46, FIRE_X - 7, u)), max(0, round(lerp(6, top - 10, u) - 7 * math.sin(math.pi * u)))))
    elif burst:
        for i in range(16):
            a, q = i * TAU / 16, 5 + (since - .25) * 26
            x, y = FIRE_X + math.cos(a) * q, top - 8 + math.sin(a) * q * .7
            d.rectangle((x, y, x + i % 2, y + i % 2), fill=mix(col, (255, 255, 240), .4))
    if n == 5 and god != "none" and since > .35:  # the god answers
        k = min(1, (since - .35) / .3) * min(1, max(0, (1.75 - since) / .35))
        for i in range(12):
            a = i * TAU / 12 + since
            d.line((FIRE_X + 13 * math.cos(a), 19 + 13 * math.sin(a), FIRE_X + 17 * math.cos(a), 19 + 17 * math.sin(a)), fill=col + (int(220 * k),))
        glow.alpha_composite(sigil(god, k, col), (FIRE_X - 12, 7))
    return im, glow, .35 + n * .13 + burst * .3, tint


def incense(kind, god, who, f, n, fly, t):
    """At a stone bench: grind the herb, roll the stick, stand it in the bowl of sand; five fill it."""
    head, band = (rgb(c) for c in INCENSE[kind])
    herb = kind[8:]
    im, glow = Image.new("RGBA", (CW, 48)), Image.new("RGBA", (CW, 48))
    shadow(im, 52, 106)
    red = shade(band, .9)
    im.alpha_composite(lay(lambda d: (d.rectangle((56, 34, 102, 46), fill=shade(STONE, .8)), d.rectangle((52, 30, 106, 34), fill=STONE), d.line((52, 30, 106, 30), fill=shade(STONE, 1.35)),
                                      d.rectangle((70, 34, 82, 42), fill=red), d.polygon([(70, 43), (82, 43), (76, 46)], fill=red), d.line((70, 41, 82, 41), fill=(238, 192, 84)),
                                      [d.line((q, 35, q, 46), fill=shade(STONE, .6)) for q in (61, 97)])))
    im.alpha_composite(small(herb, 16), (68, 15))
    im.alpha_composite(body(who, 0), (PX, 0))

    def stick(d, x, y, h=12):
        d.line((x, y - h, x, y), fill=(122, 84, 54))
        d.rectangle((x - 1, y - h, x + 1, y - 4), fill=head)
        d.line((x - 1, y - h, x - 1, y - 4), fill=shade(head, 1.25))
    held = n if f < 26 else n
    spots = [(89, 0), (99, 0), (94, -1), (91, 1), (97, 1)]
    for i in range(held):  # the sticks smoulder
        x, y = spots[i][0], 27 + spots[i][1]
        im.alpha_composite(lay(lambda d: stick(d, x, y)))
        d = ImageDraw.Draw(glow)
        d.rectangle((x - 1, y - 13, x + 1, y - 13), fill=(255, 150, 60))
        for k in range(12):
            u = (t * .5 + k / 12 + i * .13) % 1
            q = 1 + u * 1.5
            X, Y = x + 5 * u * math.sin(u * 8 + i + t), y - 15 - u * 16
            d.ellipse((X - q / 2, Y - q / 2, X + q / 2, Y + q / 2), fill=mix(head, (240, 236, 230), .45) + (int(200 * (1 - u)),))
    im.alpha_composite(lay(lambda d: (d.polygon([(85, 25), (103, 25), (100, 30), (88, 30)], fill=(168, 104, 70)), d.line((85, 25, 103, 25), fill=(232, 212, 160)), d.line((87, 28, 101, 28), fill=band))))
    mx = 56
    im.alpha_composite(lay(lambda d: (d.polygon([(mx - 4, 23), (mx + 8, 23), (mx + 6, 30), (mx - 2, 30)], fill=(116, 116, 130)), d.line((mx - 4, 23, mx + 8, 23), fill=(176, 178, 190)), d.line((mx - 2, 22, mx + 6, 22), fill=head))))
    if f < 11:  # grind
        a = f * TAU / 4
        x = round(mx + 2 + 2.4 * math.cos(a))
        im.alpha_composite(lay(lambda d: d.line((x + 1, 11 + f % 2, mx + 2, 22), fill=(206, 200, 190), width=2)))
        for i in range(4):
            ImageDraw.Draw(im).point((mx + 2 + (i * 5 + f) % 13 - 6, 20 - (i * 3 + f) % 6), fill=shade(head, 1.2))
        hand(im, who, 31, 28, True)
        hand(im, who, x - PX, 13 + f % 2)
    elif f < 20:  # roll it out on the stone, to and fro
        x = 69 + round(3 * math.sin((f - 11) * 1.6))
        im.alpha_composite(lay(lambda d: (d.line((x - 7, 28, x + 9, 28), fill=(122, 84, 54)), d.rectangle((x - 6, 27, x + 4 + (f - 11) // 3, 28), fill=head))))
        hand(im, who, x - PX - 7, 27)
        hand(im, who, x - PX + 4, 27)
    else:  # stand it in the sand
        x, y = keys(f, [(20, 58, 26), (22, 62, 14), (24, 72 + n % 5, 17), (25, 54, 24)])
        if f < 24:
            im.alpha_composite(lay(lambda d: stick(d, x + PX + 3, y + 7)))
        hand(im, who, 30, 28, True)
        hand(im, who, x, y)
    if fly is not None and fly < .8:
        d = ImageDraw.Draw(glow)
        x, y = spots[(n - 1) % 5][0], 13
        for i in range(12):
            a, q = i * TAU / 12, 2 + fly * 14
            d.point((x + math.cos(a) * q, y + math.sin(a) * q), fill=mix(head, (255, 255, 240), .5))
    return im, glow, .12 + .05 * n, 0


def lane(job, who, at):
    """A worker at time `at`: five goes finish a rite (or a bowl of incense), then a new one starts."""
    cuts, since = int(at / SECS), at % SECS
    f = 24 if cuts and since < .1 else 25 if cuts and since < .22 else min(23, int(since / SECS * 24))
    n = cuts % 5
    if cuts and n == 0 and since < 1.75:
        n = 5  # the finished one is shown a moment before the next starts
    god, kind = job
    a = (kind, god, who, f, n, since if cuts else None, at)
    return (incense(*a) if kind else pyre(*a[1:])) + (since,)


@functools.lru_cache(400)
def place(god, look, i):
    im = Image.new("RGBA", (960, 72))
    im.alpha_composite(op("FarmStrip/sky_%s.png" % look))
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0.png"))
    im.alpha_composite(m.tinted(op("FarmStrip/clouds_light.png"), look))
    im.alpha_composite(Image.fromarray(ts.frame(god, look, i / 24), "RGBA"))
    return im


DARK = {"night": 1, "dusk": .7, "dawn": .5, "day": .3}


def bar(w, job, crew, look, t, OFF=17, bt=None):
    """You at 3x, workers at 2x further back, the place at 3x: WorkScene.PlaceLanes' close-up numbers."""
    god, kind = job
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    bg = place(god, look, int((t if bt is None else bt) * 6) % 24)
    vis = w / Z
    x0 = int(480 - vis / 2)
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = 70 if portrait and crew > 1 else 92
    spare = W - sum(units * s for s in scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x, todo = gap if fits else 0, []
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        todo.append((i, sc, X, floor, lane(job, m.WHO[i], t + i * 1.63 * SECS)))
        x += units * sc + gap
    a = np.asarray(im).astype(np.float64)  # the fires light the place, in the god's colour as an offering lands
    yy, xx = np.mgrid[0:H, 0:w]
    for i, sc, X, floor, (_, _, k, tint, _) in todo:
        cx, cy = X + (FIRE_X - PX) * sc, floor - 14 * sc
        q = np.clip(1 - np.hypot((xx - cx) / 1.25, yy - cy) / (62 * sc), 0, 1) ** 2
        q = np.floor(q * 9) / 9
        a[..., :3] += (np.array(mix((255, 138, 50), GODS[god][1], tint)) * (q * k * DARK[look] * .75)[..., None]) * (.35 + a[..., :3] / 255)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for i, sc, X, floor, (lit, glow, _, _, since) in todo:
        s = m.tinted(lit, look)
        s.alpha_composite(glow)
        s = s.resize((CW * sc, 48 * sc), 0)
        l, y = X - PX * sc, floor - 48 * sc
        im.alpha_composite(s.crop((max(0, -l), max(0, -y), min(s.width, w - l), s.height)), (max(0, l), max(0, y)))
        if i:
            step = units * sc + gap - 32 * (sc - 2)
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * since / SECS), y + 18), fill=(110, 88, 45))
            ic = m.item(kind or "ash", 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
    if not portrait:
        f, tx = m.font(11), (kind[8:] + " incense" if kind else GODS[god][3].replace("normal", "kindling") + " pyre").upper()
        x1 = w - 54
        x0 = x1 - d.textlength(tx, font=f) - 34
        d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + 13
        d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
        d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


def today(w, wood, t):
    """Today's scene, laid out from the game's art: the temple wall at 3x, the censer swung at a small pyre."""
    im = Image.new("RGBA", (w, 144))
    b = op("Anim/bg_devotion.png").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(b, (x, 0))
    since = t % SECS
    k = 5 if since < .1 else 6 if since < .22 else min(4, int(since / SECS * 5))
    x = w // 2 - 105
    n = op("Anim/pyre_%s_%s.png" % (wood, "hit" if since < .3 else "idle")).crop((0, 0, 48, 48)).resize((144, 144), 0)
    im.alpha_composite(n, (x + 78, 0))
    im.alpha_composite(op("Anim/player_pray_iron.png").crop((k * 48, 0, k * 48 + 48, 48)).resize((144, 144), 0), (x, 0))
    return m.frame_card(im.convert("RGB"), 1)


ALL = [((g, None), l) for g, l in zip(GODS, ("day", "dawn", "day", "day", "dusk", "night", "day", "night"))]
INC = [(("solenne", "incense_sage"), "day"), (("morvaine", "incense_starbloom"), "dusk")]
T = SECS * 5


def name(job):
    return GODS[job[0]][0] + (", making incense" if job[1] else "")


def moving(k):
    t = T + k * .2  # work at double speed: one whole rite a loop
    rows = [bar(540, j, 1, l, t, bt=k * .1) for j, l in ALL + INC[:1]]
    w, h = rows[0].size
    rows.append(Image.new("RGB", (w, h), (18, 16, 14)))
    im = Image.new("RGB", (2 * w + 6, 5 * (h + 6)), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (i % 2 * (w + 6), i // 2 * (h + 6)))
    return im


def draw(what):
    if what == "1":
        m.sheet([("Today", today(1250, "yew", T + 1.9)), ("New: Korrath is your patron", bar(1250, ("korrath", None), 1, "day", T + SECS * 3 + 2.2)),
                 ("New: Korrath, at night", bar(1250, ("korrath", None), 1, "night", T + SECS * 5 + .7))], "1-before-after.png", 1)
    if what == "2":
        m.sheet([(name(j) + " · " + l, bar(1250, j, 1, l, T + SECS * (2 + i % 3) + (.5, 2.75, 1.0, 2.2)[i % 4])) for i, (j, l) in enumerate(ALL + INC)], "2-every-god.png", 1)
    if what == "3":
        m.sheet([(name(j) + ", crew of %d" % k, bar(1250, j, k, l, T + SECS * 2 + .7 + i)) for i, (j, k, l) in enumerate(
            ((("solenne", None), 3, "day"), (("varkhul", None), 5, "night"), (("meridane", None), 4, "dusk"), (("aurel", "incense_sage"), 5, "day")))], "3-full-crew.png", 1)
    if what == "4":
        im = Image.new("RGB", (3 * 400 + 12, 2 * 170 + 12), (18, 16, 14))
        for i, (j, k, l) in enumerate(((("solenne", None), 1, "day"), (("pellwick", None), 1, "night"), (("morvaine", None), 1, "dusk"), (("korrath", None), 3, "day"), (("meridane", None), 5, "day"), (("aurel", "incense_sage"), 3, "day"))):
            im.paste(bar(374, j, k, l, T + SECS * (i % 3 + 2) + .6 + .5 * i), (12 + i % 3 * 400, 12 + i // 3 * 170))
        im.save(OUT + "4-phone.png")
    if what == "5":
        im = Image.new("RGB", (6 * 232 + 12, 3 * 132 + 12), (62, 58, 72))
        d = ImageDraw.Draw(im)
        for j, (job, title) in enumerate(((("solenne", None), "Oak pyre for Solenne: five burns, and she answers"), (("morvaine", None), "Elderwood burns green; Morvaine's answer"), (("aurel", "incense_sage"), "Sage incense: grind, roll, stand in the sand"))):
            d.text((12, 10 + j * 132), title.upper(), font=m.font(11), fill=(250, 230, 180))
            for i, (k, s) in enumerate(((5, 2.0 if job[1] else .75), (6, 1.35), (7, 2.75), (8, .5), (9, 1.8), (10, .85))):
                if i == 0:
                    k = 0
                a, g = lane(job, "player", SECS * k + s)[:2]
                a.alpha_composite(g)
                a = a.resize((CW * 2, 96), 0)
                im.paste(a, (12 + i * 232, 32 + j * 132), a)
        im.save(OUT + "5-a-rite.png")


if __name__ == "__main__":
    m.OUT = OUT[:-1]
    what = sys.argv[1:] or list("123456")
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(draw, [w for w in what if w != "6"]))
        if "6" in what:
            fr = list(ex.map(moving, range(80), chunksize=20))
            pal = Image.new("RGB", (fr[0].width, fr[0].height * 2))
            pal.paste(fr[4], (0, 0)), pal.paste(fr[60], (0, fr[0].height))
            pal = pal.quantize(255, dither=0)
            fr = [f.quantize(palette=pal, dither=0) for f in fr]
            fr[0].save(OUT + "6-moving.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)
