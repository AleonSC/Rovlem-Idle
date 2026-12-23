"""Divination in strip mode (WorkScene.cs; mockups/divination): the diviner, and what they draw from or read. The places behind
are divine_strip.py, the wisps, jars, signs and bowls divining.py.

As Husbandry's barn chores (barn_poses.py, whose frames and counts these share), a wisp or an omen is a job of STAGES goes:
  "player_draw_strip"  the diviner, 26 frames of 48 px: the wand draws the light in, then flicks it down into the jar
  "player_read_strip"  the same with the wand up, tracing the sign, then pointed at it; an omen's own verb ("read", NodeDef.SceneVerb)
                       The small clips ("draw", "read", the fallback) are their key frames; the wand's tip is the tool's metal
  "<wisp>_job"         jar, wisp and the light between, WIDE x 48, standing AT px into the diviner's frame: the jar a fifth
                       fuller with each go, then corked, and an empty one comes
  "<omen>_job"         the scrying bowl, and the omen's sign rising from it a fifth at a time like a constellation, then all of it
                       alight, and gone in sparks
  "<either>_burst"     a puff of sparks for a click
The first 24 frames of a go follow the hands; from the impact on they are played by the clock (WorkScene.JobFrame).
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math

from PIL import Image, ImageDraw

from . import arms
from . import divining as dv
from .backdrop_styles import BAYER
from .barn_poses import COLS, FRAMES, HANDS, STAGES, keys
from .chore_poses import BURST, IMPACT, RECOVER, bits, lerp, outline
from .core import ground

AT, WIDE = 34, 92  # WorkScene.cs JobAt, JobWide
CW, TAU = AT + WIDE, math.tau
FLOOR = 47  # the row the jar and the bowl stand on
JAR, NECK = 53, 62  # the jar's left edge, its neck's middle
WISP = (102, 23)  # the wisp's middle
BOWL, SIGN, REACH = 58, (75.5, 15.5), 10  # the bowl's left edge, the sign's middle, how far it goes
DRAW, READ = "draw", "read"
VERBS = {DRAW + "_strip": DRAW, READ + "_strip": READ}
KEYS = (0, 6, 12, 18, 22, IMPACT, RECOVER)  # the small clips' frames
WOOD, WHITE, TIP = (142, 94, 60), (255, 255, 255), (226, 255, 246, 255)
#          frame, wand hand x y, other hand x y, body lower by, the wand's tip from its hand x y
HANDS_AT = {
    DRAW: [(0, 35, 27, 5, 32, 0, 9, -3), (5, 37, 26, 4, 31, 0, 9, -3), (10, 35, 25, 5, 31, 0, 9, -4), (14, 37, 24, 4, 30, 0, 9, -4),
           (19, 33, 21, 5, 29, 0, 7, -7), (23, 30, 18, 6, 28, -1, 5, -9), (24, 37, 25, 5, 31, 1, 9, 3), (25, 37, 26, 5, 32, 1, 9, 1)],
    READ: [(0, 34, 23, 5, 31, 0, 3, -10), (4, 36, 21, 4, 30, 0, 5, -9), (8, 38, 19, 4, 29, 0, 6, -8), (12, 36, 16, 5, 28, -1, 4, -9),
           (16, 33, 16, 5, 28, -1, 1, -10), (20, 34, 19, 4, 29, 0, 3, -10), (23, 32, 16, 5, 28, -1, 0, -10), (24, 38, 21, 6, 30, 1, 9, -5),
           (25, 37, 22, 5, 31, 1, 8, -6)],
}
NODES = tuple(dv.WISPS) + tuple(dv.SIGNS)


def colours(node):
    return dv.WISPS[node][2] if node in dv.WISPS else dv.ember(node)


def canvas():
    im = Image.new("RGBA", (CW, 48))
    return im, ImageDraw.Draw(im)


def lay(*fns):
    im, d = canvas()
    for f in fns:
        f(d)
    return outline(im)


# ---------------------------------------------------------------- the diviner

def worker(verb, f, body, skin, metal, bob=0, idle=False):
    """One 48 px frame. body(dy): draws the worker without arms, dy px lower."""
    wx, wy, ox, oy, dy, tx, ty = keys(0 if idle else f, HANDS_AT[verb])
    im, _ = canvas()

    def hand(x, y, spread=False):
        px = arms.hand_pixels(x, y + bob, skin, way=(x - 17, y - 29), spread=spread)
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    hand(ox, oy, True)
    im.alpha_composite(body(dy + bob), (0, 0))
    y = wy + bob
    im.alpha_composite(lay(lambda d: d.line((wx - tx * .35, y - ty * .35, wx + tx, y + ty), fill=WOOD, width=2),
                           lambda d: d.line((wx + tx * .74, y + ty * .74, wx + tx, y + ty), fill=metal, width=2)))
    im.putpixel((int(wx + tx), int(y + ty)), TIP)
    hand(wx, wy)
    return im.crop((0, 0, 48, 48))


def clips(verb, body, skin, metal):
    v = VERBS.get(verb, verb)
    frames = range(HANDS) if verb in VERBS else KEYS
    return {verb: [worker(v, f, body, skin, metal) for f in frames], verb + "_idle": [worker(v, 0, body, skin, metal, bob, True) for bob in (0, 1)]}


def tip(verb, f):
    wx, wy, _, _, _, tx, ty = keys(f, HANDS_AT[verb])
    return wx + tx, wy + ty


# ---------------------------------------------------------------- the job

def fade(im, k):
    """Dithered: k of it is there."""
    out, px = im.copy(), im.load()
    q = out.load()
    for j in range(im.height):
        for i in range(im.width):
            if px[i, j][3] and BAYER[j % 4][i % 4] >= k:
                q[i, j] = (0, 0, 0, 0)
    return out


def dot(d, x, y, c, big=False):
    x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
    d.rectangle((x, y, x + big, y + big), fill=tuple(c))


def pool(im, x, half, c, k):
    """Light on the ground, dithered."""
    px = im.load()
    for j in range(43, 48):
        for i in range(int(x - half), int(x + half) + 1):
            q = 1 - math.sqrt(((i - x) / half) ** 2 + ((j - 45.5) / 3) ** 2)
            if 0 <= i < CW and q * k > BAYER[j % 4][i % 4] * .9:
                px[i, j] = tuple(c) + (110,)


def pull(node, stage, k):
    """Frame k (0-39) of a wisp's go: its light drawn out, then into the jar."""
    cols, (im, d) = colours(node), canvas()
    u, since, done = min(1.0, k / 23), k - IMPACT, stage + (k >= IMPACT)
    t = ((stage * FRAMES + k) % 24) / 24
    if since < 0:  # it's drawn thinner, and leans to the wand
        swell, dx, dy = 1 - .16 * u, -3 * u, 1.6 * math.sin(TAU * t)
    else:
        swell, dx, dy = lerp(.8, 1.0, min(1, since / 9)), 4 * max(0, 1 - since / 5), 1.6 * math.sin(TAU * t) - 2 * max(0, 1 - since / 4)
    wx, wy = WISP[0] + dx, WISP[1] + dy
    ground(im, WISP[0], 11)
    pool(im, WISP[0], 19, cols[2], .55 + .25 * swell)

    level, slosh, glow = stage, 0, 0.0  # the jar
    if since >= 3:
        level = stage + min(1.0, (since - 2) / 4)
        slosh, glow = (2, -2, 1, -1, 1, 0)[min(5, since - 3)], 1.0 if since < 6 else 0.0
    corked = done == STAGES and since >= 8
    jar = dv.jar(cols, level / STAGES, corked, slosh, 1.0 if corked and since < 11 else glow)
    up = 0
    if done == STAGES and since >= 13:  # taken away full; the next is empty
        jar, up = fade(jar, max(0, 1 - (since - 12) / 4)), since - 12
    ground(im, JAR + 9, 9)
    im.alpha_composite(jar, (JAR, FLOOR - 21 - up))
    d = ImageDraw.Draw(im)
    if done == STAGES and 6 <= since < 8:
        d.rectangle((JAR + 4, FLOOR - 24 + (since - 6), JAR + 13, FLOOR - 21 + (since - 6)), fill=dv.GOLD[2], outline=dv.INK)
    if corked and since < 13:
        for a in range(6):
            q = a * TAU / 6 + .5
            r = 11 + (since - 8) * 1.6
            dv.spark(d, NECK + r * math.cos(q), FLOOR - 11 + r * .9 * math.sin(q), cols[3 + a % 2], since < 11)

    wisp = dv.wisp(node, t, 44, round(swell * 25) / 25, k in (9, 34))
    im.alpha_composite(wisp, (int(math.floor(wx - 21.5)), max(0, int(math.floor(wy - 21.5)))))
    d = ImageDraw.Draw(im)

    x1, y1 = tip(DRAW, k if k < HANDS else 0)
    if since < 0:  # the stream from the wisp to the wand
        x0, y0 = wx - 8, wy + 1
        n = int(8 + 26 * u)
        for i in range(n):
            p = (i / n + t * 4) % 1
            if p > (k + 2) / 7:  # it sets out with the go
                continue
            x, y = lerp(x0, x1, p), lerp(y0, y1, p) - 5 * math.sin(p * math.pi) + 2.2 * math.sin(p * 9 - TAU * t * 4 + (i % 2) * math.pi) * (1 - p * .7)
            dot(d, x, y, WHITE if i % 5 == 0 else cols[4 if i % 5 == 2 else 3 if i % 2 else 2], i % 3 == 0)
        r = 1 + u * 2.6  # gathered at the tip
        d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=cols[2])
        d.ellipse((x1 - r * .6, y1 - r * .6, x1 + r * .6, y1 + r * .6), fill=cols[4])
        if k % 4 < 2:
            dv.spark(d, x1, y1 - r - 1, cols[4])
    elif since < 4:  # flicked into the jar's neck
        nx, ny = NECK, FLOOR - 17
        for i in range(12):
            p = min(1.0, (since + 1.4) / 4 - i * .045)
            if p > 0:
                x, y = lerp(x1, nx, p), lerp(y1, ny, p) - 7 * math.sin(p * math.pi)
                dot(d, x - (i < 3), y - (i < 3), WHITE if i < 2 else cols[4 if i < 5 else 3 if i % 2 else 2], i < 7)
    if 3 <= since < 9:  # it splashes
        for i in range(8):
            q = (since - 2) / 7
            a = math.pi * (1.15 + .7 * i / 7)
            r = 4 + 12 * q
            dot(d, NECK + r * math.cos(a) * .8, FLOOR - 18 + r * math.sin(a) + 10 * q * q, cols[4 if i % 2 else 3], q < .35)
    if since >= 0 and since < 7:  # the wisp shivers it off
        for i in range(7):
            a, r = i * 2.4, 10 + since * 1.8
            dv.spark(d, wx + r * math.cos(a), wy + r * .8 * math.sin(a), cols[3 + i % 2])
    return im.crop((AT, 0, AT + WIDE, 48))


