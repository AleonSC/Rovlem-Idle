"""Husbandry's ginger barn cat in living light (BarnCat.cs walks it round the lofts, over living_barn.py's wide loop; the upright
barn has it dozing in its loop). Shaded by its form as the barn's other animals are (living_barn_animals.Form), on the
workshop cat's rig (workshop_cat.py: hip, chest, head, four paws, a tail curve), so every clip has real in-betweens. Drawn
facing right with its feet at (AX, AY); the game mirrors it.

Art/Barn: cat.png (every clip's frames in one grid), cat_solid.png (the same frames filled white: laid under the cat in the
page's colour, so the faded barn doesn't show through it) and cat.txt (the sizes, where each clip is, and the light on the
loft at each look). The walk moves one scene px a frame, so its feet hold the floor at any speed."""
import math
import os

import numpy as np
from PIL import Image

from . import workshop_cat as rig
from .core import ART
from .living_barn_animals import BLACK, GINGER, PINK, WHITE, Form, wave
from .workshop_cat import BOW, CROUCH, DOWN, SIT, STAND, UP, pose

W, H, AX, AY = 49, 38, 24, 31  # a frame, and where the feet are on it (AX is the middle: mirroring keeps it)
COLS = 14
EYE, INK = (200, 224, 104), (26, 16, 12)
# The barn's light on it, night, dawn, day and dusk (DayLight.Night .. Dusk): living_barn.Barn.light round the lofts and the shelf.
LIGHT = ("#b5a4c8", "#d5b8be", "#e5d3bd", "#e0afa6")
# Lying long, its paws out in front and its tail behind: what it dozes in.
LONG = pose(STAND, hip=(-5.6, -4.6, 4.6), chest=(2.0, -4.8, 4.3), head=(7.6, -6.6), face="front_blink", fn=(12.4, 0.0), ff=(9.4, 0.0),
            bn=(-4.0, 0.0), bf=(-2.4, 0.0), tail=((-9.0, -2.6), (-11.0, -1.6), (-13.0, -1.4), (-15.6, -3.0)))
WAKE = pose(LONG, chest=(2.6, -5.8, 3.8), head=(8.4, -10.4), face="side")
LOW = pose(SIT, chest=(2.8, -5.8, 2.9), head=(9.6, -5.6), face="down", fn=(5.2, 0.0), ff=(3.4, 0.0))  # down to its bowl
PAW = pose(SIT, head=(4.6, -12.6), face="down", fn=(7.8, -7.6))  # a front paw held up to its mouth


def _head(f, x, y, face):
    """Side on (the muzzle ahead), eyes open, shut or down; or turned to you ("front")."""
    if face in ("front", "front_blink"):
        for s in (-1, 1):
            f.poly([(x + s * 4, y - 1.6), (x + s * 3.8, y - 6.4), (x + s * .6, y - 3.4)], GINGER, .5); f.dot(x + s * 3, y - 4, PINK[2])
        f.ball(x, y, 4.7, 4, GINGER, .1)
        f.ball(x, y + 2, 2.4, 1.7, WHITE, .12, 2, 0); f.dot(x, y + 1, PINK[1])
        for s in (-1, 1):
            q = x + s * 2
            if face == "front":
                f.dot(q, y - .4, EYE); f.dot(q, y + .6, BLACK[1])
            else:
                f.dot(q, y, GINGER[0]); f.dot(q + s, y, GINGER[0])
            f.dot(x + s, y - 3, GINGER[1])
        return
    tip = 1.2 if face == "ear" else 0
    f.poly([(x - 3.6, y - 1.6), (x - 3.4 - tip, y - 6 + tip), (x - .4, y - 3)], GINGER, .32)  # the far ear, then the near one
    f.poly([(x - .6, y - 2.6), (x + 1.8, y - 6.4), (x + 3, y - 1.8)], GINGER, .55); f.dot(x + 1.6, y - 4, PINK[2])
    f.ball(x, y, 4.3, 3.8, GINGER, .1)
    down = 1 if face in ("down", "sleep") else 0
    f.ball(x + 3, y + 1.6 + down * .5, 2.2, 1.6, WHITE, .12, 2, 0); f.dot(x + 5, y + .8 + down, PINK[1])
    if face in ("blink", "sleep", "down"):
        f.line([(x + .6, y + down), (x + 2.2, y + down)], GINGER[0])
    else:
        f.dot(x + 1.6, y - .4, EYE); f.dot(x + 2.4, y - .4, BLACK[1])
    f.dot(x - 1, y - 3, GINGER[1]); f.dot(x - 2.4, y - .4, GINGER[1]); f.dot(x - 1.6, y + 1.4, GINGER[1])


