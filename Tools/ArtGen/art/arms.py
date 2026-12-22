"""Hands and arms, shared by every pose.

The player has no arms: big floating hands (a fist round a tool, an open hand when empty; mockups/floating-hands), in the
outfit's gloves. The workers (LOOKS in anim.py, never in the player's tunic colour) keep arms: a sleeve, a cuff and a
hand, with a dark edge where the arm crosses the body. A pose calls arm() and hand() the same way for both.

Every colour is one shade of a base, f 0.50-1.00, so the customizer (PlayerLook.cs) recolours it: never shade a shade.
"""
import math

from . import wardrobe
from .core import OUTLINE, Canvas, hexc, shade

W = 0.065                # side view: sleeve width (3 px of 48)
REST = (0.30, 0.595)     # side view: an arm at rest hangs from the middle of the chest
UPPER, FORE = 0.095, 0.085
LEATHER, GREY, CORD, BONE = hexc("#8a5a32"), hexc("#666d78"), hexc("#d9c79a"), hexc("#cfd6c4")


def floats(cloth):
    """Whether this is the player (floating hands), by the tunic colour the player's art is drawn in."""
    return cloth == wardrobe.CLOTH


def tone(pair, k=1.0):
    """A (base, f) pair darkened by k. The glow is one exact colour (its halo and recolour need it)."""
    base, f = pair
    return base if base == wardrobe.GLOW else shade(base, max(0.5, round(f * k, 2)))


# ---- the player's hands

# Pointing right: C the glove's rim, H the hand, h between the fingers. Per frame size: (fist, open hand).
STAMPS = {48: ((".HHH.", "CHHHH", "CHHhh", "CHHHH", ".HHhh"), ("..HH..", "CHHHHH", "CHHHhh", "CHHHHH", ".HHHh.")),
          32: (("CHHH", "CHhh", "CHHH", ".Hhh"), (".HH..", "CHHHH", "CHHhh", "CHHH."))}
RIGHT, DOWN = (1.0, 0.0), (0.0, 1.0)


def glove(skin):
    """(hand, rim) of the current outfit, each a (base, f) pair."""
    own, hat, plate, glow = (skin, 1.0), wardrobe.HAT, wardrobe.PLATE, (wardrobe.GLOW, 1.0)
    return {
        "ranger": ((LEATHER, 1.0), (LEATHER, 0.6)),
        "bandit": ((GREY, 1.0), (GREY, 0.6)),
        "pirate": (own, (wardrobe.GOLD, 1.0)),
        "knight": ((hat, 0.85), (hat, 0.55)),
        "robe": (own, (CORD, 1.0)),
        "wizard": (own, (CORD, 1.0)),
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


def hand_pixels(px, py, skin, size=48, way=RIGHT, spread=False, far=False, mirror=False):
    """{(x, y): colour} of the player's hand about pixel (px, py). way: where it points; spread: an open hand."""
    own, rim = glove(skin)
    k = 0.75 if far else 1.0
    col = {"H": tone(own, k), "h": tone(own, 0.7 * k), "C": tone(rim, k)}
    cells = _turned(STAMPS[32 if size == 32 else 48][1 if spread else 0], way[0], way[1], mirror)
    return {(px + i, py + j): col[ch] for (i, j), ch in cells.items()}


def _stamp(c, x, y, skin, way, spread=False, far=False, edge=True, mirror=False):
    """The player's hand at (x, y); edge: outlined where it lies over something drawn (render outlines the rest)."""
    cells = {q: col for q, col in hand_pixels(int(x * c.n), int(y * c.n), skin, c.n, way, spread, far, mirror).items()
             if 0 <= q[0] < c.n and 0 <= q[1] < c.n}
    px = c.img.load()
    if edge and not far:
        for i, j in cells:
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in cells and 0 <= q[0] < c.n and 0 <= q[1] < c.n and px[q][3] == 255:
                    px[q] = OUTLINE
    for q, col in cells.items():
        px[q] = col


def nearer(body, cloth, px):
    """The body moved px towards the work, so the player's floating hands stay by it (workers' arms reach)."""
    if not floats(cloth):
        return body

    def draw(c):
        t = Canvas(c.n)
        body(t)
        c.img.alpha_composite(t.img, (px, 0))
    return draw


# ---- both

def arm(c, pts, skin, cloth, width=W, far=False, spread=False):
    """An arm along pts (shoulder, maybe an elbow, hand); the player's is only the hand, pointing the arm's way.
    far: the arm behind the body, darker (draw it first). spread: the player's hand is open."""
    if floats(cloth):
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        c.hand_way = dict(getattr(c, "hand_way", {}), **{str(far): (bx - ax, by - ay)})  # hand() keeps it
        _stamp(c, bx, by, skin, c.hand_way[str(far)], spread, far)
        return
    sleeve, cuff, share = (cloth, 1.0), (cloth, 0.6), 0.70
    k = 0.7 if far else 1.0
    if not far:
        _edge(c, pts, width, tone(sleeve, 0.5))
    upto = cut(pts, share)
    c.line([upto[-1], pts[-1]], tone((skin, 1.0), k), width * 0.8)
    c.line(upto, tone(sleeve, k), width)
    c.line([cut(pts, share - 0.10)[-1], upto[-1]], tone(cuff, k), width)
    hand(c, pts[-1][0], pts[-1][1], skin, cloth, far, width)


def hand(c, x, y, skin, cloth, far=False, width=W):
    """The hand alone, to close over a tool drawn on top of the arm."""
    if floats(cloth):
        _stamp(c, x, y, skin, getattr(c, "hand_way", {}).get(str(far), RIGHT), far=far, edge=False)
        return
    c.circle(x, y, width * 0.46, tone((skin, 1.0), 0.7 if far else 1.0))


# ---- the workers' arms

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
