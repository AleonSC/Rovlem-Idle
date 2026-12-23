"""Hands, shared by every pose.

Nobody has arms: the player, the hired workers and the foreman have big floating hands (a fist round a tool, an open hand
when empty; mockups/floating-hands), the player's in the outfit's gloves, the crew's bare. A pose gives arm() the
shoulder and where the hand is, so the hand points the way an arm would.

Every colour is one shade of a base, f 0.50-1.00, so the customizer (PlayerLook.cs) recolours it: never shade a shade.
"""
import math

from . import wardrobe
from .core import OUTLINE, Canvas, hexc, shade

REST = (0.30, 0.595)     # side view: a hand at rest hangs as if from the middle of the chest
UPPER, FORE = 0.095, 0.085
LEATHER, GREY, CORD, BONE = hexc("#8a5a32"), hexc("#666d78"), hexc("#d9c79a"), hexc("#cfd6c4")


def tone(pair, k=1.0):
    """A (base, f) pair darkened by k. The glow is one exact colour (its halo and recolour need it)."""
    base, f = pair
    return base if base == wardrobe.GLOW else shade(base, max(0.5, round(f * k, 2)))


# ---- the hands

# Pointing right: C the glove's rim, H the hand, h between the fingers. Per frame size: (fist, open hand).
STAMPS = {48: ((".HHH.", "CHHHH", "CHHhh", "CHHHH", ".HHhh"), ("..HH..", "CHHHHH", "CHHHhh", "CHHHHH", ".HHHh.")),
          32: (("CHHH", "CHhh", "CHHH", ".Hhh"), (".HH..", "CHHHH", "CHHhh", "CHHH."))}
RIGHT, DOWN = (1.0, 0.0), (0.0, 1.0)


def glove(skin):
    """(hand, rim) of the current outfit (the crew is drawn with none, so bare), each a (base, f) pair."""
    if wardrobe.WORK_GLOVES[0]:
        return tuple((c, 1.0) for c in wardrobe.WORK_GLOVES[0])
    m = wardrobe.mastery()
    if m:
        return (m.hand, 1.0), (m.rim, 1.0)
    own, hat, plate, glow = (skin, 1.0), wardrobe.HAT, wardrobe.PLATE, (wardrobe.GLOW, 1.0)
    return {
        "ranger": ((LEATHER, 1.0), (LEATHER, 0.6)),
        "bandit": ((GREY, 1.0), (GREY, 0.6)),
        "pirate": (own, (wardrobe.GOLD, 1.0)),
        "knight": ((hat, 0.85), (hat, 0.55)),
        "robe": (own, (CORD, 1.0)),
        "wizard": (own, (CORD, 1.0)),
        "bounty_hunter": ((LEATHER, 1.0), (LEATHER, 0.6)),
        "gravecloth": ((BONE, 1.0), (BONE, 1.0)),
        "circuit": ((plate, 0.8), glow),
        "sentinel": ((plate, 1.0), glow),
    }.get(wardrobe.current(), (own, own))


def _turned(rows, dx, dy, mirror):
    """The stamp's pixels {(x, y): letter} about its middle, turned to the nearest quarter."""
    out = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            u, v = x - (len(row) - 1) / 2, y - (len(rows) - 1) / 2
            if mirror:
                v = -v
            if abs(dx) >= abs(dy):
                p = (u, v) if dx >= 0 else (-u, v)
            else:
                p = (v, u) if dy >= 0 else (v, -u)
            out[math.floor(p[0] + 0.5), math.floor(p[1] + 0.5)] = ch
    return out


