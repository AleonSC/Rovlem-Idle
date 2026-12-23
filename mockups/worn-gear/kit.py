"""Mockup renderer: pixel-row gear on the game's fight layers. Nothing here is used by the game."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
sys.path.insert(0, HERE)
import anim  # noqa: E402
from PIL import Image  # noqa: E402
from art import arms  # noqa: E402
from art.core import hexc  # noqa: E402

F = 48
FIXED = {"K": "#4a3020", "k": "#7a5232", "n": "#5e3a20", "G": "#d6a83c", "g": "#94702a", "Y": "#ffe08a", "I": "#1c130d", "E": "#140e0a",
         "R": "#c4392f", "r": "#84231f", "W": "#f4f1e8", "w": "#c9c4b4", "v": "#96907f", "s": "#e0b48e", "S": "#b39072",
         "C": "#7a2f2a", "c": "#5b231f", "T": "#4a3423", "t": "#37271a", "V": "#0f0b14", "Z": "#ffffff"}


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def ramp(base):
    """1 2 3 4 of a base colour: light warmed towards cream, shade cooled towards violet."""
    b = hexc(base)
    lum = (b[0] * 3 + b[1] * 6 + b[2]) / 10
    up = 0.42 if lum > 60 else 0.24
    return {"1": mix(b, (255, 248, 226, 255), up), "2": b,
            "3": mix(mix(b, (0, 0, 0, 255), 0.26), (52, 36, 92, 255), 0.16), "4": mix(mix(b, (0, 0, 0, 255), 0.48), (44, 28, 84, 255), 0.22)}


def palette(base, own=None):
    p = {k: hexc(v) for k, v in FIXED.items()}
    p.update(ramp(base))
    p.update({k: hexc(v) if isinstance(v, str) else v for k, v in (own or {}).items()})
    return p


GLOW = "zZ"
RINGS = (105, 38)


def rows_of(art):
    """[(row y, [letters])]; spaces in a row are only for reading."""
    y0, text = art[0], art[1]
    return y0, [r.replace(" ", "") for r in text.strip("\n").split("\n")]


def stamp(art, pal, x0=6, dy=0):
    """{(x, y): (letter, colour)} of pixel rows."""
    y0, rows = rows_of(art)
    x0 = art[2] if len(art) > 2 else x0
    return {(x0 + x, y0 + y + dy): (ch, pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."}


def turned(art, grip, at, deg, pal):
    """A weapon's upright rows (tip up) turned so it points deg (0 forward, 90 up), its grip on `at`: each pixel is the
    majority of 5x5 samples, so thin blades stay whole at any angle."""
    rows = art
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    h, w = len(rows), max(len(r) for r in rows)
    out = {}
    R = h + 3
    for py in range(max(0, int(at[1]) - R), min(F, int(at[1]) + R)):
        for px in range(max(0, int(at[0]) - R), min(F, int(at[0]) + R)):
            votes, empty = {}, 0
            for i in range(5):
                for j in range(5):
                    dx, dy = px + (i + 0.5) / 5 - at[0] - 0.5, py + (j + 0.5) / 5 - at[1] - 0.5
                    u, v = dx * ca - dy * sa, dx * sa + dy * ca  # along the blade, across it (right of the tip = forward side)
                    r, q = math.floor(grip[1] - u + 0.5), math.floor(grip[0] + v + 0.5)
                    ch = rows[r][q] if 0 <= r < h and 0 <= q < len(rows[r]) else "."
                    if ch == ".":
                        empty += 1
                    else:
                        votes[ch] = votes.get(ch, 0) + 1
            if votes and sum(votes.values()) > 11:
                ch = max(votes, key=lambda k: votes[k] * (1.6 if k in GLOW else 1))
                out[px, py] = (ch, pal[ch])
    return out


def layer(cells, outline=True):
    """A 48 px layer: 1 px dark outline, and a soft halo round the glowing pixels (as wardrobe.bloom does)."""
    img = Image.new("RGBA", (F, F))
    px = img.load()
    inside = {q for q in cells if 0 <= q[0] < F and 0 <= q[1] < F}
    if outline:
        for x, y in inside:
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = (x + i, y + j)
                    if q not in inside and 0 <= q[0] < F and 0 <= q[1] < F:
                        px[q] = (26, 18, 12, 255)
    for q in inside:
        px[q] = cells[q][1]
    halo = {}
    for q in inside:
        if cells[q][0] in GLOW:
            for i in range(-3, 4):
                for j in range(-3, 4):
                    d = max(abs(i), abs(j))
                    p = (q[0] + i, q[1] + j)
                    if d and p not in inside and 0 <= p[0] < F and 0 <= p[1] < F and px[p][3] == 0:
                        al = {1: 95, 2: 45, 3: 18}[d]
                        if halo.get(p, (0,))[0] < al:
                            halo[p] = (al, cells[q][1])
    for p, (al, col) in halo.items():
        px[p] = col[:3] + (al,)
    return img


def fist(at, way, gloves, size=F, spread=False):
    cells = arms.hand_pixels(int(at[0]), int(at[1]), hexc("#e0b48e"), size, way, spread, gloves=gloves)
    return {q: ("s", c) for q, c in cells.items()}


SKIN = ((hexc("#e0b48e"), 1.0), (hexc("#e0b48e"), 1.0))


def over(*imgs):
    f = Image.new("RGBA", (F, F))
    for i in imgs:
        f.alpha_composite(i)
    return f


def show(img, scale, bg):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img)
    return b.resize((img.width * scale, img.height * scale), Image.NEAREST)


# ---------------------------------------------------------------- poses (arm layout: attack 0-6, idle 7-8, hurt 9)

BOW_PULL = (0.0, 0.3, 0.6, 0.85, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0)
CAST = (0.0, 0.3, 0.6, 0.85, 1.0, 1.0, 0.3, 0.0, 0.0, 0.0)
SHOULDER = (17.3, 28.8)
# New staff poses: planted beside you at rest, so the fist no longer covers your face; raised, then thrust to cast.
STAFF_AT = ((25, 30, 86), (25, 28, 90), (25, 26, 95), (25, 24, 99), (27, 26, 62), (28, 28, 24), (27, 29, 55), (25, 30, 86), (25, 30, 86), (23, 28, 94))


def melee_hand(i, dy):
    from art.fight_gear import MELEE_GRIP
    # Ready, idle and hurt: the guard moves forward so the blade clears the face.
    dx, d, deg = {0: (0.09, 0.01, 58), 1: (0.11, -0.12, 90), 2: (0.09, -0.24, 114), 3: (0.05, -0.31, 140), 5: (0.18, 0.03, -12), 6: (0.15, 0.08, -28), 7: (0.09, 0.03, 52), 8: (0.09, 0.03, 52), 9: (0.07, 0.0, 70)}.get(min(i, 9), MELEE_GRIP[min(i, 9)])
    return (0.36 + dx) * F, (0.60 + d) * F + dy, deg


def slash(img, i):
    from art.core import Canvas
    from art.fight_gear import _slash
    if i == 5:
        c = Canvas(F)
        _slash(c, 0.36, 0.60, 5)
        img.alpha_composite(c.img)
    return img


def melee(w, pal, gloves, i, dy=0):
    rows, grip = w[0], w[1]
    hx, hy, deg = melee_hand(i, dy)
    blade = layer(turned(rows, grip, (int(hx), int(hy)), deg, pal))
    return over(slash(Image.new("RGBA", (F, F)), i), blade, layer(fist((hx, hy), way(deg - 70), gloves)))


def way(deg):
    a = math.radians(deg)
    return (math.cos(a), -math.sin(a))


def bow(w, pal, gloves, i, dy=0, string="#e8e0c8"):
    """The limbs at the front hand, the string to the drawing hand; at rest it is held ready before the chest."""
    from art.core import Canvas
    rows, grip = w[0], w[1]
    ang = 4 if i < 7 else (-28 if i < 9 else -10)
    a = math.radians(ang)
    hx, hy = int(SHOULDER[0] + math.cos(a) * 11.4), int(SHOULDER[1] - math.sin(a) * 9.6 + dy)
    pull = BOW_PULL[min(i, 9)]
    cells = {(hx + x - grip[0], hy + y - grip[1]): (ch, pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."}
    tops = [q for q in cells if cells[q][0] not in GLOW]
    top, bot = min(tops, key=lambda q: (q[1], q[0])), max(tops, key=lambda q: (q[1], -q[0]))
    c = Canvas(F)
    nx = min(top[0], hx - 2) - pull * 8
    st = hexc(string)
    c.d.line([top, (nx, hy), bot], fill=st, width=1)
    line = {(x, y): ("t", st) for x in range(F) for y in range(F) if c.img.getpixel((x, y))[3]}
    if pull:
        for x in range(int(nx), hx + 10):
            line[x, hy] = ("k", hexc("#c9a36b"))
        for x, y in ((hx + 10, -1), (hx + 10, 0), (hx + 10, 1), (hx + 11, 0), (hx + 12, 0)):
            line[x, hy + y] = ("w", hexc("#d0d4da"))
        for x, y in ((int(nx) + 1, -1), (int(nx) + 2, -1), (int(nx) + 1, 1), (int(nx) + 2, 1)):
            line[x, hy + y] = ("w", hexc("#e8e4da"))
    out = over(layer(line), layer(cells), layer(fist((hx, hy), (1, 0), gloves)))
    if pull:
        out.alpha_composite(layer(fist((nx + 1, hy), (1, 0), gloves)))
    return out


def staff(w, pal, gloves, i, dy=0, wrap=(6, 7, 8, 9)):
    """A full-length staff: planted at rest, its head burning brighter as the cast builds."""
    from weapons import pole
    head = [r.replace(" ", "") for r in w[0]]
    rows = head + pole(29 - len(head), wrap=[k + 19 - len(head) - 4 for k in wrap])
    grip = (5, 18)
    x, y, deg = STAFF_AT[min(i, 9)]
    y += dy
    glow = CAST[min(i, 9)]
    cells = turned(rows, grip, (x, y), deg, pal)
    img = layer(cells)
    a = math.radians(deg)
    u = grip[1] - len(head) / 2 + 0.5
    cx, cy = x + math.cos(a) * u, y - math.sin(a) * u
    g = pal.get("q", hexc("#ffe9a8"))
    if glow:
        halo = Image.new("RGBA", (F, F))
        px, ip = halo.load(), img.load()
        rad = 4 + 5 * glow
        for yy in range(F):
            for xx in range(F):
                d = math.hypot(xx - cx, yy - cy)
                if d < rad:
                    px[xx, yy] = g[:3] + (int(150 * (1 - d / rad)),)
        img = over(halo, img)
    if i == 5:
        spark = {}
        for k in range(8):
            t = math.radians(k * 45 + 10)
            for rr in (8, 10) if k % 2 else (9,):
                spark[int(cx + math.cos(t) * rr), int(cy - math.sin(t) * rr)] = ("s", mix(g, (255, 255, 255, 255), 0.4))
        img = over(img, layer(spark, outline=False))
    return over(img, layer(fist((x, y), way(deg - 70), gloves)))


def shield(s, pal, i, dy=0):
    from art.fight_gear import SHIELD_GUARD
    x, y, tilt = SHIELD_GUARD[min(i, 9)]
    rows = s[0]
    w, h = max(len(r) for r in rows), len(rows)
    return layer(turned([r.ljust(w, ".") for r in rows], ((w - 1) / 2, (h - 1) / 2), (int(x * F), int(y * F) + dy), 90 + tilt, pal))


def hurt(f0):
    return anim.hurt_frames(f0)
