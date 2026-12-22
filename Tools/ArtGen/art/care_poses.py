"""Husbandry's care poses for the work scene (anim.py care_pose): the worker's arm, tool and what flies off it.
Same 7 frames as every worker verb: ready, raise, raise, high, swing, impact (the action lands), recover.
The tool tier colours the pail, the wand's ferrule and the brush's band."""
import math

from art import arms
from artgen import hexc, shade

VERBS = ["feed", "play", "groom"]
GRAIN = ("#e8c860", "#d0a040", "#f0dc90")
FEED_POSES = [(-70, 0), (-55, 0), (-30, 0), (-5, 0), (25, 1), (35, 2), (-40, 3)]   # (arm deg, grain: 0 in hand, 1-2 flying, 3 landed)
PLAY_POSES = [(10, 0), (35, 0), (60, 0), (75, 0), (20, 0), (-5, 1), (30, 2)]     # (wand deg, heart: 1 pops, 2 rises and fades)
GROOM_POSES = [(0.24, 0), (0.33, 0), (0.24, 0), (0.33, 0), (0.22, 0), (0.40, 1), (0.30, 2)]  # (reach, fluff: 1 kicks up, 2 drifts)


def pose(verb, i, body, look, steel, b=0.0, idle=False):
    """feed: fling grain from a pail at the hip; play: flick a feather wand (a heart pops); groom: brush along the
    animal's side (fluff and a sparkle). body: draws the worker without the arm; b: the bob (0..1 of the frame);
    idle: frame 0 with nothing flying."""
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    wood = hexc("#7a5130")
    if verb == "groom":
        body = arms.nearer(body, cloth, 4)

    def arm_to(c, hx, hy):
        arms.arm(c, [(0.36, 0.60 + b), (hx, hy)], skin, cloth)

    def polar(deg, r):
        a = math.radians(deg)
        return 0.36 + math.cos(a) * r, 0.60 + b - math.sin(a) * r

    def feed(c):
        deg, phase = FEED_POSES[i]
        if idle:
            phase = 0
        c.poly([(0.40, 0.66 + b), (0.54, 0.66 + b), (0.52, 0.80 + b), (0.42, 0.80 + b)], steel)  # the pail at the hip
        c.poly([(0.47, 0.66 + b), (0.54, 0.66 + b), (0.52, 0.80 + b), (0.47, 0.80 + b)], shade(steel, 0.75))
        c.rect(0.41, 0.645 + b, 0.53, 0.675 + b, hexc(GRAIN[0]))
        c.line([(0.40, 0.67 + b), (0.47, 0.58 + b), (0.54, 0.67 + b)], shade(steel, 0.6), 0.015)
        hx, hy = polar(deg, 0.22)
        arm_to(c, hx, hy)
        arms.hand(c, hx, hy, skin, cloth)
        if phase == 0 and deg > -40 and not idle:  # a handful of grain in the fist
            c.circle(hx + 0.02, hy - 0.03, 0.025, hexc(GRAIN[0]))
            c.circle(hx - 0.01, hy - 0.035, 0.018, hexc(GRAIN[2]))
        if phase >= 1:  # the grain arcs out and lands at the animal's feet
            t = {1: 0.25, 2: 0.6, 3: 1.0}[phase]
            for k in range(9):
                spread = (k - 4) * 0.025
                if phase < 3:
                    x = hx + (0.12 + spread) * t + spread * 0.6
                    y = hy - 0.16 * math.sin(math.pi * t) + (0.90 - hy) * t * t + abs(spread) * 0.8
                else:
                    x, y = 0.50 + k * 0.04, 0.92 - (k % 2) * 0.02
                c.rect(x, y, x + 0.035, y + 0.035, hexc(GRAIN[k % 3]))

    def play(c):
        deg, heart = PLAY_POSES[i]
        if idle:
            heart = 0
        hx, hy = polar(deg * 0.5, 0.15)
        arm_to(c, hx, hy)
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = hx + ca * 0.30, hy - sa * 0.30
        c.line([(hx - ca * 0.03, hy + sa * 0.03), (tx, ty)], wood, 0.025)
        c.line([(hx + ca * 0.02, hy - sa * 0.02), (hx + ca * 0.06, hy - sa * 0.06)], steel, 0.04)  # ferrule
        fx, fy = tx + 0.06, ty + 0.14  # the string hangs; the feather dangles at its end
        c.line([(tx, ty), (fx, fy)], hexc("#e8e0d0"), 0.01)
        c.poly([(fx, fy), (fx + 0.07, fy + 0.02), (fx + 0.09, fy + 0.07), (fx + 0.02, fy + 0.04)], hexc("#d04848"))
        c.line([(fx, fy), (fx + 0.09, fy + 0.07)], hexc("#f0e0b0"), 0.012)
        arms.hand(c, hx, hy, skin, cloth)
        if heart:
            y = 0.30 - (heart - 1) * 0.08
            col = hexc("#ff6b8a") if heart == 1 else (255, 107, 138, 170)
            cx = 0.84
            c.circle(cx - 0.03, y, 0.035, col)
            c.circle(cx + 0.03, y, 0.035, col)
            c.poly([(cx - 0.065, y + 0.01), (cx + 0.065, y + 0.01), (cx, y + 0.08)], col)

    def groom(c):
        reach, fx = GROOM_POSES[i]
        if idle:
            reach, fx = 0.16, 0
        hx, hy = 0.36 + reach, 0.70 + b
        arm_to(c, hx, hy - 0.03 if arms.floats(cloth) else hy)
        c.rect(hx - 0.02, hy - 0.05, hx + 0.12, hy - 0.01, wood)  # brush back
        c.rect(hx - 0.02, hy - 0.05, hx + 0.12, hy - 0.035, shade(wood, 1.3))
        c.rect(hx + 0.03, hy - 0.05, hx + 0.05, hy - 0.01, steel)  # band
        for k in range(5):  # bristles
            bx = hx - 0.01 + k * 0.028
            c.line([(bx, hy - 0.01), (bx, hy + 0.03)], hexc("#e8d8a8"), 0.012)
        arms.hand(c, hx, hy - 0.03, skin, cloth)
        if fx:
            cols = [hexc("#f4ecdc"), hexc("#d8c8a8")]
            d = 1 if fx == 1 else 1.6
            for k, (dx, dy) in enumerate(((0.02, -0.12), (0.10, -0.16), (0.16, -0.08), (0.06, -0.20))):
                c.circle(hx + dx * d, hy + dy * d, 0.018, cols[k % 2] if fx == 1 else (240, 230, 210, 150))
            sx, sy = 0.97, 0.56 - (fx - 1) * 0.05
            g = hexc("#fff4a0")
            c.line([(sx - 0.05, sy), (sx + 0.05, sy)], g, 0.015)
            c.line([(sx, sy - 0.05), (sx, sy + 0.05)], g, 0.015)

    arm = {"feed": feed, "play": play, "groom": groom}[verb]

    def draw(c):
        body(c)
        arm(c)
    return draw
