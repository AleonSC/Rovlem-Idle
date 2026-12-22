"""Devotion in strip mode (WorkScene.cs, RiteFx.cs; mockups/devotion-strip): the worshipper, the pyre or the incense bench, the fire,
the offering and the god's answer. The shrines behind are shrine_strip.py; the small clips (anim.py pyre_clips, incense_clips,
verb "pray") stay as a fallback.

Five goes finish a rite (or a bowl of incense); the finished one is shown for a moment, then a new one starts.
  "player_pyre", "player_incense"  the worker: 26 frames (chore_poses.py: 24 of wind-up, the impact, the recovery), WPX px square,
                       their own 48 px frame at the bottom left. The censer they swing takes the tool's metal
  "<node>_job"         the pyre or bench, frame for frame with the hands, a row of HANDS per go done (0-5); WIDE x 48, AT px into
                       the worker's frame
  "<node>_fire"        what burns or smokes there, by the clock and never tinted by the hour: a row of LOOP frames per go done, then
                       the finished rite's LAST frames from the moment it lands. FW x 48, FIRE_AT px into the worker's frame
  "answer_<god>"       over the fire as an offering lands, in the god's colours: a row of LOOP per go (1-4), then the fifth's LAST
                       frames, where their sign rises
  "offer_<item>"       an offering from the belt to the pyre: frames HELD.. of the hands, then FLY frames by the clock; CW x 48, from
                       PX left of the worker's frame
  "rite_light"         the fire's light on the place, white: RiteFx tints it
All are drawn on one canvas CW wide, the worker's frame starting PX in. You are seen at 3x, where only the lowest 42 px show."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .barn_poses import blank, keys, lay
from .chore_poses import BURST, IMPACT, RECOVER, bits, lerp, shade
from .core import hexc
from .devotion import FLAME, GODS, GREEN_FLAME, INCENSE, PYRE_WOODS

VERBS = ("pyre", "incense")
STAGES, HANDS = 5, RECOVER + 1
CW, PX, WPX, FIRE_X, TAU = 112, 12, 64, 82, math.tau  # FIRE_X: the pyre's middle on the canvas
AT, WIDE = 8, 90  # WorkScene.cs JobAt, JobWide
LOOP, LAST, FPS = 12, 24, 12  # RiteFx.cs
FIRE_AT, FW = 44, 56
HELD, FLY = 15, 4
STEEL, STONE = (176, 184, 198), (142, 136, 134)
FLASH = {"solenne": (255, 214, 96), "aurel": (255, 236, 150), "meridane": (84, 214, 226), "varkhul": (255, 92, 40),
         "pellwick": (150, 240, 110), "korrath": (255, 70, 58), "morvaine": (186, 150, 255)}
# What the gods' pyres burn (ContentDb.DevotionSkill God(...) offerings; a core test checks each has its clip).
OFFERINGS = ("wheat potato cabbage wild_berries apple sunfruit ore_copper ore_tin bar_bronze ore_silver bar_silver ore_gold bar_gold "
             "raw_shrimp raw_trout raw_salmon raw_sea_bass raw_sturgeon raw_moonray ore_iron bar_iron bar_steel bar_starsteel gold_ring "
             "sapphire emerald ruby diamond bronze_sword iron_sword steel_sword duskite_sword starsteel_sword aurorite_sword ash burnt_food "
             "bones hide_troll hide_wyvern hide_drake").split()


def rgb(h):
    return tuple(hexc(h)[:3])


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(20, 24, 14, 255))


# ---------------------------------------------------------------- the workers

def censer(im, f, dy, steel, idle):
    """Swung twice round an action, widest over the pyre, its smoke left along the swing."""
    wide = .3 if idle else keys(f, [(0, 35), (10, 40), (14, 95), (20, 95), (23, 45), (25, 35)])[0] / 100
    sw = math.sin(f / 24 * 2 * TAU) * wide
    sx, sy = 28 + PX + 5, 20 + dy
    cx, cy = sx + math.sin(sw) * 11, sy + math.cos(sw) * 11
    smoke = blank()
    d = ImageDraw.Draw(smoke)
    for i in range(7):
        u = (f / 24 * 2 + i / 7) % 1
        x, y, r = cx + 4 * math.sin(u * 5 + i) + u * 5, cy - 4 - u * 22, 1 + u * 1.6
        d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 220, 212, int(170 * (1 - u))))
    im.alpha_composite(smoke)
    im.alpha_composite(lay(lambda d: d.line((sx, sy, cx, cy - 3), fill=STEEL),
                           lambda d: (d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=steel), d.line((cx - 3, cy, cx + 3, cy), fill=shade(steel, .55)), d.line((cx - 1, cy - 4, cx + 1, cy - 4), fill=shade(steel, 1.3)))))
    ImageDraw.Draw(im).point([(cx - 1, cy), (cx + 1, cy)], fill=(255, 150, 60))


# The near hand: a log from the pile by the feet onto the pyre, the offering from the belt, back over the shoulder, thrown.
REACH = [(0, 28, 32), (4, 32, 40), (6, 32, 40), (9, 34, 28), (11, 43, 22), (13, 38, 30), (15, 24, 34), (17, 22, 34), (21, 4, 29), (22, 3, 28), (24, 38, 16), (25, 36, 25)]
# Standing a stick in the sand.
SET = [(20, 58, 26), (22, 62, 14), (24, 74, 17), (25, 54, 24)]


def sink(f):
    return keys(f, [(0, 0), (4, 3), (6, 3), (9, 0), (24, 0), (25, 1)])[0]


def worker(verb, f, body, skin, steel, bob=0, idle=False):
    """One WPX px frame. body(dy, kneel): draws the worker without arms, dy px lower."""
    im = blank()

    def hand(x, y, far=False):
        px = arms.hand_pixels(x + PX, y, skin, way=(1, 0), far=far)
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    if verb == "pyre":
        dy = bob if idle else sink(f)
        im.alpha_composite(body(dy, False), (PX, 0))
        censer(im, f, dy, steel, idle)
        hand(32, 19 + dy, True)
        hand(*keys(f, REACH))
    else:
        im.alpha_composite(body(bob, False), (PX, 0))
        if f < 11:  # grind
            hand(31, 28, True)
            hand(pestle(f) - PX, 13 + f % 2)
        elif f < 20:  # roll
            hand(roll(f) - PX - 7, 27)
            hand(roll(f) - PX + 4, 27)
        else:
            hand(30, 28, True)
            hand(*keys(f, SET))
    out = Image.new("RGBA", (WPX, WPX))
    out.alpha_composite(im.crop((PX, 0, PX + WPX, 48)), (0, WPX - 48))
    return out


# ---------------------------------------------------------------- the pyre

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


def courses(n):
    """Layers of wood after n goes: two to start with, four in the end."""
    return 2 + n * 2 // 5


def pyre(wood, f, n):
    im = blank()
    shadow(im, 60, 104)
    im.alpha_composite(lay(lambda d: (d.rectangle((62, 42, 102, 46), fill=STONE), d.line((62, 42, 102, 42), fill=shade(STONE, 1.3)), [d.line((q, 43, q, 46), fill=shade(STONE, .7)) for q in (71, 82, 93)])))
    top = 42
    for i in range(courses(min(STAGES, n + (11 <= f < IMPACT)))):
        top -= 4
        im.alpha_composite(lay(lambda d: log(d, 67, top, wood) if i % 2 == 0 else cross(d, 69, top, wood)))
    if f <= 11:  # the next log, waiting by the feet and carried over
        x, y = keys(f, REACH)
        lx, ly = (30 + PX, 42) if f < 5 else (x + PX - 6, y - 1)
        im.alpha_composite(lay(lambda d: log(d, lx, ly, wood, 18)))
    return im


def flames(im, base, h, w, cols, t):
    """Tongues of fire, column by column: tall in the middle, licking at the edges. t: 0-1 round the loop."""
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        s = 1 - i * .24
        for x in range(-int(w * s), int(w * s) + 1):
            u = x / (w * s + .5)
            lick = .72 + .2 * math.sin(x * 1.1 + t * 2 * TAU) + .14 * math.sin(x * .63 - t * 3 * TAU)
            y = h * s * math.sqrt(math.sqrt(s)) * (1 - abs(u) * math.sqrt(abs(u))) * lick
            if y >= 1:
                d.line((FIRE_X + x, base - y, FIRE_X + x, base), fill=c)


HEIGHT = (8, 14, 19, 23, 27, 31)


def blaze(n, since=None):
    """(the fire's foot, height and half width) with n goes done; since: seconds after a landing (it flares; the fifth burns away)."""
    base, h = 42 - courses(n) * 4 + 5, HEIGHT[n]
    if since is not None:
        h += flare(since) * 6
        if n == STAGES and since > .55:
            h = max(9, 31 - (since - .55) * 50)
    return base, h, 13 if n else 10


def flare(since):
    return max(0, 1 - abs(since - .5) / .5) if since > .25 else 0


def pyre_fire(wood, n, k):
    """n goes done, frame k of the loop (or, all five done, since the last landed)."""
    im, t = blank(), k / LOOP % 1
    cols = [rgb(c) for c in (GREEN_FLAME if wood == "elderwood" else FLAME)]
    base, h, w = blaze(n, k / FPS if n == STAGES else None)
    flames(im, base, h, w, cols, t)
    d = ImageDraw.Draw(im)
    for i in range(4 + n * 2):  # sparks
        u = (t + i * .37) % 1
        x, y = FIRE_X + (i * 7 % 21 - 10) + 3 * math.sin(u * 7 + i), base - 3 - u * (18 + h)
        if y > 0:
            d.point((x, y), fill=cols[2] if i % 2 else cols[1])
    return im


# ---------------------------------------------------------------- the god's answer

def sigil(portrait, k, c):
    """The god's sign, in light."""
    a = np.asarray(portrait.resize((24, 24), Image.BOX)).astype(np.float64)
    on = a[..., 3] > 120
    lum = (a[..., 0] + a[..., 1] + a[..., 2]) / 3
    lo, hi = lum[on].min(), lum[on].max()
    lum = np.clip((lum - lo) / max(1, hi - lo), 0, 1)[..., None]
    a[..., :3] = np.where(lum < .5, np.array(c) * (.35 + 1.1 * lum), np.array(c) * (1.8 - 1.8 * lum) + 255 * (1.8 * lum - .8).clip(0))
    p = np.pad(on, 1)
    rim = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~on
    a[rim, :3] = (255, 252, 232)
    a[..., :3] = a[..., :3].clip(0, 255)
    a[..., 3] = (on | rim) * 255 * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def answer(god, portrait, n, k):
    """Frame k since the nth offering landed."""
    im, col, since = blank(), FLASH[god], k / FPS
    q = flare(since)
    if q > 0:
        base, h, w = blaze(n, since)
        top, a = base - 5, int(255 * min(1, q * 1.4))
        flames(im, base, h, w, [shade(col, .72) + (int(a * .85),), col + (int(a * .85),), mix(col, (255, 255, 240), .45) + (int(a * .6),), (255, 255, 236, int(a * .5))], k / LOOP % 1)
        d = ImageDraw.Draw(im)
        for i in range(16):
            v, r = i * TAU / 16, 5 + (since - .25) * 26
            x, y = FIRE_X + math.cos(v) * r, top - 8 + math.sin(v) * r * .7
            d.rectangle((x, y, x + i % 2, y + i % 2), fill=mix(col, (255, 255, 240), .4))
    if n == STAGES and since > .35:
        g = min(1, (since - .35) / .3) * min(1, max(0, (1.75 - since) / .35))
        if g > 0:
            d = ImageDraw.Draw(im)
            for i in range(12):
                v = i * TAU / 12 + since
                d.line((FIRE_X + 13 * math.cos(v), 19 + 13 * math.sin(v), FIRE_X + 17 * math.cos(v), 19 + 17 * math.sin(v)), fill=col + (int(220 * g),))
            im.alpha_composite(sigil(portrait, g, col), (FIRE_X - 12, 7))
    return im


def offering(icon):
    """An offering's strip: held as the hands wind up, then through the air. icon: its picture, 14 px."""
    out = []
    for f in range(HELD, IMPACT):
        im = blank()
        x, y = keys(f, REACH)
        im.alpha_composite(icon, (max(0, x + PX - 7), max(0, y - 13)))
        out.append(im)
    for k in range(FLY):
        im, u = blank(), (k + .5) / (FLY - .4)
        im.alpha_composite(icon.rotate(-200 * u), (round(lerp(46, FIRE_X - 7, u)), max(0, round(lerp(6, 20, u) - 7 * math.sin(math.pi * u)))))
        out.append(im)
    return sheet(out, len(out))


# ---------------------------------------------------------------- incense: grind the herb, roll the stick, stand it in a bowl of sand

SPOTS = [(89, 27), (99, 27), (94, 26), (91, 28), (97, 28)]
MORTAR = 56


def pestle(f):
    return math.floor(MORTAR + 2 + 2.4 * math.cos(f * TAU / 4) + .5)


def roll(f):
    return 69 + math.floor(3 * math.sin((f - 11) * 1.6) + .5)


def stick(d, x, y, head):
    d.line((x, y - 12, x, y), fill=(122, 84, 54))
    d.rectangle((x - 1, y - 12, x + 1, y - 4), fill=head)
    d.line((x - 1, y - 12, x - 1, y - 4), fill=shade(head, 1.25))


def bench(kind, herb, f, n):
    """herb: its picture, 16 px (Ash Cones: the ash's)."""
    head, band = (rgb(c) for c in INCENSE[kind])
    im = blank()
    shadow(im, 52, 106)
    red = shade(band, .9)
    im.alpha_composite(lay(lambda d: (d.rectangle((56, 34, 102, 46), fill=shade(STONE, .8)), d.rectangle((52, 30, 106, 34), fill=STONE), d.line((52, 30, 106, 30), fill=shade(STONE, 1.35)),
                                      d.rectangle((70, 34, 82, 42), fill=red), d.polygon([(70, 43), (82, 43), (76, 46)], fill=red), d.line((70, 41, 82, 41), fill=(238, 192, 84)),
                                      [d.line((q, 35, q, 46), fill=shade(STONE, .6)) for q in (61, 97)])))
    im.alpha_composite(herb, (68, 15))
    for x, y in SPOTS[:n]:
        im.alpha_composite(lay(lambda d: stick(d, x, y, head)))
    im.alpha_composite(lay(lambda d: (d.polygon([(85, 25), (103, 25), (100, 30), (88, 30)], fill=(168, 104, 70)), d.line((85, 25, 103, 25), fill=(232, 212, 160)), d.line((87, 28, 101, 28), fill=band))))
    m = MORTAR
    im.alpha_composite(lay(lambda d: (d.polygon([(m - 4, 23), (m + 8, 23), (m + 6, 30), (m - 2, 30)], fill=(116, 116, 130)), d.line((m - 4, 23, m + 8, 23), fill=(176, 178, 190)), d.line((m - 2, 22, m + 6, 22), fill=head))))
    if f < 11:
        x = pestle(f)
        im.alpha_composite(lay(lambda d: d.line((x + 1, 11 + f % 2, m + 2, 22), fill=(206, 200, 190), width=2)))
        for i in range(4):
            ImageDraw.Draw(im).point((m + 2 + (i * 5 + f) % 13 - 6, 20 - (i * 3 + f) % 6), fill=shade(head, 1.2))
    elif f < 20:
        x = roll(f)
        im.alpha_composite(lay(lambda d: (d.line((x - 7, 28, x + 9, 28), fill=(122, 84, 54)), d.rectangle((x - 6, 27, x + 4 + (f - 11) // 3, 28), fill=head))))
    elif f < IMPACT:
        x, y = keys(f, SET)
        im.alpha_composite(lay(lambda d: stick(d, x + PX + 3, y + 7, head)))
    return im


def incense_smoke(kind, n, k):
    """The sticks smoulder, their smoke in the herb's colour; the bowl filled, it glitters as the last goes in."""
    head = rgb(INCENSE[kind][0])
    im, t = blank(), k / LOOP % 1
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(SPOTS[:n]):
        d.rectangle((x - 1, y - 13, x + 1, y - 13), fill=(255, 150, 60))
        puffs = blank()
        for j in range(12):
            u = (t + j / 12 + i * .13) % 1
            q = 1 + u * 1.5
            X, Y = x + 5 * u * math.sin(u * 8 + i), y - 15 - u * 16
            ImageDraw.Draw(puffs).ellipse((X - q / 2, Y - q / 2, X + q / 2, Y + q / 2), fill=mix(head, (240, 236, 230), .45) + (int(200 * (1 - u)),))
        im.alpha_composite(puffs)
    if n == STAGES and k / FPS < .8:
        for i in range(12):
            a, q = i * TAU / 12, 2 + k / FPS * 14
            d.point((94 + math.cos(a) * q, 13 + math.sin(a) * q), fill=mix(head, (255, 255, 240), .5))
    return im


# ---------------------------------------------------------------- the sheets

def sheet(frames, cols):
    w, h = frames[0].size
    im = Image.new("RGBA", (cols * w, (len(frames) + cols - 1) // cols * h))
    for i, f in enumerate(frames):
        im.paste(f, (i % cols * w, i // cols * h))
    return im


def _cut(im, at, wide):
    return im.crop((PX + at, 0, PX + at + wide, 48))


def _rows(draw, first):
    """LOOP frames for each go before the last, then the last's LAST."""
    return sheet([_cut(draw(n, k), FIRE_AT, FW) for n in range(first, STAGES) for k in range(LOOP)] + [_cut(draw(STAGES, k), FIRE_AT, FW) for k in range(LAST)], LOOP)


def node_sheets(node, icon):
    """"job" and "fire" for a pyre or an incense. icon(item, px): an item's picture."""
    if node.startswith("pyre_"):
        wood = node[len("pyre_"):]
        job, fire = (lambda f, n: pyre(wood, f, n)), (lambda n, k: pyre_fire(wood, n, k))
    else:
        kind = node[len("make_"):]
        herb = icon(kind[len("incense_"):], 16)
        job, fire = (lambda f, n: bench(kind, herb, f, n)), (lambda n, k: incense_smoke(kind, n, k))
    return {"job": sheet([_cut(job(f, n), AT, WIDE) for n in range(STAGES + 1) for f in range(HANDS)], HANDS), "fire": _rows(fire, 0)}


def shared_sheets(icon, portrait):
    """What isn't a node's: each god's answer, each offering, the light. portrait(god): their picture."""
    out = {"offer_" + item: offering(icon(item, 14)) for item in OFFERINGS}
    for god in GODS:
        sign = portrait(god)
        out["answer_" + god] = _rows(lambda n, k: answer(god, sign, n, k), 1)
    return dict(out, rite_light=light())


def light():
    """155 x 124: nine rings, fading out."""
    y, x = np.mgrid[0:124, 0:155].astype(np.float64)
    q = np.clip(1 - np.sqrt(((x - 77) / 1.25) ** 2 + (y - 61.5) ** 2) / 62, 0, 1)
    q = np.floor(q * q * 9) / 9
    a = np.full((124, 155, 4), 255.0)
    a[..., 3] = q * 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the worker's: sparks, or crumbs of the herb."""
    fire = node.startswith("pyre_")
    cols = [rgb(c) for c in (GREEN_FLAME if node == "pyre_elderwood" else FLAME)[1:]] if fire else [rgb(c) for c in INCENSE[node[len("make_"):]]]
    x, y = (FIRE_X, 30) if fire else (MORTAR + 2, 20)
    out = []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, cols, x - PX - at, y, k + 1, 9, 4)
        out.append(im)
    return out
