"""Crafting's workshop cat (CraftingCat.cs walks it round the backdrop; craft_strip.py bakes it into the work scene): a
grey tabby with a cream bib and paws, posed on a small rig (hip, chest, head, four paws, a tail curve) so every clip
has real in-betweens. Drawn facing right with its feet at (AX, AY); the game mirrors it.

Art/Workshop: cat.png (every clip's frames in one grid), cat_solid.png (the same frames filled white: laid under the
cat in the page's colour, so the faded scene doesn't show through it), cat.txt (the sizes and where each clip is) and
z.png, its snore. The walk moves one scene px a frame, so its feet hold the floor at any speed."""

import math
import os

from PIL import Image, ImageDraw

from .core import ART, hexc

W, H, AX, AY = 49, 42, 24, 30  # a frame, and where the feet are on it (AX is the middle: mirroring keeps it)
COLS = 14
M, L, D, F, C, INK, EYE, P = ("#857b73", "#a89c90", "#544b46", "#5f5650", "#e9dfcd", "#1b1411", "#cfe068", "#d98a88")
KEY = {"M": M, "L": L, "D": D, "F": F, "C": C, "I": INK, "E": EYE, "P": P}

# Heads, facing right; the "@" row/column of each is its middle (HEAD_AT).
HEADS = {
    "side": ["..M...M.",
             ".MP..MP.",
             ".MLDLDL.",
             "MMMMMMMM",
             "MDMMMEIM",
             "MMMMMCCP",
             ".MMMCCC."],
    "blink": ["..M...M.",
              ".MP..MP.",
              ".MLDLDL.",
              "MMMMMMMM",
              "MDMMMMMM",
              "MMMMMICP",
              ".MMMCCC."],
    "ear": ["......M.",
            ".MM..MP.",
            ".MLDLDL.",
            "MMMMMMMM",
            "MDMMMEIM",
            "MMMMMCCP",
            ".MMMCCC."],
    "down": [".M...M..",
             ".MP.MP..",
             "MLDLDLM.",
             "MMMMMMMM",
             "MDMMMEIM",
             ".MMMMCCC",
             "..MMCCCP"],
    "sleep": [".M...M..",
              ".MP.MP..",
              "MLDLDLM.",
              "MMMMMMMM",
              "MDMMIIMM",
              ".MMMMCCP",
              "..MMCCC."],
    "front": [".M....M.",
              ".MP..PM.",
              ".LMDDML.",
              "MMMDDMMM",
              "MEIMMIEM",
              "MMCPPCMM",
              ".MCCCCM."],
    "front_blink": [".M....M.",
                    ".MP..PM.",
                    ".LMDDML.",
                    "MMMDDMMM",
                    "MIIMMIIM",
                    "MMCPPCMM",
                    ".MCCCCM."],
    "back": [".M....M.",
             ".MM..MM.",
             ".LLDDLL.",
             "MMMDDMMM",
             "MMMDDMMM",
             "MMMMMMMM",
             ".MMMMMM."],
}


