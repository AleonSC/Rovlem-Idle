"""Hunter in strip mode (WorkScene.cs; mockups/hunter): the hunter kneels behind a bush with the trap's rope in hand, and the
beasts come to the bait. The places behind are hunt_strip.py, the beasts wild_beasts.py.

As Husbandry's barn chores (barn_poses.py, whose frames and counts these share), a hunt is a job of STAGES catches, a pack
filling beside the bush, then a new one:
  "player_hunt_strip"  the hunter, WPX px square, their own 48 px frame at the bottom left; the bush and the peg the rope runs
                       through (the tool's metal) are part of it. The small clips (verb "hunt", the fallback) are its key frames
  "<beast>_job"        rope, trap, pack and beast, WIDE x 48, standing AT px into the hunter's frame. The beast creeps up with
                       the wind-up; from the impact on the clock plays the rest: caught, gone in a puff, its hide in the pack,
                       the trap set again and the next one coming
  "<beast>_burst"      a puff for a click
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math

from PIL import Image, ImageDraw

from . import arms
from . import forage_strip as fos
from . import wild_beasts
from .backdrop_styles import BAYER
from .barn_poses import COLS, FRAMES, HANDS, STAGES, WPX, keys
from .beasts.clay import CX, GROUND, Clay, ramp
from .chore_poses import BURST, IMPACT, RECOVER, bits, lerp, outline, shade

AT, WIDE = 34, 106  # WorkScene.cs JobAt, JobWide
CW, FEET = AT + WIDE, 46  # all drawn on one canvas as wide as both; the row the beasts stand on
PEG, TRAP = 44, 70  # where the rope goes to the ground, and the trap's middle
PACK = 50
FAR = 13  # how far off the beast waits
REACH = 11  # how far past the trap's middle its nose gets
VERB, SMALL = "hunt_strip", "hunt"
KEYS = (0, 6, 12, 18, 22, IMPACT, RECOVER)  # the small clips' frames
ROPE = (206, 176, 118)
STAKE = (132, 92, 58)
BUSH = [(30, 58, 34), (48, 88, 44), (76, 122, 56), (120, 164, 78)]
IRON = ramp("#20222c", "#434856", "#747c8c", "#aab2bc", "#e8ecf0")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
BEASTS = {  # what lands in the pack (shape, colour), and the puff
    "beast_pigeon": ("feathers", (134, 146, 176)), "beast_hare": ("hide", (190, 148, 104)), "beast_fox": ("hide", (226, 122, 52)),
    "beast_boar": ("hide", (122, 86, 66)), "beast_ram": ("horn", (214, 182, 128)), "beast_crocodile": ("hide", (92, 146, 78)),
    "beast_beaver": ("hide", (158, 100, 58)), "beast_deer": ("horn", (214, 178, 130)), "beast_wolf": ("fang", (244, 236, 214)),
    "beast_bear": ("hide", (132, 88, 60)), "beast_leopard": ("hide", (214, 226, 240)), "beast_sabrecat": ("fang", (250, 240, 214)),
    "beast_stag": ("horn", (240, 206, 110)), "beast_badger": ("hide", (176, 122, 74)), "beast_adder": ("hide", (146, 162, 84)),
    "beast_snowfox": ("hide", (222, 234, 248)), "beast_lizard": ("hide", (138, 148, 164)), "beast_panther": ("hide", (74, 66, 126)),
    "beast_mammoth": ("hide", (164, 98, 48)), "beast_bison": ("hide", (78, 96, 200)),
}
NODES = tuple(BEASTS)
SNOWY = ("beast_leopard", "beast_sabrecat", "beast_snowfox", "beast_mammoth")


def dust(node):
    return [(190, 244, 246), (120, 110, 214)] if node == "beast_bison" else [(240, 248, 255), (190, 214, 236)] if node in SNOWY else [(232, 216, 180), (188, 158, 114)]


def blank():
    return Image.new("RGBA", (CW, 48))


def lay(*fns):
    im = blank()
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


# ---------------------------------------------------------------- the hunter

def hands(f):
    """Where the hand with the rope is, and how far the hunter ducks at frame f."""
    x, y, dy = keys(f, [(0, 36, 27, 0), (7, 37, 28, 1), (15, 37, 29, 2), (21, 38, 28, 2), (23, 38, 27, 1), (24, 29, 19, -2), (25, 31, 22, -1)])
    return x, y, dy


def bush(rustle=0.0):
    im = blank()
    d = ImageDraw.Draw(im)
    fos.shrub(d, 24, 47, 17, BUSH, [(206, 66, 72), (240, 200, 120)], 5, rustle, 5)
    return outline(im)


def worker(f, body, skin, steel, bob=0, idle=False):
    """One WPX px frame. body(dy, kneel): draws the hunter without arms, dy px lower."""
    f = 0 if idle else f
    x, y, dy = hands(f)
    im = blank()
    im.alpha_composite(body(dy + bob, True), (0, 0))
    y += bob
    im.alpha_composite(bush({IMPACT: .25, RECOVER: .75}.get(f, 0.0)))

    def peg(d):
        d.line((PEG, 38, PEG, FEET), fill=shade(STAKE, .8), width=2)  # a wooden stake in the ground, the tool's metal in its ring
        d.line((PEG, 38, PEG, FEET - 1), fill=STAKE)
        d.ellipse((PEG - 2, 34, PEG + 3, 39), outline=steel)

    def rope(d):
        if f == IMPACT:  # pulled tight
            d.line((x, y, PEG, 37), fill=ROPE)
        else:
            mx, my = (x + PEG) / 2, max(y, 37) + 1
            d.line((x, y, mx, my), fill=ROPE)
            d.line((mx, my, PEG, 37), fill=ROPE)
        d.line((x - 2, y + 3, x - 1, y + 7), fill=shade(ROPE, .8))  # the end hangs from the hand
    im.alpha_composite(lay(peg))
    im.alpha_composite(lay(rope))
    px = arms.hand_pixels(x, y, skin, way=(x - 17, y - 33 - bob))
    im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    out = Image.new("RGBA", (WPX, WPX))
    out.alpha_composite(im.crop((0, 0, WPX, 48)), (0, WPX - 48))
    return out


def clips(verb, body, skin, steel):
    pose = lambda f, bob=0, idle=False: worker(f, body, skin, steel, bob, idle)
    small = verb == SMALL
    cut = (lambda im: im.crop((0, WPX - 48, 48, WPX))) if small else (lambda im: im)
    return {verb: [cut(pose(f)) for f in (KEYS if small else range(HANDS))], verb + "_idle": [cut(pose(0, bob, True)) for bob in (0, 1)]}


# ---------------------------------------------------------------- the trap, the pack, the beast

SHEETS = {}


def once(key, make):
    if key not in SHEETS:
        SHEETS[key] = make()
    return SHEETS[key]


def _shift(clay, x):
    """A Clay picture with its (0, 0) at x on the ground."""
    return clay.crop((CX - x, GROUND - FEET, CX - x + CW, GROUND - FEET + 48))


def trap(k):
    """The jaw trap from the side: k 0 set .. 1 shut."""
    def make():
        c = Clay(seed=3, scale=.86)
        c.limb([(-13, 1.8, 1.6), (13, 1.8, 1.6)], IRON, lift=-1)
        for s in (-1, 1):
            tip = (lerp(14, 1.6, k), lerp(9, 17, k))
            knee = (lerp(9, 9.6, k), lerp(3.4, 11, k))
            c.curve([(s * lerp(2, 11, k), 2.4, 1.5), (s * knee[0], knee[1], 1.5), (s * tip[0], tip[1], 1.3)], IRON)
            for q in (.35, .62, .9):
                x, y = lerp(knee[0], tip[0], q), lerp(knee[1], tip[1], q)
                c.limb([(s * x, y - .4, .9), (s * (x - lerp(1.2, 3, k)), y + lerp(3, .4, k), .3)], IRON, lift=1, edge=0)
        if k < .5:
            c.ball(0, 3.4, 3.2, 1.2, GOLD)
        return c.finish(rim="#ffe8b0", rim_amount=.3, under=False)
    return once(("trap", k), make)


def scale(node):
    return min(1.0, wild_beasts.fit(node[len("beast_"):], 56, 42))


def beast(node, **pose):
    """The beast in one pose, and how far its nose is left of its middle."""
    def make():
        im = wild_beasts.look(node[len("beast_"):], scale(node), **pose)
        return im, CX - im.getbbox()[0]
    return once((node,) + tuple(sorted(pose.items())), make)


def fade(im, k):
    """Dithered: k of it is there."""
    out, px = im.copy(), im.load()
    q = out.load()
    for j in range(im.height):
        for i in range(im.width):
            if px[i, j][3] and BAYER[j % 4][i % 4] >= k:
                q[i, j] = (0, 0, 0, 0)
    return out


def loot(d, node, x, y):
    """One catch, 9 px wide, its foot at y."""
    kind, c = BEASTS[node]
    if kind == "hide":  # a rolled hide
        d.rectangle((x, y - 4, x + 7, y), fill=c)
        d.line((x, y - 4, x + 7, y - 4), fill=shade(c, 1.25))
        d.line((x, y, x + 7, y), fill=shade(c, .74))
        d.rectangle((x + 7, y - 4, x + 8, y), fill=shade(c, .6))
        d.line((x + 3, y - 4, x + 3, y), fill=ROPE)
    elif kind == "feathers":
        for q in range(4):
            d.line((x + q * 2 + 1, y, x + q * 2 + (q > 1), y - 5 + q % 2), fill=shade(c, (1.2, .9, 1.05, .8)[q]), width=2)
        d.line((x, y - 1, x + 8, y - 1), fill=ROPE)
    elif kind == "horn":
        d.line((x, y - 1, x + 4, y - 1), fill=c, width=3)
        d.line((x + 4, y - 2, x + 7, y - 5), fill=c, width=2)
        d.point((x + 8, y - 6), fill=shade(c, 1.2))
        d.line((x + 1, y, x + 4, y), fill=shade(c, .7))
        d.point((x + 2, y - 2), fill=shade(c, .7))
    else:
        d.polygon([(x + 1, y - 5), (x + 4, y - 5), (x + 2, y)], fill=c)
        d.polygon([(x + 5, y - 5), (x + 8, y - 5), (x + 6, y)], fill=c)
        d.line((x + 1, y - 5, x + 8, y - 5), fill=(190, 88, 78))


def pack(im, node, n):
    """An open sack by the bush, n catches in and on it."""
    spots = [(PACK - 4, FEET - 9), (PACK + 1, FEET - 10), (PACK - 4, FEET - 13), (PACK + 1, FEET - 14), (PACK - 2, FEET - 18)]
    for x, y in spots[:n]:
        im.alpha_composite(lay(lambda d: loot(d, node, x, y)))

    def sack(d):
        c = (150, 108, 66)
        d.polygon([(PACK - 6, FEET - 9), (PACK + 11, FEET - 9), (PACK + 12, FEET - 2), (PACK + 9, FEET), (PACK - 4, FEET), (PACK - 7, FEET - 2)], fill=c)
        d.line((PACK - 6, FEET - 9, PACK + 11, FEET - 9), fill=shade(c, 1.35))
        d.line((PACK - 6, FEET - 6, PACK + 11, FEET - 6), fill=shade(c, .7))
        d.line((PACK - 4, FEET, PACK + 9, FEET), fill=shade(c, .66))
        d.rectangle((PACK + 1, FEET - 7, PACK + 3, FEET - 5), fill=(236, 194, 86))
    im.alpha_composite(lay(sack))


def puff(im, cols, k):
    """A cloud of dust where the beast stood, step k (0-6)."""
    d, out = ImageDraw.Draw(im), []
    for x, y, r in ((6, 0, 4), (16, -3, 6), (28, -2, 7), (40, 0, 5), (12, -11, 4), (23, -13, 6), (35, -10, 5)):
        q = r * min(1.0, (k + 1.5) / 3) * min(1.0, (7 - k) / 4)
        if q >= 1:
            out.append((TRAP + x + (x - 23) * k * .05, FEET - 4 + y - k * 1.2, q))
    for x, y, q in out:
        d.ellipse((x - q, y - q, x + q, y + q), fill=cols[1])
    for x, y, q in out:  # lit from the upper left, as one cloud
        d.ellipse((x - q, y - q, x + q - 2, y + q - 2), fill=cols[0])


def scene(node, k, stage):
    """Frame k (0-39) of the job's stage."""
    im = blank()
    done, u = stage + (k >= IMPACT), k - IMPACT
    flying = 5 <= u < 10
    d = ImageDraw.Draw(im)
    d.line((PEG, 38, PEG + 5, FEET), fill=ROPE)  # the rope, on through the grass to the trap
    d.line((PEG + 5, FEET, TRAP - 10, FEET), fill=ROPE)
    pose, x, there = {}, 0.0, 1.0
    if k < IMPACT:  # it waits, comes up, and puts its nose in
        if k < 7:
            x, pose = FAR, dict(bow=(0, 0, -7, -7, -7, 0, 0)[k], breath=(0, 0, 1, 1, 1, 0, 0)[k])
        elif k < 17:
            x, pose = lerp(FAR, 0, (k - 6) / 10), dict(step=(k - 7) % 6 / 6)
        else:
            pose = dict(bow=min(16, (k - 16) * 5), breath=0)
    elif u < 6:  # caught, and gone
        pose = dict(lean=(-10, -5, 4, 0, 0, 0)[u], hop=(4, 3, 0, 0, 0, 0)[u])
        x, there = (2, 1, 0, 0, 0, 0)[u], (1, 1, 1, .8, .4, 0)[u]
    elif u >= 9:  # the next one comes
        x, there, pose = lerp(FAR + 20, FAR, (u - 9) / 6), min(1.0, (u - 8) / 5), dict(step=(u - 9) % 6 / 6)
    else:
        there = 0
    shut = 0 if k < IMPACT else 1 if u < 8 else .5 if u < 9 else 0
    pack(im, node, done - (1 if 0 <= u < 10 else 0))
    if shut < 1:
        im.alpha_composite(_shift(trap(shut), TRAP))
    if there:
        pic, nose = beast(node, **pose)
        if there < 1:
            pic = fade(pic, there)
        im.alpha_composite(_shift(pic, int(TRAP - REACH + nose_of(node) + x + .5)))
    if shut == 1:
        im.alpha_composite(_shift(trap(1), TRAP))
    if u == 0:  # the snap
        d = ImageDraw.Draw(im)
        for a in range(0, 360, 45):
            c, s = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
            d.line((TRAP + c * 9, 34 + s * 7, TRAP + c * 14, 34 + s * 11), fill=(255, 246, 206))
    if 2 <= u < 9:
        puff(im, dust(node), u - 2)
    if flying:
        q = (u - 5) / 5
        X, Y = int(lerp(TRAP - 2, PACK - 2, q)), int(lerp(FEET - 6, FEET - 12, q) - 20 * math.sin(math.pi * q))
        im.alpha_composite(lay(lambda d: loot(d, node, X, Y)))
    return im.crop((AT, 0, AT + WIDE, 48))


