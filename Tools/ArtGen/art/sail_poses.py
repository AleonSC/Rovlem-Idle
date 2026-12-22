"""Sailing in strip mode (WorkScene.cs, Boat.cs; mockups/sailing-strip): the crew, what they work, and the boats. The places behind
are sail_strip.py; the small clips (anim.py crew_clips, chore_clips, boat_clips, bow_clips) stay as a fallback.

On the quay and on other people's decks (JOBS) a job is STAGES goes, as Husbandry's (barn_poses.py): planks scrubbed, a coil
wound, kegs filled, a ship loaded, a hull tarred, fares, fish or cargo. Then a new one starts.
  "player_<job>_sailor"  the worker and what moves with their hands: HANDS frames, COLS to a row, WIDTH px square, their own 48 px frame
                        at the bottom left. In a STAGED job all of that once per go, as the work moves along
  "<job>_job", "<job>_burst"  what stays put, as a barn chore's (barn_poses.py FRAMES, AT, WIDE), and a click's puff
On your own boat (Boat.cs), Skipper's skiff or Captain's ship:
  "player_steer_strip", "player_ship_strip"  you at the tiller, at the wheel; "worker2_brace_strip"... a sailor at each of CREW's stations.
                        All are cut off at the rail, so the boat can be drawn behind them; "foreman_..." is the First Mate
  "<voyage>_skiff", "<voyage>_ship", "<voyage>_shipsmall"  the boat, its sails FILLS steps fuller, SHEET to a row (small: phones)
  "<voyage>_hold", "<voyage>_cargo"  what lies aboard after 0-5 goes, and one of it, flying in
  "skiff_wake", "skiff_rest", ("ship_", "shipsmall_") "boat_spray"  the foam round her under way and lying still, and a wave on the bow
  "ship_lamps"          her lit windows and lantern, whatever the hour
All are drawn on one canvas CW wide, the worker's frame starting PX in."""
import functools
import math
import random

from PIL import Image, ImageDraw

from . import arms
from .barn_poses import AT, CAST, COLS, CW, FRAMES, HANDS, PX, STAGES, WIDE, blank, keys, lay
from .chore_poses import BURST, IMPACT, bits, lerp, outline, shade as sh
from .sail_strip import coil, crate, keg

TAU = math.tau
WOOD, STEEL, ROPE, PALE, INK = (150, 104, 66), (176, 184, 198), (226, 202, 152), (240, 232, 214), (24, 16, 12)
BRASS, LAMP, TARRED = (238, 194, 100), (255, 214, 120), (48, 38, 40)
FISH = ((236, 140, 112), (166, 202, 214), (224, 234, 236))
JOBS = ("dock_scrub_deck", "dock_coil_rope", "dock_top_off_kegs", "dock_load_ship", "dock_tar_hull", "crew_ferry", "crew_fishing_boat", "crew_merchant_ship")
STAGED = JOBS[0], JOBS[1], JOBS[4]
WIDTH = dict(zip(JOBS, (84, 64, 72, 80, 88, 96, 68, 96)))
CREW = ("brace", "stow", "swab", "lookout")  # the sailors' stations, in hiring order
STRIPS = ("steer_strip", "ship_strip") + tuple(c + "_strip" for c in CREW)
VERBS = tuple(j + "_sailor" for j in JOBS) + STRIPS
SW = 64  # the strips' frames


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(24, 20, 18, 255))


def rnd(v):
    return math.floor(v + 0.5)


class Pose:
    """One frame's canvas. stand() and hand() draw the worker; body(dy, kneel): without arms, dy px lower."""

    def __init__(self, body, skin):
        self.im, self.body, self.skin = blank(), body, skin

    def add(self, *fns):
        self.im.alpha_composite(lay(*fns))

    def stand(self, dy=0, kneel=False, dx=0):
        self.im.alpha_composite(self.body(dy, kneel), (PX + dx, 0))

    def hand(self, x, y):
        px = arms.hand_pixels(rnd(x) + PX, rnd(y), self.skin, way=(1, 0))
        self.add(lambda d: [d.point(q, fill=c) for q, c in px.items()])

    def cut(self, y):
        """Nothing below the rail."""
        self.im.paste((0, 0, 0, 0), (0, y, CW, 48))


def by_turns(f):
    """How far down each hand is, hauling hand over hand."""
    return f % 8 / 8, (f + 4) % 8 / 8


# ---------------------------------------------------------------- the jobs: the worker's part (p, frame 0-25, n goes done, bob)