def draw(p):
    """One pose from the side."""
    f = Form(W, H, .30)
    at = lambda q: (AX + q[0], AY - 1 + q[1])  # noqa: E731
    (hx, hy), hr = at(p["hip"]), p["hip"][2]
    (cx, cy), cr = at(p["chest"]), p["chest"][2]

    def tail():
        pts = [at(q) for q in rig._bezier(p["tail"], 9)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            f.limb(a[0], a[1] - .6, b[0], b[1] - .6, 3 - i * .11, 2.9 - i * .11, GINGER, -.16 if i % 3 == 2 else .02, .22 if i == 0 else 0)
        f.dot(pts[-1][0], pts[-1][1] - .6, GINGER[4])

    def leg(top, foot, bend, k, seam):
        a, b = top, at(foot)
        m = ((a[0] + b[0]) / 2 + bend, (a[1] + b[1]) / 2)
        f.limb(a[0], a[1], m[0], m[1], 3.4, 2.6, GINGER, k, seam); f.limb(m[0], m[1], b[0], b[1] - .4, 2.6, 2.2, GINGER, k, 0)
        f.limb(b[0] - .4, b[1] - .3, b[0] + 1.2, b[1] - .3, 1.8, 1.8, WHITE, -.22 if k < 0 else .02, 0)

    if not p["front"]:
        tail()
    leg((cx - .8, cy + 1), p["ff"], -.4, -.26, 0)
    leg((hx + 1.4, hy + 1), p["bf"], -.8, -.26, 0)
    head = at(p["head"])
    f.limb(cx + .4, cy - .6, head[0] - 1, head[1] + .8, 2 * cr - .8, 4.6, GINGER, .02, .10)  # the neck
    f.limb(hx, hy, cx, cy, 2 * hr + .2, 2 * cr + .2, GINGER, .04, .16)
    dx, dy = cx - hx, cy - hy
    n = math.sqrt(dx * dx + dy * dy) or 1.0
    ux, uy = dy / n, -dx / n  # up off its back
    if uy > 0:
        ux, uy = -ux, -uy
    for u in (-.10, .22, .54, .86):  # the tabby's stripes, down from its back
        r = hr + (cr - hr) * u
        a = hx + dx * u + ux * r * .92, hy + dy * u + uy * r * .92
        f.line([a, (a[0] - ux * r * .85 + .8, a[1] - uy * r * .85)], GINGER[1])
    f.ball(cx + cr * .72, cy + cr * .30, 1.5, 2.1, WHITE, .02, 2, 0)  # its bib
    f.ball(hx - .2, hy + .8, hr * .82, hr * .86, GINGER, .07, 2, .10)  # the haunch
    leg((hx - .4, hy + 1.4), p["bn"], -.9, .04, 0)
    leg((cx + .6, cy + 1), p["fn"], -.3, .05, .14)
    if p["front"]:
        tail()
    _head(f, head[0], head[1], p["face"])
    return f.image()


def doze(t):
    """In and out, the tail's tip lifting: t in [0, 1), one 4 s loop."""
    b, tip = .25 + .25 * wave(t, 2), 2.6 * max(0.0, wave(t, 1, .1))
    return draw(pose(LONG, hip=(-5.6, -4.6 - b, 4.6 + b), chest=(2.0, -4.8 - b, 4.3 + b), head=(7.6, -6.6 - b * .6),
                     tail=((-9.0, -2.6), (-11.0, -1.6), (-13.0, -1.4), (-15.4 + tip * .2, -2.6 - tip))))


def _look():
    """Sitting by its bowl: ahead, then round to you, one way and the other, a blink or two, and back."""
    out = []
    for i in range(24):
        s = math.sin(math.tau * i / 24)
        face = "ear" if i in (3, 5) else "side" if i < 8 or i > 21 else "front_blink" if i in (13, 18) else "front"
        turn = 0 if face in ("ear", "side") else -1.4 + (-.6 if i < 11 else .6 if 14 <= i < 18 else 0)
        out.append(draw(pose(SIT, face=face, head=(SIT["head"][0] + turn, SIT["head"][1]),
                             tail=((-5.5, -1.4), (-9.5, -.4), (-12.0, -.8), (-13.0 + s, -3.6 - 1.2 * s)))))
    return out


def _eat():
    """Its head down in the bowl, chewing, up a little between bites."""
    out = []
    for i in range(16):
        up = 1.8 if i in (11, 12, 13) else .9 if i in (10, 14) else 0
        s = math.sin(math.tau * i / 16)
        out.append(draw(pose(LOW, head=(9.6 - up * .3, -5.4 - up + (.8 if i % 2 and not up else 0)),
                             tail=((-5.5, -1.4), (-9.5, -.4), (-12.0, -.8), (-13.2 + .8 * s, -3.4 - s)))))
    return out


def _lick():
    """Washing: the paw up to its mouth, the head nodding along it, the tongue out."""
    out = []
    for i in range(12):
        s = math.sin(math.tau * i / 6)
        f = draw(pose(PAW, head=(4.8, -12.4 + 1.1 * s), fn=(7.8, -7.4 - .5 * s)))
        if s < .2:
            f.putpixel((AX + 10, int(AY - 1 - 9.4 + 1.1 * s)), PINK[3] + (255,))
        out.append(f)
    return out


def _through(keys, n):
    return rig._through(keys, n, draw)


def clips():
    """Name -> frames. walk goes by distance; doze, look, eat and lick loop; the rest play once."""
    land = pose(CROUCH, face="side", hip=(-5.6, -6.4, 3.0), chest=(3.6, -4.8, 2.8), head=(8.4, -8.6),
                tail=((-8.0, -7.6), (-12.0, -8.0), (-14.0, -11.0), (-15.6, -13.0)))
    wiggle = pose(CROUCH, hip=(-6.0, -5.4, 3.1), tail=((-8.6, -5.4), (-12.0, -4.0), (-14.0, -6.0), (-16.0, -8.6)))
    lean = pose(STAND, hip=(-5.0, -8.0, 2.9), chest=(5.4, -7.2, 2.8), head=(10.4, -12.4), face="blink", bn=(-10.4, 0.0), bf=(-8.6, 0.0))
    return {
        "doze": [doze(i / 24) for i in range(24)], "walk": rig._walk(draw), "look": _look(), "eat": _eat(), "lick": _lick(),
        "wake": _through([(0, LONG), (.2, pose(LONG, face="front", head=(7.6, -7.6))), (.6, WAKE), (1, STAND)], 14),
        "stretch": _through([(0, STAND), (.28, BOW), (.45, pose(BOW, head=(7.4, -4.6), hip=(-6.6, -9.0, 3.0))), (.6, BOW), (.8, lean), (1, STAND)], 20),
        "sit": _through([(0, STAND), (1, SIT)], 7),
        "dip": _through([(0, SIT), (1, LOW)], 5),
        "raise": _through([(0, SIT), (1, PAW)], 5),
        "ready": _through([(0, STAND), (.4, CROUCH), (.6, wiggle), (.8, CROUCH), (1, wiggle)], 9),
        "up": _through([(0, UP[0]), (.3, UP[1]), (.7, UP[2]), (1, UP[3])], 8),
        "down": _through([(0, DOWN[0]), (.45, DOWN[1]), (1, DOWN[2])], 8),
        "land": _through([(0, land), (.3, pose(CROUCH, face="blink")), (1, STAND)], 6),
    }


def _outlined(img):
    """A dark px round it, so it stands clear of the hay and the planks; none under its feet."""
    a = np.asarray(img).copy()
    on = a[..., 3] > 0
    ring = np.zeros_like(on)
    ring[1:] |= on[:-1]; ring[:-1] |= on[1:]; ring[:, 1:] |= on[:, :-1]; ring[:, :-1] |= on[:, 1:]
    ring[AY] = False
    a[ring & ~on] = INK + (255,)
    return Image.fromarray(a, "RGBA")


def build():
    """Art/Barn, as workshop_cat.build makes Art/Workshop."""
    out = os.path.join(ART, "Barn")
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):  # all generated: clear renamed ones
        os.remove(os.path.join(out, old))
    made = clips()
    total = sum(len(f) for f in made.values())
    img = Image.new("RGBA", (COLS * W, (total + COLS - 1) // COLS * H), (0, 0, 0, 0))
    lines = ["# Made by Tools/ArtGen/art/living_barn_cat.py: Husbandry's cat (BarnCat.cs).",
             "sheet %d %d %d %d %d %d" % (W, H, AX, AY, total, COLS), "light " + " ".join(LIGHT)]
    k = 0
    for name, frames in made.items():
        lines.append("clip %s %d %d" % (name, k, len(frames)))
        for f in frames:
            img.paste(_outlined(f), (k % COLS * W, k // COLS * H))
            k += 1
    img.save(os.path.join(out, "cat.png"))
    solid = Image.new("RGBA", img.size, (255, 255, 255, 0))
    solid.putalpha(img.getchannel("A"))
    solid.save(os.path.join(out, "cat_solid.png"))
    with open(os.path.join(out, "cat.txt"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
