"""Hands mockup: drawn hands (a gripping fist, an open hand) on (a) the arms the game has and (b) floating hands with
short wrists that carry the outfit's cuff, bracer or gauntlet. Swaps art/arms.py at run time; changes nothing there.
Run: python3 mockups/floating-hands/proposed.py   (writes PNGs next to this file)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
import artgen  # noqa: E402
from art import arms, wardrobe as w  # noqa: E402
from art.core import OUTLINE, STYLES, Canvas, font, hexc, render  # noqa: E402

# Pointing right, the wrist on the left; H the hand, h the lines between fingers. Turned to the way the arm points.
FIST = ("HHHH",
        "HHhh",
        "HHHH",
        ".Hhh")
OPEN = (".H...",
        "HHHHH",
        "HHHhh",
        "HHHH.")
# The portrait's pixels are bigger, so its hands are a pixel smaller.
FIST_S = ("HHH",
          "Hhh",
          "HHH",
          ".hh")
OPEN_S = ("H...",
          "HHHH",
          "HHhh",
          "HHH.")
OPENED = [False]  # the pose shows an open hand (empty-handed, stealing)
LAST = [(1.0, 0.0)]  # the way the last arm pointed, for hand() closing over a tool
ARM, HAND = arms.arm, arms.hand
SPREAD = 0.05  # portrait: idle hands hang a little further out than an arm's would


def turned(rows, dx, dy, mirror):
    """The stamp's pixels {(x, y): letter} about its middle, turned to the nearest quarter."""
    hgt, wid = len(rows), max(map(len, rows))
    out = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            u, v = x - (wid - 1) / 2, y - (hgt - 1) / 2
            if mirror:
                v = -v
            if abs(dx) >= abs(dy):
                p = (u, v) if dx >= 0 else (-u, v)
            else:
                p = (v, u) if dy >= 0 else (v, -u)
            out[math.floor(p[0] + 0.5), math.floor(p[1] + 0.5)] = ch
    return out


def edge(c, cells, col=OUTLINE):
    """The outline round cells, only where they lie over something already drawn (render outlines the rest)."""
    px, n = c.img.load(), c.n
    for x, y in cells:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + i, y + j)
            if q not in cells and 0 <= q[0] < n and 0 <= q[1] < n and px[q][3] == 255:
                px[q] = col


def stamp(c, x, y, skin, cloth, far=False, outline=False, mirror=False):
    pair = arms.kit(skin, cloth)[2]
    k = 0.7 if far else 1.0
    col = {"H": arms.tone(pair, k), "h": arms.tone(pair, 0.72 * k)}
    cx, cy, n = int(x * c.n), int(y * c.n), c.n
    shape = (OPEN_S if OPENED[0] else FIST_S) if n == 32 else (OPEN if OPENED[0] else FIST)
    cells = {(cx + i, cy + j): ch for (i, j), ch in turned(shape, *LAST[0], mirror).items()}
    if outline:
        edge(c, cells)
    px = c.img.load()
    for (i, j), ch in cells.items():
        if 0 <= i < n and 0 <= j < n:
            px[i, j] = col[ch]


def way(pts):
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    d = math.hypot(bx - ax, by - ay) or 1
    return (bx - ax) / d, (by - ay) / d


def new_hand(c, x, y, skin, cloth, far=False, width=arms.W):
    stamp(c, x, y, skin, cloth, far, mirror=width == arms.FRONT_W and x > 0.5)


def arm_drawn_hand(c, pts, skin, cloth, width=arms.W, far=False):
    """(a) the game's arm, the new hand at its end."""
    LAST[0] = way(pts)
    ARM(c, pts, skin, cloth, width, far)
    x, y = pts[-1]
    if OPENED[0]:  # clear of the cuff
        x, y = x + LAST[0][0] * 1.5 / c.n, y + LAST[0][1] * 1.5 / c.n
    front = width == arms.FRONT_W
    stamp(c, x, y, skin, cloth, far, outline=not far and not (front and OPENED[0]), mirror=front and x > 0.5)


def wrist_hand(c, pts, skin, cloth, width=arms.W, far=False):
    """(b) no arm: a short wrist in the outfit's sleeve and cuff, then the hand."""
    x, y = pts[-1]
    front = width == arms.FRONT_W
    dx, dy = way(pts)
    if front and (w.WEAPON[0] == "none" or x < 0.5):
        x, dx, dy = x + (SPREAD if x > 0.5 else -SPREAD), 0.0, 1.0  # hanging straight down
    LAST[0] = (dx, dy)
    sleeve, cuff, _, _ = arms.kit(skin, cloth)
    n, k = c.n, 0.7 if far else 1.0
    at = lambda px: (x - dx * px / n, y - dy * px / n)  # noqa: E731  px back up the wrist from the hand's middle
    flare = w.current() in ("knight", "sentinel", "pirate")  # gauntlets and coat cuffs are wider than the wrist
    base = 3 if front else 4
    back, mid, end = (4.5, 3.5, 2) if front else (5.5, 4, 2)
    m = Canvas(n)
    m.line([at(back), at(end)], (255,) * 4, (base + flare) / n)
    mx = m.img.load()
    if not far:
        edge(c, {(i, j) for i in range(n) for j in range(n) if mx[i, j][3]}, arms.tone(sleeve, 0.5))
    c.line([at(back), at(end)], arms.tone(sleeve, k), base / n)
    c.line([at(mid), at(end)], arms.tone(cuff, k), (base + flare) / n)
    stamp(c, x, y, skin, cloth, far, outline=not far, mirror=front and x > 0.5)


