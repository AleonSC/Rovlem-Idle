"""The player's (and helpers') arms, shared by every pose: a sleeve, a cuff and a hand from the shoulder down, with a
dark edge where the arm crosses the body, so it reads as an arm and not as a loose bit of skin (mockups/character-rework).

What the arm wears follows the outfit being drawn (wardrobe.CURRENT): gauntlets on the knight, gloves on circuit armour,
bone hands in gravecloth. Colours are (base, f) pairs shaded once, f 0.50-1.00, so the customizer (PlayerLook.cs)
recolours every pixel: never shade a shade, and never go under 0.50.
"""
import math

from . import wardrobe
from .core import Canvas, hexc, shade

W = 0.065                # side view: sleeve width (3 px of 48)
FRONT_W = 0.095          # portrait: 3 px of 32
REST = (0.30, 0.595)     # side view: an arm at rest hangs from the middle of the chest
UPPER, FORE = 0.095, 0.085
LEATHER, CORD, BONE = hexc("#5a3b1f"), hexc("#d9c79a"), hexc("#cfd6c4")


def kit(skin, cloth):
    """(sleeve, cuff, hand, share of the arm the sleeve covers); each colour a (base, f) pair."""
    own = (skin, 1.0)
    hat = wardrobe.HAT
    return {
        "knight": ((hat, 0.9), (hat, 0.6), (hat, 0.75), 0.70),  # plate and gauntlet
        "pirate": ((cloth, 1.0), (wardrobe.GOLD, 1.0), own, 0.72),
        "ranger": ((cloth, 1.0), (LEATHER, 1.0), own, 0.62),  # bracer
        "bandit": ((cloth, 1.0), (wardrobe.MASK, 1.0), own, 0.62),  # wrapped wrist
        "robe": ((cloth, 1.0), (CORD, 1.0), own, 0.78),
        "wizard": ((cloth, 1.0), (CORD, 1.0), own, 0.78),
        "gravecloth": ((cloth, 1.0), (cloth, 0.6), (BONE, 1.0), 0.78),
        "circuit": ((wardrobe.SUIT, 1.0), (wardrobe.GLOW, 1.0), (wardrobe.SUIT2, 1.0), 0.70),
        "sentinel": ((wardrobe.PLATE, 1.0), (wardrobe.GLOW, 1.0), (wardrobe.SUIT2, 1.0), 0.70),
    }.get(wardrobe.current(), ((cloth, 1.0), (cloth, 0.6), own, 0.70))


def tone(pair, k=1.0):
    """A (base, f) pair darkened by k. The glow is one exact colour (its halo and recolour need it)."""
    base, f = pair
    return base if base == wardrobe.GLOW else shade(base, max(0.5, round(f * k, 2)))


def cut(pts, t):
    """The polyline up to share t of its length."""
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left, out = t * sum(segs), [pts[0]]
    for a, b, s in zip(pts, pts[1:], segs):
        if left <= s:
            u = left / max(s, 1e-6)
            return out + [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)]
        left -= s
        out.append(b)
    return out


def _edge(c, pts, width, col):
    """Darken the body's pixels round the limb; nothing off the body (render's outline does that)."""
    limb = Canvas(c.n)
    limb.line(pts, (255,) * 4, width)
    limb.circle(pts[0][0], pts[0][1], width * 0.5, (255,) * 4)
    px, mx, n = c.img.load(), limb.img.load(), c.n
    for y in range(n):
        for x in range(n):
            if mx[x, y][3] or px[x, y][3] < 255:
                continue
            if any(0 <= x + dx < n and y + dy < n and mx[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1))):
                px[x, y] = col


def arm(c, pts, skin, cloth, width=W, far=False):
    """An arm along pts (shoulder, maybe an elbow, hand). far: the arm behind the body, darker (draw it first)."""
    sleeve, cuff, _, share = kit(skin, cloth)
    k = 0.7 if far else 1.0
    if not far:
        _edge(c, pts, width, tone(sleeve, 0.5))
    upto = cut(pts, share)
    c.line([upto[-1], pts[-1]], hand_colour(skin, cloth, far), width * 0.8)
    c.line(upto, tone(sleeve, k), width)
    c.line([cut(pts, share - 0.10)[-1], upto[-1]], tone(cuff, k), width)
    hand(c, pts[-1][0], pts[-1][1], skin, cloth, far, width)


def hand_colour(skin, cloth, far=False):
    return tone(kit(skin, cloth)[2], 0.7 if far else 1.0)


def hand(c, x, y, skin, cloth, far=False, width=W):
    """The hand alone, to close over a tool drawn on top of the arm."""
    c.circle(x, y, width * 0.46, hand_colour(skin, cloth, far))


def rest_points(b=0.0, swing=0.0):
    """An empty-handed arm: shoulder, elbow, the hand just under the belt. swing: the walk, radians forward."""
    sx, sy = REST[0], REST[1] + b
    up, fore = -0.10 + swing, 0.16 + swing * 1.35
    ex, ey = sx + math.sin(up) * UPPER, sy + math.cos(up) * UPPER
    return [(sx, sy), (ex, ey), (ex + math.sin(fore) * FORE, ey + math.cos(fore) * FORE)]


# ---- the portrait (basics.player, front view)

# Where the hand holds each look weapon (wardrobe.front_weapon draws them).
GRIP = {"sword": (0.795, 0.815), "axe": (0.80, 0.70), "spear": (0.80, 0.66), "staff": (0.80, 0.66), "blade": (0.80, 0.79),
        "bow": (0.88, 0.60)}


def front_rest(c, skin, cloth):
    """The arms hanging at the sides, before the weapon: the off arm (behind the shield with the sword) and, with no
    weapon, the other one."""
    w = wardrobe.WEAPON[0]
    if w != "sword":
        arm(c, [(0.335, 0.535), (0.275, 0.64), (0.265, 0.735)], skin, cloth, FRONT_W)
    if w == "none":
        arm(c, [(0.665, 0.535), (0.725, 0.64), (0.735, 0.735)], skin, cloth, FRONT_W)


def front_reach(c, skin, cloth):
    """The weapon arm, before the weapon: the weapon lies over the sleeve."""
    at = GRIP.get(wardrobe.WEAPON[0])
    if at:
        arm(c, [(0.665, 0.535), (0.72, 0.65), at], skin, cloth, FRONT_W)


def front_grip(c, skin, cloth):
    """Only the hand, closed over the weapon's grip (under a sword's guard, so the guard and blade stay in front)."""
    at = GRIP.get(wardrobe.WEAPON[0])
    if at:
        hand(c, at[0], at[1], skin, cloth, width=FRONT_W)
