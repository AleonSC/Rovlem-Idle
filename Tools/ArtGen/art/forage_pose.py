"""Foraging's work-scene pose (anim.py player_clips, verb "forage"; mockups/forage-rework): the forager kneels at the
plant with a wicker basket on their back. Same 7 frames as every worker verb: ready (the hand over the shoulder, the
last pick let go into the basket), forward, reaching in, hooked among the stems, gripping, the cut (impact: a yank
back), the toss over the shoulder (recover). Idle: kneeling, hand on the knee.
The sickle is the tool tier. The worker is drawn in front of the plant (WorkScene.WorkerInFront) so the hand shows on it.
The fist and the basket are drawn empty: what's picked is the real item, in its own clips (art/forage_plants.py). Outfits keep their body and head (anim.player_pose draws them, lowered by KNEEL px)."""
import math

from artgen import hexc, shade
from art import arms, wardrobe

KNEEL = 4  # px the kneeling body sits lower than standing
# Hand (x, y) and sickle angle (deg, 0 = forward) per frame, in the standing frame's coordinates (KNEEL is added).
HAND = [(0.24, 0.55, 190), (0.46, 0.64, 10), (0.56, 0.72, -10), (0.63, 0.78, -25), (0.60, 0.76, -40), (0.50, 0.64, 40), (0.33, 0.55, 160)]
IDLE_HAND = (0.45, 0.73, 8)  # on the knee, the sickle held level above the ground (anim.check_rest)
WICKER, WICKER_D, STRAP, WOOD = hexc("#b08850"), hexc("#7a5a32"), hexc("#5a3b1f"), hexc("#7a5130")


def _basket_back(c, k):
    c.poly([(0.05, 0.52 + k), (0.21, 0.50 + k), (0.20, 0.80 + k), (0.08, 0.81 + k)], WICKER)
    for y in (0.58, 0.66, 0.74):
        c.line([(0.06, y + k), (0.20, y - 0.01 + k)], WICKER_D, 0.015)
    c.line([(0.12, 0.52 + k), (0.13, 0.80 + k)], WICKER_D, 0.012)
    _rim(c, k)


def _rim(c, k):
    c.line([(0.04, 0.52 + k), (0.22, 0.495 + k)], shade(WICKER, 1.2), 0.025)


def knee(c, who, cloth, b):
    """The kneeling worker's front leg (farm chores kneel too, chore_poses.py). b: the bob, as a part of the frame."""
    k, lg = KNEEL / 48, hexc("#4a3423")
    if who == "player" and wardrobe.circuit():
        lg = wardrobe.SUIT
    elif who == "player" and wardrobe.mastery():
        lg = wardrobe.mastery().skirt()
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
        sx, sy = 0.36, 0.60 + k + b
        arms.arm(c, [(sx, sy), (hx, hy)], skin)
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        px, py = sa, ca
        gx, gy = hx + ca * 0.07, hy - sa * 0.07
        c.line([(hx - ca * 0.02, hy + sa * 0.02), (gx, gy)], WOOD, 0.045)
        tx, ty = gx + ca * 0.13, gy - sa * 0.13
        pts = [(gx, gy), (gx + ca * 0.08 - px * 0.03, gy - sa * 0.08 - py * 0.03), (tx, ty), (tx + px * 0.07, ty + py * 0.07)]
        c.line(pts, shade(steel, 0.7), 0.04)
        c.line(pts, steel, 0.022)
        arms.hand(c, hx, hy, skin)
    return draw