def rising(im, cols, t, k):
    """The light that carries the sign up out of the bowl, dithered."""
    px, (x, y) = im.load(), SIGN
    for j in range(2, FLOOR - 20):
        half = 5 + (FLOOR - 20 - j) * .42
        for i in range(int(x - half), int(x + half) + 2):
            q = 1 - abs(i - x) / half
            v = k * (.25 + .75 * q) * (.4 + .6 * j / 27) * (.8 + .2 * math.sin(i * .9 + j * .35 + TAU * t))
            if v > BAYER[j % 4][i % 4]:
                px[i, j] = tuple(cols[1]) + (120,)


def tell(node, stage, k):
    """Frame k (0-39) of an omen's go: its sign grows out of the bowl, line by line."""
    cols, (im, d) = colours(node), canvas()
    u, since, done = min(1.0, k / 23), k - IMPACT, stage + (k >= IMPACT)
    t = ((stage * FRAMES + k) % 24) / 24
    whole = done == STAGES and since >= 0
    ground(im, BOWL + 17.5, 15)
    pool(im, BOWL + 17.5, 24, cols[2], .45 + .3 * u if since < 0 else .8)
    out = max(0, (since - 11) / 4) if whole else 0  # told: it goes in sparks
    rising(im, cols, t, (.30 + .10 * stage + .12 * u if since < 0 else .62 + (.25 if since < 5 else 0)) * (1 - out))
    im.alpha_composite(dv.bowl(cols, t * 3), (BOWL, FLOOR - 23))
    d = ImageDraw.Draw(im)
    sx, sy = SIGN[0], SIGN[1] + 1.2 * math.sin(TAU * t)
    if out < 1:
        shown = (stage + .8 * max(0, u - .15) / .85) / STAGES if since < 0 else done / STAGES
        pic = dv.sign(node, 30, REACH, shown, since in (0, 1, 2) or whole and since % 4 < 2)
        if out:
            pic = fade(pic, 1 - out)
        im.alpha_composite(pic, (int(sx - 14.5), max(0, int(sy - 14.5 + .5))))
        d = ImageDraw.Draw(im)
    for i in range(9):  # motes winding up from the water
        p = (t * 2 + i / 9) % 1
        a = p * 7 + i * 2.1
        x, y = sx + (4 + 9 * p) * math.cos(a), FLOOR - 20 - 26 * p
        if y > 1:
            dv.spark(d, x, y, WHITE if i % 4 == 0 else cols[3 + i % 2], i % 4 == 0 and p < .6)
    x1, y1 = tip(READ, k if k < HANDS else 0)
    if since < 0:  # the wand's own light, and the thread it draws with
        d.ellipse((x1 - 1 - u, y1 - 1 - u, x1 + 1 + u, y1 + 1 + u), fill=cols[3])
        d.point((x1, y1), fill=WHITE)
        for i in range(int(4 + 9 * u)):
            p = (i / 13 + t * 2) % 1
            dot(d, lerp(x1 + 2, sx - 10, p), lerp(y1, sy, p) - 4 * math.sin(p * math.pi), cols[4 if i % 3 == 0 else 2])
    elif since < 3:  # pointed at it: the line is drawn
        for i in range(12):
            p = i / 11
            dot(d, lerp(x1, sx - 6, p), lerp(y1, sy, p) - 3 * math.sin(p * math.pi), WHITE if i % 3 == 0 else cols[3], since < 2)
    if 0 <= since < 8 or out:
        q = since / 8 if since < 8 else out
        for i in range(12 if whole else 8):
            a = i * TAU / (12 if whole else 8) + .3
            r = 8 + 13 * math.sqrt(q)
            dv.spark(d, sx + r * math.cos(a), sy + r * .9 * math.sin(a), WHITE if i % 3 == 0 else cols[3], q < .4)
    return im.crop((AT, 0, AT + WIDE, 48))