def hand_pixels(px, py, skin, size=48, way=RIGHT, spread=False, far=False, mirror=False, gloves=None):
    """{(x, y): colour} of the hand about pixel (px, py). way: where it points; spread: an open hand; gloves: a pair as
    glove() gives, for someone not in an outfit."""
    own, rim = gloves or glove(skin)
    k = 0.75 if far else 1.0
    col = {"H": tone(own, k), "h": tone(own, 0.7 * k), "C": tone(rim, k)}
    cells = _turned(STAMPS[32 if size == 32 else 48][1 if spread else 0], way[0], way[1], mirror)
    return {(px + i, py + j): col[ch] for (i, j), ch in cells.items()}


def _stamp(c, x, y, skin, way, spread=False, far=False, edge=True, mirror=False, gloves=None):
    """The hand at (x, y); edge: outlined where it lies over something drawn (render outlines the rest)."""
    cells = {q: col for q, col in hand_pixels(int(x * c.n), int(y * c.n), skin, c.n, way, spread, far, mirror, gloves).items()
             if 0 <= q[0] < c.n and 0 <= q[1] < c.n}
    px = c.img.load()
    if edge and not far:
        for i, j in cells:
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in cells and 0 <= q[0] < c.n and 0 <= q[1] < c.n and px[q][3] == 255:
                    px[q] = OUTLINE
    for q, col in cells.items():
        px[q] = col


def nearer(body, px):
    """The body moved px towards the work, so the floating hands stay by it."""
    def draw(c):
        t = Canvas(c.n)
        body(t)
        c.img.alpha_composite(t.img, (px, 0))
        if t.feet:
            c.stand(t.feet[0] + px, t.feet[1])
    return draw


def arm(c, pts, skin, far=False, spread=False):
    """The hand at the end of pts (shoulder, maybe an elbow, hand), pointing the arm's way.
    far: the hand behind the body, darker (draw it first). spread: an open hand."""
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    c.hand_way = dict(getattr(c, "hand_way", {}), **{str(far): (bx - ax, by - ay)})  # hand() keeps it
    _stamp(c, bx, by, skin, c.hand_way[str(far)], spread, far)


def hand(c, x, y, skin, far=False):
    """The hand alone, to close over a tool drawn on top of it."""
    _stamp(c, x, y, skin, getattr(c, "hand_way", {}).get(str(far), RIGHT), far=far, edge=False)


# ---- the player standing empty-handed

def side_rest(c, skin, b=0.0, swing=0.0):
    """Both hands open at the hips, side view. swing: the walk, radians forward (the far hand swings the other way)."""
    up, fore = -0.10 + swing, 0.16 + swing * 1.35
    x = REST[0] + math.sin(up) * UPPER + math.sin(fore) * FORE
    y = REST[1] + b + math.cos(up) * UPPER + math.cos(fore) * FORE - 0.02
    step = (x - 0.32) * 0.5
    _stamp(c, 0.14 - step, y, skin, DOWN, True, far=True)
    _stamp(c, 0.47 + step, y, skin, DOWN, True)


def front_rest(c, skin):
    """The portrait's hands at the sides, before the weapon: the off hand (behind the shield with the sword) and, with no
    weapon, the other one."""
    w = wardrobe.WEAPON[0]
    if w != "sword":
        _stamp(c, 0.205, 0.715, skin, DOWN, w == "none")
    if w == "none":
        _stamp(c, 0.795, 0.715, skin, DOWN, True, mirror=True)


def front_grip(c, at, skin):
    """The portrait's weapon hand, closed over the grip at pixel at."""
    _stamp(c, (at[0] + 0.5) / c.n, (at[1] + 0.5) / c.n, skin, RIGHT, mirror=True)


def townsfolk_rest(c, gloves):
    """A townsperson's empty hand (townsfolk.py), open where the player's portrait has it."""
    _stamp(c, 0.205, 0.715, None, DOWN, True, gloves=gloves)


def townsfolk_grip(c, at, gloves):
    """Their other hand, closed over what they hold at pixel at."""
    _stamp(c, (at[0] + 0.5) / c.n, (at[1] + 0.5) / c.n, None, RIGHT, mirror=True, gloves=gloves)
