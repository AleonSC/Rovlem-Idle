"""The worn gear's renderer: pixel rows to 48 px layers, with a one-pixel outline and a soft glow."""
import math

from PIL import Image

from .. import arms
from ..core import OUTLINE, hexc, shade

F = 48
SKIN = hexc("#e0b48e")  # Core CharacterLooks' default: PlayerLook recolours it and its shades
FIXED = {"K": "#4a3020", "k": "#7a5232", "n": "#5e3a20", "G": "#d6a83c", "g": "#94702a", "Y": "#ffe08a", "I": "#1c130d", "E": "#140e0a",
         "R": "#c4392f", "r": "#84231f", "W": "#f4f1e8", "w": "#c9c4b4", "v": "#96907f", "s": SKIN, "S": shade(SKIN, 0.8),
         "C": "#7a2f2a", "c": "#5b231f", "T": "#4a3423", "t": "#37271a", "V": "#0f0b14", "Z": "#ffffff"}
GLOW = "zZ"  # the letters that shed light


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
    p = {k: hexc(v) if isinstance(v, str) else v for k, v in FIXED.items()}
    p.update(ramp(base))
    p.update({k: hexc(v) if isinstance(v, str) else v for k, v in (own or {}).items()})
    return p


def rows_of(art):
    """(the first row's y, the rows without their reading spaces)."""
    return art[0], [r.replace(" ", "") for r in art[1].strip("\n").split("\n")]


def stamp(art, pal, x0=6, dy=0):
    """{(x, y): (letter, colour)} of pixel rows."""
    y0, rows = rows_of(art)
    return {(x0 + x, y0 + y + dy): (ch, pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."}


def turned(rows, grip, at, deg, pal):
    """A held thing's upright rows (tip up) turned so it points deg (0 forward, 90 up), its grip on `at`: each pixel is
    the majority of 5x5 samples, so thin blades stay whole at any angle."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    h, w = len(rows), max(len(r) for r in rows)
    out = {}
    reach = max(h, w) + 3
    for py in range(max(0, int(at[1]) - reach), min(F, int(at[1]) + reach)):
        for px in range(max(0, int(at[0]) - reach), min(F, int(at[0]) + reach)):
            votes = {}
            for i in range(5):
                for j in range(5):
                    dx, dy = px + (i + 0.5) / 5 - at[0] - 0.5, py + (j + 0.5) / 5 - at[1] - 0.5
                    u, v = dx * ca - dy * sa, dx * sa + dy * ca  # along it, across it (right of the tip = the forward side)
                    r, q = math.floor(grip[1] - u + 0.5), math.floor(grip[0] + v + 0.5)
                    ch = rows[r][q] if 0 <= r < h and 0 <= q < len(rows[r]) else "."
                    if ch != ".":
                        votes[ch] = votes.get(ch, 0) + 1
            if votes and sum(votes.values()) > 11:
                ch = max(votes, key=lambda k: votes[k] * (1.6 if k in GLOW else 1))
                out[px, py] = (ch, pal[ch])
    return out


def halo(img, lit):
    """A soft halo round the lit pixels, {(x, y): colour}, over see-through pixels only."""
    px = img.load()
    w, h = img.size
    glow = {}
    for q, col in lit.items():
        for i in range(-3, 4):
            for j in range(-3, 4):
                p = (q[0] + i, q[1] + j)
                if 0 <= p[0] < w and 0 <= p[1] < h and px[p][3] == 0:
                    al = {1: 95, 2: 45, 3: 18}[max(abs(i), abs(j))]
                    if glow.get(p, (0,))[0] < al:
                        glow[p] = (al, col)
    for p, (al, col) in glow.items():
        px[p] = col[:3] + (al,)
    return img


def layer(cells, outline=True, size=F):
    """The pixels as an image: a one-pixel dark outline, and the glow round the glowing ones."""
    img = Image.new("RGBA", (size, size))
    px = img.load()
    inside = {q for q in cells if 0 <= q[0] < size and 0 <= q[1] < size}
    if outline:
        for x, y in inside:
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = (x + i, y + j)
                    if q not in inside and 0 <= q[0] < size and 0 <= q[1] < size:
                        px[q] = OUTLINE
    for q in inside:
        px[q] = cells[q][1]
    return halo(img, {q: cells[q][1] for q in inside if cells[q][0] in GLOW})


def over(*imgs):
    f = Image.new("RGBA", (F, F))
    for i in imgs:
        f.alpha_composite(i)
    return f


def fist(at, way, gloves, spread=False):
    """The hand (arms.py) on its own layer."""
    return layer({q: ("s", c) for q, c in arms.hand_pixels(int(at[0]), int(at[1]), SKIN, F, way, spread, gloves=gloves).items()})