def scene(node, k, stage):
    return pull(node, stage, k) if node in dv.WISPS else tell(node, stage, k)


def job(node):
    """The whole job as one sheet, COLS to a row (barn_poses.job)."""
    n = STAGES * FRAMES
    im = Image.new("RGBA", (COLS * WIDE, n // COLS * 48))
    for i in range(n):
        im.paste(scene(node, i % FRAMES, i // FRAMES), (i % COLS * WIDE, i // COLS * 48))
    dv.wisp.cache_clear()
    return im


def small_clips(node):
    """The fallback's wisp or bowl, 48 px."""
    cols = colours(node)

    def one(t, lit):
        im = Image.new("RGBA", (48, 48))
        if node in dv.WISPS:
            ground(im, 31, 9)
            im.alpha_composite(dv.wisp(node, t, 44, .72 if lit else .8, lit), (9, 2 + (t > .4)), (0, 0, 39, 44))
        else:
            ground(im, 28, 14)
            im.alpha_composite(dv.bowl(cols, t), (10, 24))
            im.alpha_composite(dv.sign(node, 26, 9, 1.0, lit), (15, 1 + (t > .4)))
        return im
    return {"idle": [one(0, False), one(.5, False)], "hit": [one(q, q < .5) for q in (.1, .3, .55, .8)]}


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the diviner's."""
    cols, out = colours(node), []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, [cols[3], cols[4], cols[2]], NECK + 1 - at, 26, k + 1, 10, 4)
        out.append(im)
    return out