def _mix(a, b, u):
    if isinstance(a, tuple):
        return tuple(_mix(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def blend(a, b, u):
    """The pose between two (0..1), eased; what can't blend (the head drawn, the tail in front) switches half way."""
    u = u * u * (3 - 2 * u)
    out = {}
    for k in a:
        out[k] = (a if u < 0.5 else b)[k] if isinstance(a[k], (str, bool)) else _mix(a[k], b[k], u)
    return out


def pose(base, **over):
    out = dict(base)
    out.update(over)
    return out


# hip and chest: x, y, radius. head: its middle. paws: front near and far, back near and far. tail: a bezier's 4 points.
STAND = dict(hip=(-6.0, -7.4, 2.9), chest=(4.2, -7.5, 2.9), head=(9.0, -12.2), face="side",
             fn=(5.5, 0.0), ff=(3.0, 0.0), bn=(-7.0, 0.0), bf=(-4.4, 0.0),
             tail=((-8.0, -8.6), (-13.0, -8.5), (-12.0, -13.0), (-13.5, -17.0)), front=False)
SIT = dict(hip=(-3.0, -3.7, 3.7), chest=(1.6, -7.6, 2.9), head=(4.2, -13.4), face="side",
           fn=(4.4, 0.0), ff=(2.4, 0.0), bn=(-0.2, 0.0), bf=(-1.4, 0.0),
           tail=((-5.5, -1.4), (-9.5, -0.4), (-12.0, -0.8), (-13.5, -3.4)), front=False)
SLEEP = dict(hip=(-3.6, -4.2, 4.2), chest=(2.4, -4.0, 3.7), head=(7.4, -4.0), face="sleep",
             fn=(5.0, 0.0), ff=(4.0, 0.0), bn=(-2.0, 0.0), bf=(-3.0, 0.0),
             tail=((-7.4, -3.4), (-10.5, 0.2), (-4.0, -0.2), (2.6, -1.0)), front=True)
CROUCH = pose(STAND, hip=(-6.0, -4.6, 3.1), chest=(3.2, -4.0, 2.8), head=(7.8, -8.0), bn=(-5.0, 0.0), bf=(-3.4, 0.0),
              tail=((-8.6, -4.6), (-12.0, -3.0), (-14.0, -3.4), (-17.0, -5.0)))
BOW = pose(STAND, hip=(-6.4, -8.4, 3.0), chest=(2.0, -3.6, 2.6), head=(7.6, -5.4), face="sleep", fn=(10.4, 0.0), ff=(8.6, 0.0),
           tail=((-8.0, -10.0), (-12.0, -11.5), (-10.0, -16.0), (-7.6, -19.0)))
NOSE = pose(STAND, chest=(4.0, -6.6, 2.8), head=(9.4, -5.2), face="down")
UP = [  # leaping up: pushes off, stretches out, tucks its back legs under, reaches the edge
    pose(STAND, hip=(-4.6, -6.4, 3.0), chest=(3.4, -12.4, 2.7), head=(7.8, -17.0), fn=(8.4, -8.6), ff=(6.4, -7.6), bn=(-6.4, 0.0), bf=(-4.6, 0.0),
         tail=((-6.4, -5.6), (-9.0, -3.0), (-12.0, -3.0), (-14.0, -4.6))),
    pose(STAND, hip=(-5.0, -5.6, 2.8), chest=(3.6, -11.2, 2.6), head=(8.4, -15.6), fn=(11.0, -11.2), ff=(9.0, -9.6), bn=(-10.0, 0.6), bf=(-8.4, 1.4),
         tail=((-7.0, -5.0), (-10.0, -2.4), (-13.0, -1.4), (-15.4, -2.0))),
    pose(STAND, hip=(-5.4, -7.0, 2.8), chest=(4.0, -9.8, 2.7), head=(9.0, -14.0), fn=(11.6, -7.0), ff=(9.6, -6.0), bn=(-4.6, -1.4), bf=(-2.6, -1.0),
         tail=((-7.8, -7.0), (-11.4, -5.0), (-14.0, -6.0), (-16.0, -8.6))),
    pose(STAND, hip=(-5.8, -8.4, 2.9), chest=(4.0, -8.0, 2.8), head=(8.8, -12.0), fn=(8.0, -0.4), ff=(6.0, -0.8), bn=(-4.0, -2.6), bf=(-2.4, -2.2),
         tail=((-8.0, -9.0), (-12.0, -8.6), (-13.6, -12.0), (-15.6, -14.0))),
]
DOWN = [  # leaping down: tips over the edge, stretched, front paws reaching for the floor
    pose(STAND, hip=(-5.4, -8.2, 2.9), chest=(4.4, -7.0, 2.7), head=(9.2, -10.4), fn=(9.4, -2.4), ff=(7.4, -2.0), bn=(-7.4, -0.4), bf=(-5.4, 0.0),
         tail=((-7.6, -9.4), (-11.0, -11.0), (-13.0, -14.0), (-12.0, -17.0))),
    pose(STAND, hip=(-5.6, -10.4, 2.8), chest=(4.0, -7.0, 2.6), head=(9.0, -9.4), fn=(10.2, -1.6), ff=(8.0, -1.0), bn=(-11.0, -6.6), bf=(-9.6, -5.4),
         tail=((-7.6, -11.6), (-10.0, -14.0), (-12.0, -17.0), (-10.6, -20.0))),
    pose(STAND, hip=(-5.0, -11.4, 2.8), chest=(3.6, -6.4, 2.7), head=(8.6, -8.6), fn=(7.6, 0.0), ff=(5.4, 0.0), bn=(-6.6, -5.6), bf=(-4.8, -5.0),
         tail=((-7.0, -12.8), (-9.0, -15.6), (-12.0, -18.0), (-11.0, -21.0))),
]


def _bezier(p, n=26):
    out = []
    for i in range(n + 1):
        t = i / n
        s = 1 - t
        out.append(tuple(s * s * s * p[0][k] + 3 * s * s * t * p[1][k] + 3 * s * t * t * p[2][k] + t * t * t * p[3][k] for k in (0, 1)))
    return out


class _Canvas:
    def __init__(self):
        self.px = {}

    def put(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = col

    def blobs(self, blobs):
        """The pixels inside any of the circles (x, y, r) run along a line from one to the next: pixel -> how far along."""
        out = {}
        for i in range(max(1, len(blobs) - 1)):
            (x0, y0, r0), (x1, y1, r1) = blobs[i], blobs[min(i + 1, len(blobs) - 1)]
            dx, dy = x1 - x0, y1 - y0
            q = dx * dx + dy * dy
            r = max(r0, r1) + 1
            for py in range(int(AY + min(y0, y1) - r) - 1, int(AY + max(y0, y1) + r) + 2):
                for px in range(int(AX + min(x0, x1) - r) - 1, int(AX + max(x0, x1) + r) + 2):
                    ax, ay = px - AX - x0, py - AY + 0.5 - y0
                    t = 0.0 if q == 0 else min(1.0, max(0.0, (ax * dx + ay * dy) / q))
                    ex, ey, rr = ax - dx * t, ay - dy * t, r0 + (r1 - r0) * t
                    if ex * ex + ey * ey <= rr * rr:
                        out.setdefault((px, py), (i + t) / max(1, len(blobs) - 1))
        return out

    def leg(self, top, foot, bend, col, paw):
        """A leg from the body to its paw, its joint pushed `bend` px along; the paw a px longer at the toe."""
        mx, my = (top[0] + foot[0]) / 2 + bend, (top[1] + foot[1]) / 2
        for p in self.blobs([(top[0], top[1], 1.25), (mx, my, 1.05), (foot[0], foot[1] - 1.0, 0.95)]):
            self.put(p[0], p[1], col)
        fx, fy = AX + int(math.floor(foot[0] + 0.5)), AY + int(math.floor(foot[1] + 0.5)) - 1
        for x in (fx - 1, fx, fx + 1):
            self.put(x, fy, paw)

    def tail(self, pts):
        line, drawn = _bezier(pts), set()
        for i, (x, y) in enumerate(line):
            tip = i / (len(line) - 1)
            ix, iy = AX + int(math.floor(x + 0.5)), AY + int(math.floor(y))
            col = D if tip > 0.82 or int(tip * 9) % 3 == 2 else M
            self.put(ix, iy, col)
            self.put(ix, iy - 1, col if col == D else L)
            drawn.update(((ix, iy), (ix, iy - 1)))
        return drawn

    def shade(self, top):
        """Darkens the body just round what was drawn over it (`top`: those pixels), so the two part."""
        for (x, y) in top:
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in self.px and q not in top:
                    self.px[q] = D

    def stamp(self, rows, x, y):
        x0, y0 = AX + int(math.floor(x + 0.5)) - 4, AY + int(math.floor(y + 0.5)) - 3
        drawn = set()
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.put(x0 + i, y0 + j, KEY[ch])
                    drawn.add((x0 + i, y0 + j))
        return drawn

    def outline(self):
        """A dark px round it, so it stands clear of the planks; none under the feet."""
        for (x, y) in list(self.px):
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in self.px and (ny < AY or y > AY):
                    self.put(nx, ny, INK)

    def image(self):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for p, col in self.px.items():
            img.putpixel(p, hexc(col))
        return img


def draw(p):
    """One pose from the side."""
    c = _Canvas()
    hx, hy, hr = p["hip"]
    cx, cy, cr = p["chest"]
    if not p["front"]:
        c.tail(p["tail"])
    c.leg((cx - 0.6, cy + 1.0), p["ff"], -0.4, F, D)  # the far legs, in shade
    c.leg((hx + 1.4, hy + 1.0), p["bf"], -0.7, F, D)
    hd = p["head"]
    for q in c.blobs([(cx + 0.4, cy - 0.6, cr - 0.5), (hd[0] - 1.0, hd[1] + 0.6, 2.0)]):  # the neck
        c.put(q[0], q[1], M)
    body = c.blobs([p["hip"], ((hx + cx) / 2, (hy + cy) / 2 + 0.1, (hr + cr) / 2 - 0.1), p["chest"]])
    for (x, y), t in body.items():
        above = 0
        while (x, y - above - 1) in body:
            above += 1
        col = M
        if above == 0:
            col = L
        elif (x, y + 1) not in body and 0.25 < t < 0.95:
            col = C if t > 0.6 else F
        if above < 3 and any(abs(t - s) < 0.045 for s in (0.16, 0.38, 0.6, 0.82)):
            col = D  # the tabby's stripes
        c.put(x, y, col)
    c.leg((hx - 0.2, hy + 1.2), p["bn"], -0.9, M, C)
    c.leg((cx + 0.6, cy + 1.0), p["fn"], -0.3, M, C)
    bib = (int(AX + cx + cr - 0.6), int(AY + cy))
    for y in (bib[1] - 1, bib[1], bib[1] + 1):
        if (bib[0], y) in c.px:
            c.put(bib[0], y, C)
    if p["front"]:
        c.shade(c.tail(p["tail"]))
    top = c.stamp(HEADS[p["face"]], hd[0], hd[1])
    if hd[1] > cy - 3.5:  # a head held low, against the body
        c.shade(top)
    c.outline()
    return c.image()


def _upright(face, tail, hx=0.0, bib=True):
    """Sitting square on: towards you (its bib and front paws) or away (its striped back)."""
    c = _Canvas()
    if bib:
        c.tail(tail)
    body = c.blobs([(0.0, -3.4, 4.3), (0.0, -8.0, 3.1)])
    for (x, y), t in body.items():
        edge = (x - 1, y) not in body or (x, y - 1) not in body
        if y >= AY:
            continue
        col = L if edge else M
        if bib and abs(x - AX) <= 1 and t > 0.1:
            col = C
        elif not bib and abs(x - AX) <= 2 and (y - AY) % 3 == 0:
            col = D
        c.put(x, y, col)
    if bib:
        for x in (-2, -1, 1, 2):
            c.put(AX + x, AY - 1, C)
        for y in (2, 3, 4):
            c.put(AX, AY - y, F)
        c.put(AX, AY - 1, INK)
    c.stamp(HEADS[face], hx, -13.0)
    if not bib:
        c.tail(tail)
    c.outline()
    return c.image()


def _walk(draw=draw):
    """12 frames, one scene px each: each paw holds the floor for 7 (going back a px a frame), then swings forward."""
    out, hold, n = [], 7, 12
    for i in range(n):
        paws = {}
        for paw, home, at in (("bn", -6.4, 0), ("fn", 4.9, 3), ("bf", -5.0, 6), ("ff", 3.6, 9)):  # back, then front, each side
            k = (i + at) % n
            if k < hold:
                paws[paw] = (home + 3.0 - k, 0.0)
            else:
                u = (k - hold + 1) / (n - hold + 1)
                e = u * u * (3 - 2 * u)
                paws[paw] = (home - 4.0 + 7.0 * e, -2.4 * math.sin(math.pi * u))
        a = math.tau * i / n
        bob, sway = 0.45 * math.cos(2 * a), math.sin(a)
        out.append(draw(pose(STAND, hip=(-6.0, -7.3 + bob, 2.9), chest=(4.2, -7.4 - bob, 2.9), head=(9.4, -11.9 - 0.7 * math.cos(2 * a + 0.9)),
                             tail=((-8.0, -8.4), (-13.0, -8.0), (-13.0, -12.0 + sway), (-15.4 + 1.4 * sway, -15.6 - sway)), **paws)))
    return out


def _stand():
    out = []
    for i in range(12):
        s = math.sin(math.tau * i / 12)
        out.append(draw(pose(STAND, face="blink" if i == 8 else "side",
                             tail=((-8.0, -8.6), (-13.0, -8.5), (-12.0 - s, -13.0), (-13.0 + 2.0 * s, -17.0)))))
    return out


def _sit():
    out = []
    for i in range(16):
        s = math.sin(math.tau * i / 16)
        face = {5: "blink", 11: "ear", 13: "ear"}.get(i, "side")
        out.append(draw(pose(SIT, face=face, chest=(1.6, -7.6 - 0.25 * s, 2.9),
                             tail=((-5.5, -1.4), (-9.5, -0.4), (-12.0, -0.8), (-13.0 + s, -3.6 - 1.2 * s)))))
    return out


def _front():
    out = []
    for i in range(16):
        s = math.sin(math.tau * i / 16)
        out.append(_upright("front_blink" if i in (6, 12) else "front", tail=((4.0, -1.2), (7.0, -0.2), (9.0, -1.0), (9.5 + s, -4.0 - s))))
    return out


def _look():
    """Watching outside, its back to you: the tail swings over the sill's edge, the head follows something."""
    out = []
    for i in range(24):
        s = math.sin(math.tau * i / 12)
        hx = 1.0 if 5 <= i < 11 else -1.0 if 16 <= i < 22 else 0.0
        out.append(_upright("back", hx=hx, tail=((3.0, -1.5), (5.0, 1.0), (3.6, 4.0), (3.6 + 3.2 * s, 8.4 - 0.8 * abs(s))), bib=False))
    return out


def _sleep():
    out = []
    for i in range(16):  # in and out, its tail round it
        b = math.sin(math.pi * min(1.0, i / 15.0)) ** 2
        out.append(draw(pose(SLEEP, hip=(-3.6, -4.2 - 0.5 * b, 4.2 + 0.5 * b), chest=(2.4, -4.0 - 0.4 * b, 3.7 + 0.4 * b),
                             tail=((-7.4, -3.4), (-10.5, 0.2), (-4.0, -0.2), (2.6, -1.0)))))
    return out


def _through(keys, n, draw=draw):
    """n frames through the poses (at 0..1, pose), ends included."""
    out = []
    for i in range(n):
        u = i / (n - 1)
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if u <= t1:
                out.append(draw(blend(a, b, (u - t0) / (t1 - t0))))
                break
    return out


def clips():
    """Name -> frames. walk goes by distance; stand, sit, front, look and sleep loop; the rest play once."""
    lean = pose(STAND, hip=(-5.0, -8.0, 2.9), chest=(5.4, -7.2, 2.8), head=(10.4, -12.4), face="blink", bn=(-10.4, 0.0), bf=(-8.6, 0.0))
    low = pose(NOSE, head=(10.4, -4.4))
    nibble = pose(NOSE, head=(9.4, -5.6))
    wiggle = pose(CROUCH, hip=(-6.0, -5.4, 3.1), tail=((-8.6, -5.4), (-12.0, -4.0), (-14.0, -6.0), (-16.0, -8.6)))
    land = pose(CROUCH, face="side", hip=(-5.6, -6.4, 3.0), chest=(3.6, -4.8, 2.8), head=(8.4, -8.6),
                tail=((-8.0, -7.6), (-12.0, -8.0), (-14.0, -11.0), (-15.6, -13.0)))
    return {
        "walk": _walk(), "stand": _stand(), "sit": _sit(), "front": _front(), "look": _look(), "sleep": _sleep(),
        "curl": _through([(0, SIT), (0.45, pose(SIT, chest=(2.0, -5.4, 2.9), head=(6.0, -9.0), face="blink")), (1, SLEEP)], 8),
        "rise": _through([(0, SIT), (1, STAND)], 7),
        "stretch": _through([(0, STAND), (0.28, BOW), (0.45, pose(BOW, head=(7.4, -4.6), hip=(-6.6, -9.0, 3.0))), (0.6, BOW), (0.8, lean), (1, STAND)], 20),
        "sniff": _through([(0, STAND), (0.18, NOSE), (0.3, low), (0.42, nibble), (0.54, low), (0.66, nibble), (0.8, low), (1, STAND)], 18),
        "ready": _through([(0, STAND), (0.4, CROUCH), (0.6, wiggle), (0.8, CROUCH), (1, wiggle)], 9),
        "up": _through([(0, UP[0]), (0.3, UP[1]), (0.7, UP[2]), (1, UP[3])], 8),
        "down": _through([(0, DOWN[0]), (0.45, DOWN[1]), (1, DOWN[2])], 8),
        "land": _through([(0, land), (0.3, pose(CROUCH, face="blink")), (1, STAND)], 6),
    }


_made = {}


def frame(clip, i, facing="r"):
    """One frame (craft_strip.py's cat), mirrored for "l"."""
    if not _made:
        _made.update(clips())
    f = _made[clip][i % len(_made[clip])]
    return f if facing == "r" else f.transpose(Image.FLIP_LEFT_RIGHT)


def snore():
    """The "z" that drifts up off a sleeping cat."""
    img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = hexc("#efe3cc")
    d.line([0, 0, 3, 0], fill=c)
    d.point((2, 1), fill=c)
    d.point((1, 2), fill=c)
    d.line([0, 3, 3, 3], fill=c)
    return img


def sheet():
    """Every clip in one grid, and its spec."""
    frame("walk", 0)
    total = sum(len(f) for f in _made.values())
    img = Image.new("RGBA", (COLS * W, (total + COLS - 1) // COLS * H), (0, 0, 0, 0))
    lines = ["# Made by Tools/ArtGen/art/workshop_cat.py: Crafting's cat (CraftingCat.cs).", "sheet %d %d %d %d %d %d" % (W, H, AX, AY, total, COLS)]
    k = 0
    for name, frames in _made.items():
        lines.append("clip %s %d %d" % (name, k, len(frames)))
        for f in frames:
            img.paste(f, (k % COLS * W, k // COLS * H))
            k += 1
    return img, "\n".join(lines) + "\n"


def build():
    out = os.path.join(ART, "Workshop")
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):  # all generated: clear renamed ones
        os.remove(os.path.join(out, old))
    img, spec = sheet()
    img.save(os.path.join(out, "cat.png"))
    solid = Image.new("RGBA", img.size, (255, 255, 255, 0))
    solid.putalpha(img.getchannel("A"))
    solid.save(os.path.join(out, "cat_solid.png"))
    with open(os.path.join(out, "cat.txt"), "w", newline="\n") as f:
        f.write(spec)
    snore().save(os.path.join(out, "z.png"))