def nose_of(node):
    return beast(node, bow=0, breath=0)[1]


def job(node):
    """The whole job as one sheet, COLS to a row (barn_poses.job)."""
    n = STAGES * FRAMES
    im = Image.new("RGBA", (COLS * WIDE, n // COLS * 48))
    for i in range(n):
        im.paste(scene(node, i % FRAMES, i // FRAMES), (i % COLS * WIDE, i // COLS * 48))
    SHEETS.clear()
    return im


def small_clips(node, at):
    """The fallback's beast in its 48 px frame, which starts `at` px into the hunter's: at the trap, then caught."""
    s = min(scale(node), wild_beasts.fit(node[len("beast_"):], 44, 40))

    def one(shut, **pose):
        im = Image.new("RGBA", (48, 48))
        pic = wild_beasts.look(node[len("beast_"):], s, **pose)
        mid = (pic.getbbox()[0] + pic.getbbox()[2]) // 2
        pic = pic.crop((mid - 24, GROUND - 47, mid + 24, GROUND + 1))
        t = trap(shut).crop((CX - 15, GROUND - 47, CX + 33, GROUND + 1))
        for p in ((pic, t) if shut else (t, pic)):
            im.alpha_composite(p)
        return im
    return {"idle": [one(0, breath=b) for b in (0, 1)], "hit": [one(1, lean=a, hop=h) for a, h in ((-10, 5), (-6, 4), (5, 1), (0, 0))]}


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the hunter's."""
    out = []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, dust(node), TRAP - at, 38, k + 1, 9, 4)
        out.append(im)
    return out