def scrub(p, f, n, bob):
    s = (0, 4, 8, 4)[f // 2 % 4] if f < IMPACT - 2 else 9
    x = 46 + n * 5 + s
    p.stand(bob + (1 if s > 5 else 0), True, n * 3)

    def bucket(d):
        d.polygon([(14, 36), (25, 36), (23, 46), (16, 46)], fill=(146, 100, 62))
        d.line((15, 40, 24, 40), fill=STEEL)
        for k in range(4):
            d.ellipse((13 + k * 3, 33 - k % 2, 17 + k * 3, 37 - k % 2), fill=(236, 248, 252))
    p.add(bucket)
    p.add(lambda d: (d.rectangle((x, 38, x + 13, 40), fill=(180, 126, 76)), d.rectangle((x + 1, 41, x + 12, 43), fill=(244, 232, 196))))
    p.add(lambda d: [d.ellipse((x + 12 - k * 5 % 23, 41 - k * 3 % 5, x + 15 - k * 5 % 23, 44 - k * 3 % 5), fill=(240, 250, 255)) for k in range(6)])
    for q in (3, 9):
        p.hand(x + q - PX, 36)


def rope(p, f, n, bob):
    p.stand(bob + (1 if f % 8 > 3 and f < IMPACT - 1 else 0))
    a, b = by_turns(f)
    (x1, y1), (x2, y2) = [(30 + 5 * k + PX, 34 - 13 * k) for k in (a, b)]
    q, w, done = 74, 15 - n, min(1, f / 24)
    p.add(lambda d: d.arc((q - w, 35 - n * 3, q + w, 40 - n * 3), 0, 360 * done, fill=ROPE, width=2))  # this turn of the coil
    p.add(lambda d: d.line((66, 0, x1, min(y1, y2)), fill=ROPE, width=2), lambda d: d.line((x1, y1, x2, y2), fill=ROPE, width=2),
          lambda d: d.line((x1, max(y1, y2), 60 + 6 * math.cos(f / 24 * TAU), 37 - n * 3), fill=ROPE, width=2))
    p.hand(x1 - PX, y1)
    p.hand(x2 - PX, y2)


def pour(p, f, n, bob):
    p.stand(bob)
    fill, tip = min(1, f / 23), 3 <= f < 23

    def cask(d):
        keg(d, 58, 46, 22, 21, (164, 108, 62))
        d.ellipse((60, 23, 78, 28), fill=(92, 58, 38))
        d.ellipse((61, 27 - 3 * fill, 77, 30 - 3 * fill), fill=(238, 176, 66))
        if fill > .6:
            for k in range(5):
                d.ellipse((60 + k * 3, 22 - k % 2 - 2 * fill, 65 + k * 3, 27 - k % 2), fill=(255, 248, 226))
    p.add(cask)

    def jug(d):
        if tip:
            d.polygon([(43, 9), (54, 5), (62, 14), (52, 20)], fill=STEEL)
            d.line((44, 9, 54, 5), fill=sh(STEEL, 1.25))
            d.line((61, 15, 64, 16), fill=STEEL, width=2)
        else:
            d.rectangle((46, 13, 57, 27), fill=STEEL)
            d.line((46, 13, 46, 27), fill=sh(STEEL, 1.25))
    p.add(jug)
    if tip:
        d = ImageDraw.Draw(p.im)
        d.line((64, 17, 66, 20, 66, 25), fill=(238, 176, 66), width=3)
        d.line((65, 18, 66, 25), fill=(255, 222, 130))
    p.hand(32, 16 if tip else 22)
    p.hand(40 if tip else 34, 20 if tip else 28)


def load(p, f, n, bob):
    p.stand(bob + (1 if f % 8 > 3 and f < 21 else 0))
    x, y, s = 78, 44 - 26 * min(f, 20) / 20, rnd(1.4 * math.sin(f))
    if f < IMPACT:  # let go: it drops into its place (load_job)
        p.add(lambda d: (d.line((80, 0, x + s, y - 17), fill=ROPE), d.line((x + s, y - 17, x - 6 + s, y - 12), fill=ROPE), d.line((x + s, y - 17, x + 6 + s, y - 12), fill=ROPE)),
              lambda d: crate(d, x - 6 + s, rnd(y), 12, (208, 152, 92)))
    a, b = by_turns(f)
    p.add(lambda d: d.line((62, 0, 44, 18, 42, 36), fill=ROPE), lambda d: d.ellipse((36, 41, 50, 46), fill=ROPE, outline=(150, 114, 70)))
    p.hand(32, 17 + 14 * a)
    p.hand(31, 17 + 14 * b)


ROWS = (11, 19, 27, 35, 43)  # the hull's planks, tarred from the top


def tar(p, f, n, bob):
    y, x0 = ROWS[n], 57 + max(0, n - 2) * 5
    x = x0 + min(1, f / 23) * (38 - max(0, n - 2) * 5)
    d = ImageDraw.Draw(p.im)
    if f < IMPACT:
        d.line((x0, y, x, y), fill=TARRED, width=7)
        d.line((x0 + 3, y - 2, x, y - 2), fill=(112, 100, 112))
    p.stand(bob, n > 2, rnd((x - x0) * .3))
    hx, hy, bx = 34 + PX + (x - x0) * .3, lerp(20, 36, n / 4), x + (f % 4 > 1)
    p.add(lambda d: d.line((hx - 6, hy + 2, bx - 4, y), fill=WOOD, width=2), lambda d: d.rectangle((bx - 4, y - 3, bx + 2, y + 3), fill=(60, 48, 48)))
    p.hand(hx - PX - 4, hy)
    p.hand(lerp(hx, bx, .45) - PX, lerp(hy, y, .45))
    p.add(lambda d: (d.rectangle((13, 37, 23, 45), fill=(84, 86, 98)), d.ellipse((13, 35, 23, 39), fill=(40, 32, 34))))  # the pot, steaming
    d = ImageDraw.Draw(p.im)
    for q in range(3):
        u = (f / 24 * 2 + q / 3) % 1
        d.ellipse((16 + 3 * math.sin(u * 6 + q), 32 - 14 * u, 19 + 3 * math.sin(u * 6 + q), 35 - 14 * u), fill=(214, 210, 212, int(190 * (1 - u))))


def ferry(p, f, n, bob):
    """The long sweep."""
    a = f / 24 * TAU * 2 if f < IMPACT else 0
    p.stand(bob + (1 if math.cos(a) > .3 and f else 0), dx=rnd(2 * math.sin(a)))
    hx, hy = 47 + 5 * math.sin(a), 25 + 2.5 * math.cos(a)
    tx, ty = 104 - 6 * math.sin(a), 43 - 4 * math.cos(a)
    p.add(lambda d: (d.rectangle((70, 32, 73, 46), fill=(110, 74, 48)), d.rectangle((68, 30, 75, 33), fill=STEEL)))
    p.add(lambda d: d.line((hx - 5, hy - 2, 71, 31, tx - 10, ty - 5), fill=(206, 158, 100), width=2),
          lambda d: d.line((tx - 12, ty - 6, tx, ty), fill=(222, 178, 118), width=5))
    p.hand(hx - PX - 2, hy)
    p.hand(hx - PX + 6, hy + 2)


def net(p, f, n, bob):
    """Hauling the net in over the rail."""
    p.stand(bob + (1 if f % 8 > 3 and f < 22 else 0))
    up = min(1, f / 21)
    x, y, h = 68, lerp(46, 14, up), 12 + 6 * up

    def bag(d):
        d.polygon([(x - 2, y - 2), (x + 2, y - 2), (x + 9, y + h * .6), (x + 5, y + h), (x - 5, y + h), (x - 9, y + h * .6)], fill=(120, 142, 132))
        r = random.Random(4)
        for _ in range(9):
            qx, qy = x + r.randint(-6, 4), y + h * r.uniform(.4, .9)
            d.ellipse((qx, qy, qx + 4, qy + 2), fill=r.choice(FISH))
        for k in range(-9, 10, 4):
            d.line((x, y - 2, x + k, y + h * .7), fill=(214, 200, 160))
        d.line((x - 8, y + h * .5, x + 8, y + h * .5), fill=(214, 200, 160))
    if f < IMPACT:  # then it's tipped in the box (net_job)
        p.add(lambda d: d.line((66, 0, x, y - 2), fill=ROPE), lambda d: d.line((66, 0, 47, 19, 45, 38), fill=ROPE))
        p.add(bag)
        d = ImageDraw.Draw(p.im)
        for k in range(5 if up > .2 else 0):  # dripping
            u = (f / 24 * 3 + k * .23) % 1
            d.line((x - 6 + k * 3, y + 18 + u * 14, x - 6 + k * 3, y + 20 + u * 14), fill=(206, 234, 244))
    a, b = by_turns(f)
    p.hand(34, 18 + 13 * a)
    p.hand(33, 18 + 13 * b)


def hoist(p, f, n, bob):
    """Hoisting a square sail, which cracks open as the wind takes it."""
    p.stand(bob + (1 if f % 8 > 3 and f < 23 else 0))
    full = f >= IMPACT
    up = 1 if full else (1 - f / 3) * .8 if f < 3 else (f - 3) / 19 if f < 22 else 1
    y0, b = rnd(lerp(30, 3, up)), (5 if full else 1) + f % 2

    def pole(d):
        d.rectangle((76, 0, 79, 46), fill=(120, 80, 52))
        d.line((76, 0, 76, 46), fill=(168, 118, 76))

    def sail(d):
        y1 = min(33, y0 + (28 if up > .5 else 28 * max(.25, up * 2)))
        ym = (y0 + y1) / 2
        d.polygon([(60, y0), (98, y0), (98 + b, ym), (97, y1), (59, y1), (60 + b, ym)], fill=PALE)
        for q in (69, 79, 89):
            d.line((q, y0, q + b, ym, q - 1, y1), fill=sh(PALE, .86))
        if y1 - y0 > 14:
            d.ellipse((74 + b, ym - 5, 85 + b, ym + 5), fill=(204, 74, 64))
            d.ellipse((77 + b, ym - 2, 82 + b, ym + 2), fill=PALE)
        d.line((57, y0, 101, y0), fill=(110, 72, 46), width=2)
    p.add(pole)
    p.add(sail)
    p.add(lambda d: d.line((77, 0, 48, 14, 45, 40), fill=ROPE))
    a, b_ = by_turns(f)
    p.hand(35, 16 + 14 * a)
    p.hand(34, 16 + 14 * b_)


HOLD = dict(zip(JOBS, (scrub, rope, pour, load, tar, ferry, net, hoist)))


# ---------------------------------------------------------------- ...and what stays put: (n goes done, u seconds since the last landed or None)

def scrub_job(im, n, u):
    shadow(im, 24, 104)

    def planks(d):  # the grimy boards, one more bright each go
        for k in range(5):
            x, clean = 46 + k * 11, k < n
            c = (232, 192, 134) if clean else (110, 88, 62)
            d.polygon([(x, 41), (x + 10, 41), (x + 10, 46), (x, 46)], fill=c)
            d.line((x, 43, x + 10, 43), fill=sh(c, .82))
            if not clean:
                d.point([(x + 2, 42), (x + 6, 44), (x + 8, 42), (x + 4, 45)], fill=(70, 62, 44))
            elif u is not None and k == n - 1 and u < 1:
                d.line((x + 5, 38, x + 5, 44), fill=(255, 255, 240))
                d.line((x + 2, 41, x + 8, 41), fill=(255, 255, 240))
    im.alpha_composite(lay(planks))


def rope_job(im, n, u):
    shadow(im, 24, 92)

    def heap(d):  # the coil, a turn higher each go
        for j in range(2 + n):
            w = 32 - j * 2
            d.ellipse((74 - w // 2, 41 - j * 3, 74 + w // 2, 46 - j * 3), fill=sh(ROPE, .8 if j % 2 else 1.0), outline=(150, 114, 70))
    im.alpha_composite(lay(heap))


def pour_job(im, n, u):
    shadow(im, 24, 110)
    im.alpha_composite(lay(lambda d: [keg(d, 86 + k % 2 * 10, 46 - k // 2 * 11, 9, 10) for k in range(n)]))
    if u is not None and u < .35:
        d = ImageDraw.Draw(im)
        for k in range(5):
            y = 20 - 9 * math.sin(u / .35 * math.pi) + k % 2 * 3
            d.rectangle((74 + k * 4, y, 75 + k * 4, y + 1), fill=(255, 248, 226))


STACK = [(66, 46), (80, 46), (94, 46), (73, 33), (87, 33)]


def load_job(im, n, u):
    shadow(im, 24, 108)
    falling = u is not None and u < .3
    im.alpha_composite(lay(*[functools.partial(crate, x=x, y=y, s=12) for x, y in STACK[:n - 1 if falling else n]]))
    if falling:
        (x, y), k = STACK[n - 1], u / .3
        im.alpha_composite(lay(lambda d: crate(d, rnd(lerp(72, x, k)), rnd(lerp(18, y, k * k)), 12, (208, 152, 92))))


def tar_job(im, n, u):
    shadow(im, 24, 110)

    def hull(d):
        c = (186, 130, 82)
        d.polygon([(52, 6), (109, 3), (109, 46), (68, 46), (57, 34)], fill=c)
        for k, y in enumerate(ROWS):
            if k < n:
                d.line((54 + max(0, k - 2) * 5, y, 109, y - 1), fill=TARRED, width=7)
                d.line((62 + k * 3, y - 2, 82 + k * 4, y - 2), fill=(112, 100, 112))
            d.line((52 + max(0, k - 2) * 5, y + 4, 109, y + 3), fill=sh(c, .62))
        d.line((52, 6, 109, 3), fill=(226, 182, 92), width=2)
    im.alpha_composite(lay(hull))


def ferry_job(im, n, u):
    shadow(im, 24, 60)
    flying = u is not None and u < .45
    im.alpha_composite(lay(lambda d: (d.rectangle((80, 38, 95, 46), fill=(150, 62, 56)), d.line((80, 38, 95, 38), fill=(226, 182, 92)), d.rectangle((86, 41, 89, 43), fill=(226, 182, 92))),
                           lambda d: [d.ellipse((80 + k * 3, 34 - k % 2 * 2, 84 + k * 3, 38 - k % 2 * 2), fill=(250, 206, 92)) for k in range(n - 1 if flying else n)]))
    if flying:  # a fare
        k = u / .45
        x, y = rnd(lerp(105, 88, k)), rnd(lerp(24, 34, k) - 16 * math.sin(math.pi * k))
        im.alpha_composite(lay(lambda d: d.ellipse((x - 2, y - 3, x + 3, y + 2), fill=(255, 224, 120))))


def net_job(im, n, u):
    shadow(im, 24, 104)

    def box(d):
        d.rectangle((86, 37, 108, 46), fill=(196, 146, 92))
        for y in (40, 43):
            d.line((86, y, 108, y), fill=(140, 98, 60))
        d.line((86, 37, 108, 37), fill=(232, 186, 124))
    im.alpha_composite(lay(lambda d: [d.ellipse((87 + k * 7 % 16, 35 - k // 5 * 3, 93 + k * 7 % 16, 38 - k // 5 * 3), fill=FISH[k % 3]) for k in range(n * 3)]))
    im.alpha_composite(lay(box))
    if u is not None and u < .45:
        r, k = random.Random(2), u / .45
        spots = [(r.randint(84, 100), r.randint(6, 18), FISH[i % 3]) for i in range(7)]
        im.alpha_composite(lay(*[functools.partial(lambda d, x, y, c: d.ellipse((x, y, x + 6, y + 3), fill=c), x=x, y=rnd(y + 20 * k * k), c=c) for x, y, c in spots]))


def hoist_job(im, n, u):
    shadow(im, 24, 108)
    im.alpha_composite(lay(*[functools.partial(crate, x=62 + k % 4 * 11 + k // 4 * 5, y=46 - k // 4 * 9, s=9) for k in range(n)]))


WORK = dict(zip(JOBS, (scrub_job, rope_job, pour_job, load_job, tar_job, ferry_job, net_job, hoist_job)))
# A click's puff: its colours and where it is.
PUFF = dict(zip(JOBS, ((((240, 250, 255), (190, 226, 240)), 60, 40), ((ROPE, (180, 150, 104)), 72, 34), (((255, 248, 226), (238, 176, 66)), 68, 22),
                       (((208, 152, 92), (240, 220, 180)), 76, 30), ((TARRED, (112, 100, 112)), 72, 26), (((250, 206, 92), (255, 240, 180)), 86, 34),
                       (((206, 234, 244), (240, 250, 255)), 68, 34), (((255, 255, 255), (222, 214, 196)), 78, 20))))


def job(node):
    """The whole job as one sheet, COLS to a row (barn_poses.job)."""
    im = Image.new("RGBA", (COLS * WIDE, STAGES * FRAMES // COLS * 48))
    for i in range(STAGES * FRAMES):
        n, k, one = i // FRAMES, i % FRAMES, blank()
        WORK[node](one, n if k < IMPACT else n + 1, None if k < IMPACT else 0.05 if k == IMPACT else 0.16 if k < HANDS else 0.22 + (k - HANDS) / 12)
        im.paste(one.crop((PX + AT, 0, PX + AT + WIDE, 48)), (i % COLS * WIDE, i // COLS * 48))
    return im


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the worker's."""
    cols, x, y = PUFF[node]
    out = []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, cols, x - PX - at, y, k + 1, 9, 4)
        out.append(im)
    return out


# ---------------------------------------------------------------- aboard your own boat: cut off at the rail

SKIFF_RAIL, WHEEL_RAIL, DECK_RAIL = 33, 42, 43  # the first row of the frame that doesn't show


def steer(p, f, bob):
    """At the tiller, the sheet in the other hand."""
    lean, fill = rnd(2 * math.sin(min(f, 23) / 23 * math.pi)), 1 if f >= IMPACT else .25 + .7 * min(1, f / 23)
    p.stand(bob, dx=-lean)
    p.cut(SKIFF_RAIL)
    p.add(lambda d: d.line((13, 32, 30 - lean, 29), fill=(206, 158, 100), width=2), lambda d: d.line((42 - 6 * fill, 25, 43, 30), fill=ROPE))
    p.hand(17 - lean, 29)
    p.hand(31, 30)


def wheel(p, f, bob):
    """At the ship's wheel."""
    a = f / 24 * 1.4 if f < IMPACT else .7 if f == IMPACT else .3
    p.stand(bob)

    def draw(d):
        d.rectangle((50, 28, 53, 47), fill=(116, 76, 50))
        for q in range(8):
            u = a + q * TAU / 8
            d.line((51.5, 26, 51.5 + 11 * math.cos(u), 26 + 11 * math.sin(u)), fill=(220, 172, 108), width=2 if q % 2 else 1)
        d.ellipse((44, 18, 59, 34), outline=(178, 122, 74), width=2)
        d.ellipse((49, 23, 54, 29), fill=BRASS)
    p.add(draw)
    p.cut(WHEEL_RAIL)
    for q in (3.6, 2.4):
        p.hand(51 - PX + 7 * math.cos(q + a * .3), 26 + 8 * math.sin(q + a * .3))


def brace(p, f, bob):
    p.stand(bob + (1 if f % 8 > 3 else 0))
    a, b = by_turns(f)
    p.add(lambda d: d.line((66, 0, 45, 18, 43, 42), fill=ROPE))
    p.cut(DECK_RAIL)
    p.hand(33, 17 + 14 * a)
    p.hand(32, 17 + 14 * b)


def stow(p, f, bob):
    p.stand(bob + (1 if 6 < f < 12 else 0))
    y, = keys(f, [(0, 40), (7, 40), (15, 25), (22, 22), (24, 34), (25, 38)])
    p.add(lambda d: crate(d, 46, y, 13, (208, 152, 92)))
    p.cut(DECK_RAIL)
    p.hand(34, y - 3)
    p.hand(44, y - 2)


def swab(p, f, bob):
    s = rnd(5 * math.sin(f / 24 * TAU * 3))
    p.stand(bob, dx=int(s / 3))
    p.add(lambda d: d.line((38, 18, 60 + s, 42), fill=WOOD, width=2), lambda d: [d.line((60 + s, 41, 56 + s + k * 2, 46), fill=(236, 230, 214), width=2) for k in range(5)])
    p.cut(DECK_RAIL)
    p.hand(30 + int(s / 3), 22)
    p.hand(38 + int(s / 2), 31)


def lookout(p, f, bob):
    """Waves at landfall, then the glass goes up again."""
    p.stand(bob)
    p.cut(DECK_RAIL)
    if f >= IMPACT or 0 < f < 6:
        p.hand(29 + 2 * (f % 3 - 1), 8)
        p.hand(32, 29)
        return
    p.add(lambda d: (d.line((42, 21, 56, 18), fill=(206, 158, 78), width=3), d.line((54, 18, 62, 17), fill=(238, 200, 120), width=4)))
    p.hand(34, 22)
    p.hand(41, 20)


ABOARD = dict(zip(STRIPS, (steer, wheel, brace, stow, swab, lookout)))


def frames(verb, body, skin):
    """The verb's working frames."""
    if verb in ABOARD:
        return [_shot(body, skin, SW, lambda p: ABOARD[verb](p, f, 0)) for f in range(HANDS)]
    node = verb[:-len("_sailor")]
    return [_shot(body, skin, WIDTH[node], lambda p: HOLD[node](p, f, n, 0)) for n in range(STAGES if node in STAGED else 1) for f in range(HANDS)]


def idle(verb, body, skin):
    if verb in ABOARD:
        return [_shot(body, skin, SW, lambda p: ABOARD[verb](p, 0, bob)) for bob in (0, 1)]
    node = verb[:-len("_sailor")]
    return [_shot(body, skin, WIDTH[node], lambda p: HOLD[node](p, 0, 0, bob)) for bob in (0, 1)]


def _shot(body, skin, size, draw):
    p = Pose(body, skin)
    draw(p)
    out = Image.new("RGBA", (size, size))
    out.alpha_composite(p.im.crop((PX, 0, min(CW, PX + size), 48)), (0, size - 48))
    return out


def sheet(shots):
    """COLS to a row."""
    size = shots[0].width
    im = Image.new("RGBA", (COLS * size, -(-len(shots) // COLS) * size))
    for i, s in enumerate(shots):
        im.paste(s, (i % COLS * size, i // COLS * size))
    return im


# ---------------------------------------------------------------- the boats (Boat.cs holds the same numbers)

FILLS, SHEET, ICON = 8, 4, 16
SKIFFS = {"sail_coastal_run": (240, 232, 214), "sail_chart_waters": (92, 142, 178), "sail_island_hop": (232, 122, 82), "sail_river_trade": (206, 156, 84)}
SHIPS = {"sail_trade_route": ((150, 92, 56), (242, 234, 214), (204, 74, 64)), "sail_far_isles": ((156, 72, 54), (250, 226, 176), (62, 132, 122)),
         "sail_edge_of_map": ((84, 76, 96), (196, 188, 184), (112, 74, 140)), "sail_firmament": ((66, 82, 128), (222, 234, 250), (238, 200, 110))}
LENGTH = {"ship": 292, "shipsmall": 164}
SKIFF_WL, SHIP_H, SHIP_WL, OX, QD = 42, 72, 66, 14, 64  # the waterlines, the ship's canvas, where her stern is, her quarterdeck's length
MAST = QD + 34
SKIFF_HOLD, SHIP_HOLD = (48, 6, 60, 27), (OX + MAST + 12, 20, 62, 33)  # x, y, w, h


def skiff(node, k):
    """Your own boat, its sails k of FILLS - 1 full."""
    im, fill, c, red = blank(), .25 + .75 * k / (FILLS - 1), (164, 104, 62), SKIFFS[node]
    flap = (1 if k % 2 else -1) * (1 - fill) * 1.5

    def sails(d):
        q = 45 - 6 * fill
        d.polygon([(65, 1), (65, 24), (q, 24), (q - 2 - 2 * fill + flap, 15)], fill=red)
        d.line((63, 4, q + 4, 22), fill=sh(red, .86))
        d.line((64, 12, q, 20), fill=sh(red, .8))
        d.polygon([(69, 3), (103, 29), (72, 29), (76 + 5 * fill + flap, 16)], fill=sh(PALE, .97))
        d.line((71, 8, 84 + 3 * fill, 27), fill=sh(PALE, .84))
    im.alpha_composite(lay(sails))
    im.alpha_composite(lay(lambda d: (d.rectangle((66, 0, 68, 34), fill=(128, 86, 54)), d.line((66, 0, 66, 34), fill=(172, 122, 78)), d.line((42 - 6 * fill, 25, 67, 25), fill=(150, 104, 66), width=2))))
    im.alpha_composite(lay(lambda d: d.polygon([(66, 0), (56, 1 + k % 2), (66, 4)], fill=(63, 143, 168))))

    def hull(d):
        d.polygon([(9, 32), (15, 33), (90, 33), (106, 27), (98, 42), (90, 46), (18, 46), (11, 41)], fill=c)
        d.polygon([(10, 37), (100, 37), (98, 42), (90, 46), (18, 46), (11, 41)], fill=sh(c, .8))
        for y in (36, 40):
            d.line((11, y, 101, y - 1), fill=sh(c, .62))
        d.line((9, 32, 15, 33, 90, 33, 106, 27), fill=BRASS, width=2)
        d.rectangle((5, 33, 9, 46), fill=(116, 76, 50))
        d.ellipse((92, 32, 95, 35), fill=BRASS)
    im.alpha_composite(lay(hull))
    return im


def ship(node, kind, k):
    """Your ship, bow right."""
    (hull, cloth, mark), L = SHIPS[node], LENGTH[kind]
    im, fill = Image.new("RGBA", (L + 40, SHIP_H)), .3 + .7 * k / (FILLS - 1)
    flap = (1 if k % 2 else -1) * (1 - fill) * 2
    masts = [MAST + q * 74 for q in range(3) if MAST + q * 74 < L - 36]

    def on(*fns):
        one = Image.new("RGBA", im.size)
        d = ImageDraw.Draw(one)
        for f in fns:
            f(d)
        im.alpha_composite(outline(one))
    on(lambda d: [(d.line((OX + a, 3, OX + a - 30, 50), fill=(92, 72, 62)), d.line((OX + a, 3, OX + a + 28, 52), fill=(92, 72, 62)),
                   [d.line((OX + a - 5 - q * 5, 10 + q * 8, OX + a - 2 - q * 3, 10 + q * 8), fill=(130, 104, 82)) for q in range(5)]) for a in masts])
    for i, a in enumerate(masts):
        x = OX + a
        on(lambda d: (d.rectangle((x - 1, 1, x + 2, 60), fill=(116, 76, 50)), d.line((x - 1, 1, x - 1, 60), fill=(164, 114, 74))))
        for y0, y1, w in ((4, 17, 20), (20, 41, 29)):
            b, ym = 2 + 8 * fill + flap, (y0 + y1) / 2

            def sail(d):
                d.polygon([(x - w, y0), (x + w, y0), (x + w + b, ym), (x + w + 1, y1), (x - w - 1, y1), (x - w + b, ym)], fill=cloth)
                for q in range(-w + 9, w, 10):
                    d.line((x + q, y0, x + q + b, ym, x + q, y1), fill=sh(cloth, .88))
                d.line((x - w, y1 - 1, x + w, y1 - 1), fill=sh(cloth, .78))
                if y0 > 10:  # your mark
                    cx = x + b
                    d.ellipse((cx - 8, ym - 7, cx + 8, ym + 7), fill=mark)
                    d.polygon([(cx, ym - 6), (cx + 2, ym - 1), (cx + 6, ym), (cx + 2, ym + 1), (cx, ym + 6), (cx - 2, ym + 1), (cx - 6, ym), (cx - 2, ym - 1)], fill=cloth)
                d.line((x - w - 3, y0, x + w + 3, y0), fill=(110, 72, 46), width=2)
            on(sail)
        on(lambda d: d.polygon([(x, 0), (x - 13, 1 + (k + i) % 2), (x, 4)], fill=(63, 143, 168)))
    if L - masts[-1] > 60:  # the jib
        jx = OX + masts[-1]
        on(lambda d: (d.polygon([(jx + 34, 14), (OX + L + 12, 42), (jx + 38, 46), (jx + 42 + 6 * fill, 30)], fill=sh(cloth, .95)), d.line((jx + 36, 18, OX + L, 42), fill=sh(cloth, .8))))
    on(lambda d: [crate(d, OX + masts[0] + 14 + q * 15, 58, 13) for q in range(3)])
    on(lambda d: (d.line((OX + 2, 46, OX + 2, 34), fill=(120, 96, 60), width=2), d.rectangle((OX - 2, 24, OX + 6, 34), fill=LAMP), d.polygon([(OX - 4, 24), (OX + 2, 19), (OX + 8, 24)], fill=BRASS)))

    def body(d):
        x = OX
        d.line((x + L - 10, 52, x + L + 22, 40), fill=(116, 76, 50), width=3)
        d.polygon([(x - 4, 47), (x + QD, 48), (x + QD + 4, 53), (x + L - 22, 53), (x + L, 47), (x + L - 7, 60), (x + L - 16, 72), (x + 6, 72), (x - 1, 62)], fill=hull)
        d.polygon([(x - 1, 62), (x + L - 8, 61), (x + L - 16, 72), (x + 6, 72)], fill=sh(hull, .78))
        for y in (57, 61, 65):
            d.line((x, y + 1, x + L - 8, y), fill=sh(hull, .66))
        d.line((x - 4, 47, x + QD, 48, x + QD + 4, 53, x + L - 22, 53, x + L, 47), fill=BRASS, width=2)
        for q in range(QD + 14, L - 26, 17):
            d.rectangle((x + q, 57, x + q + 5, 61), fill=(46, 30, 32))
            d.line((x + q, 56, x + q + 5, 56), fill=BRASS)
        for q in range(6, QD - 6, 13):  # the cabin's lit windows
            d.rectangle((x + q, 53, x + q + 7, 58), fill=LAMP)
            d.line((x + q + 3, 53, x + q + 3, 58), fill=sh(hull, .6))
        d.ellipse((x + L - 6, 43, x + L + 3, 51), fill=BRASS)  # the figurehead
        d.point([(x + L, 46), (x + L + 1, 46)], fill=INK)
    on(body)
    return im


def lamps():
    """What gives its own light aboard her: the same px on every ship."""
    im = ship("sail_trade_route", "shipsmall", 0).crop((0, 0, OX + QD, SHIP_H))
    out = Image.new("RGBA", im.size)
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y)) == LAMP + (255,):
                out.putpixel((x, y), LAMP + (255,))
    return out


def hold(node, icon):
    """What's aboard after 0-5 goes; the rail hides its foot."""
    out = []
    for n in range(STAGES + 1):
        im = Image.new("RGBA", (62, 72))
        for k in range(n):
            at = (4 + k % 4 * 9 + k // 4 * 5, 22 - SKIFF_HOLD[1] - k // 4 * 7 + k % 2) if node in SKIFFS else (1 + k % 3 * 15 + k // 3 * 7, 32 - SHIP_HOLD[1] - k // 3 * 8)
            im.alpha_composite(icon, (max(0, at[0]), max(0, at[1])))
        w, h = (SKIFF_HOLD if node in SKIFFS else SHIP_HOLD)[2:]
        out.append(im.crop((0, 0, w, h)))
    return out


FOAM_N, FOAM_LEFT, FOAM_UP, FOAM_H = 14, 28, 5, 12  # the foam's frames (a second's loop), how far it starts left of the boat and above the waterline, its height
WHITE, SPRAY = (244, 252, 254, 255), (190, 224, 234, 255)


def foam(width, x0, x1, moving):
    """The waterline from x0 to x1; under way also her wake and the wave at her bow."""
    out = []
    for i in range(FOAM_N):
        im = Image.new("RGBA", (width + FOAM_LEFT, FOAM_H))
        d = ImageDraw.Draw(im)
        for x in range(x0, x1 + 1):
            y, X = FOAM_UP + rnd(math.sin(x / 6 + i / FOAM_N * TAU) * .8), x + FOAM_LEFT
            d.point((X, y), fill=WHITE if (x * 3 + i) % 7 < 5 else (176, 214, 226, 255))
            for k in range(1, 5):  # her shadow on the water
                if (x + k) % 3:
                    d.point((X, y + k), fill=(20, 50, 74, 120 - k * 18))
        if moving:
            for k in range(7):
                u = (i / FOAM_N * 2 + k / 7) % 1
                x = FOAM_LEFT + x0 - u * 26
                d.line((x, FOAM_UP + 1 + k % 3, x + 5 - 3 * u, FOAM_UP + 1 + k % 3), fill=WHITE if k % 2 else SPRAY)
            for k in range(6):
                x = FOAM_LEFT + x1 - 4 + k * 2
                d.line((x, FOAM_UP - max(0, 2 - abs(k - 3)) - (i // 2 + k) % 2, x, FOAM_UP + 1), fill=WHITE)
        out.append(im)
    return out


def spray():
    """A wave on the bow, 10 frames; the bow at the waterline is 20 px in, 24 down."""
    out = []
    for i in range(10):
        im, r, k = Image.new("RGBA", (48, 28)), random.Random(3), (i + .5) / 10
        d = ImageDraw.Draw(im)
        for _ in range(26):
            q, v = r.uniform(-14, 9), r.uniform(5, 19)
            x, y = rnd(20 + q * (.3 + k)), rnd(24 - v * math.sin(k * math.pi))
            d.rectangle((x, y, x + r.randint(0, 1), y + r.randint(0, 1)), fill=WHITE if r.random() < .6 else SPRAY)
        out.append(im)
    return out


def grid(shots, cols):
    w, h = shots[0].size
    im = Image.new("RGBA", (w * cols, -(-len(shots) // cols) * h))
    for i, s in enumerate(shots):
        im.paste(s, (i % cols * w, i // cols * h))
    return im


def sheets(nodes, item):
    """Name -> sheet of everything here that isn't a worker. item(node, px): the voyage's cargo."""
    out = {n + "_job": job(n) for n in nodes if n in JOBS}
    for n in nodes:
        if n not in SKIFFS and n not in SHIPS:
            continue
        icon = Image.new("RGBA", (ICON, ICON))
        icon.alpha_composite(item(n, ICON - 2), (1, 1))
        icon = outline(icon)
        out[n + "_cargo"], out[n + "_hold"] = icon, grid(hold(n, icon), STAGES + 1)
        if n in SKIFFS:
            out[n + "_skiff"] = grid([skiff(n, k) for k in range(FILLS)], SHEET)
        for kind in LENGTH if n in SHIPS else ():
            out["%s_%s" % (n, kind)] = grid([ship(n, kind, k) for k in range(FILLS)], SHEET)
    for kind, w, x0, x1 in [("skiff", CW, 11, 97)] + [(k, L + 40, OX + 2, OX + L - 12) for k, L in LENGTH.items()]:
        for moving in (True, False):
            out["%s_%s" % (kind, "wake" if moving else "rest")] = grid(foam(w, x0, x1, moving), SHEET)
    out["boat_spray"], out["ship_lamps"] = grid(spray(), 10), lamps()
    return out
