"""Foraging's work-scene pose (anim.py player_clips, verb "forage"; mockups/forage-rework): the forager kneels at the
plant with a wicker basket on their back. Same 7 frames as every worker verb: ready (the hand over the shoulder, the
last pick dropping into the basket), forward, reaching in, hooked among the stems, gripping, the cut (impact: a yank
back, the pick in the fist), the toss over the shoulder (recover). Idle: kneeling, hand on the knee.
The sickle is the tool tier. The worker is drawn in front of the plant (WorkScene.WorkerInFront) so the hand shows on it.
The basket is drawn empty: what's been picked is an overlay (basket(), Anim/forage_basket_<n>) WorkScene fills over a
session. Outfits keep their body and head (anim.player_pose draws them, lowered by KNEEL px)."""
import math

from artgen import hexc, shade
from art import wardrobe

KNEEL = 4  # px the kneeling body sits lower than standing
# Hand (x, y) and sickle angle (deg, 0 = forward) per frame, in the standing frame's coordinates (KNEEL is added).
HAND = [(0.24, 0.55, 190), (0.46, 0.64, 10), (0.56, 0.72, -10), (0.63, 0.78, -25), (0.60, 0.76, -40), (0.50, 0.64, 40), (0.33, 0.55, 160)]
CARRY = (5, 6)  # the pick in the fist
DROP = (0,)     # the pick dropping into the basket
IDLE_HAND = (0.44, 0.80, -60)
WICKER, WICKER_D, STRAP, WOOD = hexc("#b08850"), hexc("#7a5a32"), hexc("#5a3b1f"), hexc("#7a5130")
LEAF, BUD = hexc("#6a9a3a"), hexc("#e8d070")  # what's picked, the same for every plant
LEVELS = 4  # basket overlays: Anim/forage_basket_1..4


def _basket_back(c, k):
    c.poly([(0.05, 0.52 + k), (0.21, 0.50 + k), (0.20, 0.80 + k), (0.08, 0.81 + k)], WICKER)
    for y in (0.58, 0.66, 0.74):
        c.line([(0.06, y + k), (0.20, y - 0.01 + k)], WICKER_D, 0.015)
    c.line([(0.12, 0.52 + k), (0.13, 0.80 + k)], WICKER_D, 0.012)
    _rim(c, k)


def _rim(c, k):
    c.line([(0.04, 0.52 + k), (0.22, 0.495 + k)], shade(WICKER, 1.2), 0.025)


def _pick(c, x, y):
    c.line([(x, y + 0.02), (x + 0.01, y - 0.03)], LEAF, 0.02)
    c.circle(x - 0.015, y - 0.015, 0.02, shade(LEAF, 1.2))
    c.circle(x + 0.02, y - 0.03, 0.018, BUD)


def basket(level):
    """The basket's contents at a fill level (1..LEVELS), with the rim over them, alone on a 48 px frame."""
    k = KNEEL / 48

    def draw(c):
        for i in range(level * 2):
            x = 0.07 + (i % 4) * 0.035
            y = 0.505 + k - (i // 4) * 0.025
            c.circle(x, y, 0.022, shade(LEAF, 0.85 + 0.25 * (i % 2)))
            if i % 3 == 1:
                c.circle(x + 0.01, y - 0.015, 0.014, BUD)
        _rim(c, k)
    return draw


def knee(c, who, cloth, b):
    """The kneeling worker's front leg (farm chores kneel too, chore_poses.py). b: the bob, as a part of the frame."""
    k, lg = KNEEL / 48, hexc("#4a3423")
    if who == "player" and wardrobe.circuit():
        lg = wardrobe.SUIT
    elif who == "player" and wardrobe.robed():
        lg = cloth
    c.line([(0.37, 0.83 + k + b), (0.49, 0.80 + k)], lg, 0.08)  # the front knee up, shin down to the foot
    c.line([(0.49, 0.80 + k), (0.49, 0.94)], lg, 0.075)
    c.rect(0.46, 0.92, 0.56, 0.96, shade(lg, 0.6))


def pose(player_pose, i, bob=0, who="player", metal=None, idle=False, steel=None, look=None):
    """Frame i of the forage clip (idle: the resting pose at this bob)."""
    body = player_pose(0, bob + KNEEL, who, metal, "forage", arm=False)
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    k, b = KNEEL / 48, bob / 48

    def draw(c):
        _basket_back(c, k)  # the basket stays put; the body breathes over it
        body(c)
        knee(c, who, cloth, b)
        c.line([(0.24, 0.58 + k + b), (0.17, 0.66 + k)], STRAP, 0.03)  # the strap over the shoulder
        hx, hy, deg = IDLE_HAND if idle else HAND[i]
        hy += k + b
        if not idle and i in DROP:
            _pick(c, 0.14, 0.47 + k)
        sx, sy = 0.36, 0.60 + k + b
        c.line([(sx, sy), (hx, hy)], skin, 0.06)
        c.line([(sx, sy), (sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45)], wardrobe.sleeve(cloth) if who == "player" else cloth, 0.07)
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        px, py = sa, ca
        gx, gy = hx + ca * 0.07, hy - sa * 0.07
        c.line([(hx - ca * 0.02, hy + sa * 0.02), (gx, gy)], WOOD, 0.045)
        tx, ty = gx + ca * 0.13, gy - sa * 0.13
        pts = [(gx, gy), (gx + ca * 0.08 - px * 0.03, gy - sa * 0.08 - py * 0.03), (tx, ty), (tx + px * 0.07, ty + py * 0.07)]
        c.line(pts, shade(steel, 0.7), 0.04)
        c.line(pts, steel, 0.022)
        c.circle(hx, hy, 0.032, skin)
        if not idle and i in CARRY:
            _pick(c, hx, hy - 0.03)
    return draw