def portrait(o, k):
    w.CURRENT[0], w.WEAPON[0], OPENED[0] = o, k, k == "none"
    im = render(artgen.SUBJECTS["player"][1], STYLES["pixel"])
    w.CURRENT[0], w.WEAPON[0], OPENED[0] = "adventurer", "sword", False
    return im


def side(o, what, i=0):
    w.CURRENT[0], OPENED[0] = o, what in ("none", "steal", "walk")
    if what == "walk":
        im = anim.walk_clips()["player_walk"][i]
    elif what in w.WEAPONS:
        im = anim.render48(anim.look_pose(what, 0))
    else:
        im = anim.player_clips("player", None, what)[what][i]
    w.CURRENT[0], OPENED[0] = "adventurer", False
    return im


MODES = (("arms now", ARM, HAND), ("arms, new hands", arm_drawn_hand, new_hand), ("floating, wrists", wrist_hand, new_hand))


def sheet(out, shots, per_row):
    """shots: (label, draw). One band per per_row shots, a row per mode."""
    got = []
    for _, a, h in MODES:
        arms.arm, arms.hand = a, h
        got.append([f() for _, f in shots])
    arms.arm, arms.hand = ARM, HAND
    cw, ch, left = 224, 224, 140
    bands = [range(i, min(i + per_row, len(shots))) for i in range(0, len(shots), per_row)]
    S = Image.new("RGBA", (left + per_row * cw, len(bands) * (len(MODES) * ch + 40)), hexc("#3a3f4a"))
    d = ImageDraw.Draw(S)
    for b, idx in enumerate(bands):
        top = b * (len(MODES) * ch + 40) + 30
        for c, s in enumerate(idx):
            d.text((left + c * cw + cw // 2, top - 12), shots[s][0], fill="white", font=font(16, True), anchor="mm")
        for r, (name, _, _) in enumerate(MODES):
            y = top + r * ch
            if r % 2:
                d.rectangle([0, y, S.width, y + ch - 1], fill=hexc("#454b58"))
            d.text((8, y + ch // 2), name.replace(", ", ",\n"), fill="white", font=font(15, True), anchor="lm")
            for c, s in enumerate(idx):
                im = got[r][s]
                k = 6
                if im.width == 48:
                    im, k = im.crop((2, 8, 46, 48)), 5
                S.alpha_composite(im.resize((im.width * k, im.height * k), Image.NEAREST), (left + c * cw + 4, y + ch - im.height * k - 6))
    S.save(os.path.join(HERE, out))


def main():
    sheet("portraits.png", [(o.capitalize(), lambda o=o: portrait(o, "none")) for o in w.IDS if o not in ("hooded", "wizard", "robe")]
          + [(k.capitalize(), lambda k=k: portrait("adventurer", k)) for k in w.WEAPONS if k != "none"]
          + [("Knight, sword", lambda: portrait("knight", "sword")), ("Pirate, sword", lambda: portrait("pirate", "sword"))], 8)
    sheet("poses.png", [("Idle", lambda: side("adventurer", "none")), ("Walk", lambda: side("adventurer", "walk", 0)),
                        ("Guard", lambda: side("adventurer", "sword")), ("Bow", lambda: side("adventurer", "bow")),
                        ("Chop", lambda: side("adventurer", "chop", 1)), ("Mine", lambda: side("adventurer", "mine", 0)),
                        ("Steal", lambda: side("adventurer", "steal", 5)), ("Cook", lambda: side("adventurer", "cook", 2)),
                        ("Knight", lambda: side("knight", "none")), ("Pirate", lambda: side("pirate", "none")),
                        ("Ranger chop", lambda: side("ranger", "chop", 1)), ("Knight chop", lambda: side("knight", "chop", 1)),
                        ("Circuit steal", lambda: side("circuit", "steal", 5)), ("Bandit steal", lambda: side("bandit", "steal", 5)),
                        ("Fish", lambda: side("adventurer", "fish", 0)), ("Brew", lambda: side("adventurer", "brew", 1))], 8)


if __name__ == "__main__":
    main()
