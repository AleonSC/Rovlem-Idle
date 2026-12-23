"""The 32 px item icons of the worn gear, made from the same rows as the piece on you, so the two match. Heads and shields
are doubled with Scale2x (it rounds the steps); weapons lie on the diagonal; bodies and legs have a front view (fronts.py)."""
import math

from . import held, hunting
from ..core import hexc
from .fronts import FRONT as FRONTS
from .looks import LOOKS, STYLES
from .pixels import GLOW, halo, mix, rows_of, stamp

N = 32
FRONT = dict(FRONTS, **hunting.FRONT)
# Heads: the letters of the face and hair under it, and what the icon shows there: an open hood's dark inside ("I"), or
# nothing (a hat). Default: as worn (a closed helm).
HOOD, HAT = ("sSE", "I"), ("sSEhKx", "")
FACE = {"copper_helmet": ("sSEk", "I"), "burlap_hood": HOOD, "bearhide_helmet": HOOD, "training_helmet": HOOD, "training_hat": HAT,
        "iron_helmet": HOOD, "bronze_helmet": HOOD,
        "sage_hat": ("sSEhKxWw", ""), "archmage_hat": ("sSEhKxWw", "")}
CROP = {"scholar_hat": 9}  # rows kept (its spectacles stay off the icon) ...
TASSEL = ["GgG", "gGg", "g.g"]  # ... but not its tassel
GEM = "oqQYzZ"  # a staff head's gem: a blank staff has none
SCALE = {"reapers_scythe": 1.45, "simple_wand": 1.8, "cutpurse_knife": 2.0}


def scale2x(cells):
    out = {}
    g = lambda x, y: cells.get((x, y))
    for (x, y), p in cells.items():
        a, b, c, d = g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
        q = [p, p, p, p]
        if c == a and c != d and a != b and a:
            q[0] = a
        if a == b and a != c and b != d and b:
            q[1] = b
        if d == c and d != b and c != a and c:
            q[2] = c
        if b == d and b != a and d != c and d:
            q[3] = d
        for k, (i, j) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
            out[2 * x + i, 2 * y + j] = q[k]
    # round the outer corners where a staircase meets empty space
    for q in [q for q in out if sum((q[0] + i, q[1] + j) in out for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1]:
        out.pop(q)
    return out


def centred(cells):
    xs, ys = [q[0] for q in cells], [q[1] for q in cells]
    ox, oy = (N - 1 - min(xs) - max(xs)) // 2, (N - 1 - min(ys) - max(ys)) // 2
    return {(x + ox, y + oy): v for (x, y), v in cells.items()}


def _most(votes):
    return max(votes, key=votes.get) if votes and sum(votes.values()) > 11 else None


def fitted(cells, room=30):
    """Shrunk to the icon when a tall hat or antlers would run off it (majority of 5x5 samples)."""
    xs, ys = [q[0] for q in cells], [q[1] for q in cells]
    size = max(max(xs) - min(xs), max(ys) - min(ys)) + 1
    if size <= room:
        return cells
    k, out = room / size, {}
    for y in range(room):
        for x in range(room):
            votes = {}
            for i in range(5):
                for j in range(5):
                    q = cells.get((min(xs) + int((x + (i + 0.5) / 5) / k), min(ys) + int((y + (j + 0.5) / 5) / k)))
                    if q:
                        votes[q] = votes.get(q, 0) + 1
            top = _most(votes)
            if top:
                out[x, y] = top
    return out


def _head(item, look):
    art = look.art
    if item in CROP:
        art = (art[0], "\n".join(rows_of(art)[1][:CROP[item]] + TASSEL))
    cells = stamp(art, look.pal, x0=0)
    if item in FACE or item.endswith(("_coif", "_hat")):
        under, inside = FACE.get(item, HAT if item.endswith("_hat") else HOOD)
        cells = {q: (inside, look.pal[inside]) if v[0] in under else v for q, v in cells.items() if inside or v[0] not in under}
    return fitted(scale2x(cells))


# The right half of a front view, a shade darker than the left.
DARKER = {"1": "2", "2": "3", "3": "4", "5": "6", "W": "w", "D": "d", "s": "S", "T": "t", "A": "a", "L": "l", "C": "c", "R": "r", "h": "H", "k": "n"}


def _front(item, look):
    p = dict(look.pal)
    p.setdefault("a", mix(p.get("A", p["2"]), (20, 14, 30, 255), 0.3))
    cells = {}
    for y, row in enumerate(FRONT[item].strip("\n").split("\n")):
        for x, ch in enumerate(row):
            if ch != ".":
                cells[2 + x, y] = (ch, p[ch])
                m = DARKER.get(ch, ch)
                m = m if m in p else ch
                cells[29 - x, y] = (m, p[m])
    return cells


def _shield(look):
    return scale2x({(x, y): (ch, look.pal[ch]) for y, row in enumerate(look.art) for x, ch in enumerate(row) if ch != "."})


def _weapon(item, look, finished=True):
    """On the diagonal, half as big again as in the hand; a bow strung. finished=False: no string, or no gem."""
    rows = look.art
    if look.kind == "magic" and not finished:
        rows = ["".join("." if ch in GEM else ch for ch in r) for r in rows]
    if look.kind == "magic" and item != "simple_wand":
        rows = rows[:look.extra["head"]] + held.pole(10)
        scale = 1.5
    elif look.kind == "ranged":
        scale = 1.45
    else:
        scale = min(2.0, 38 / len(rows))
    scale = SCALE.get(item, scale)
    w, h = max(map(len, rows)), len(rows)
    rows = [r.ljust(w, ".") for r in rows]
    big = scale2x({(x, y): (ch, look.pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."})
    k, c = scale / 2, math.cos(math.radians(45))
    cells = {}
    for py in range(-8, N + 8):
        for px in range(-8, N + 8):
            votes = {}
            for i in range(5):
                for j in range(5):
                    dx, dy = (px + (i + 0.5) / 5 - 16) / k, (py + (j + 0.5) / 5 - 16) / k
                    q = big.get((math.floor(w + (dx + dy) * c), math.floor(h - (dx - dy) * c)))
                    if q:
                        votes[q] = votes.get(q, 0) + 1
            top = _most(votes)
            if top:
                cells[px, py] = top
    if look.kind == "ranged" and finished:
        string = ("w", hexc(look.extra["string"]))
        solid = [q for q in cells if cells[q][0] not in GLOW]
        a, b = min(solid, key=lambda q: q[0] - q[1]), max(solid, key=lambda q: q[0] - q[1])
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]), 1)
        for t in range(n + 1):
            cells.setdefault((round(a[0] + (b[0] - a[0]) * t / n), round(a[1] + (b[1] - a[1]) * t / n)), string)
    return fitted(cells)


def cells(item, finished=True):
    """{(x, y): (letter, colour)} of the item's icon, without its outline."""
    look = LOOKS[item]
    if item in FRONT:
        c = _front(item, look)
    elif look.kind == "shield":
        c = _shield(look)
    elif look.kind in STYLES:
        c = _weapon(item, look, finished)
    else:
        c = _head(item, look)
    return {q: v for q, v in centred(c).items() if 1 <= q[0] < N - 1 and 1 <= q[1] < N - 1}


def drawing(item, finished=True):
    """The icon as a draw function for artgen's SUBJECTS (core.render outlines it, then calls glow for the halo).
    finished=False: the bow before its string, the staff before its gem."""
    memo = []

    def draw(c):
        if not memo:
            memo.append(cells(item, finished))
        k = c.n // N
        for (x, y), (_, col) in memo[0].items():
            c.d.rectangle([x * k, y * k, x * k + k - 1, y * k + k - 1], fill=col)

    draw.glow = lambda img: halo(img, {q: v[1] for q, v in memo[0].items() if v[0] in GLOW})
    return draw


# Drawn elsewhere: the spyglasses (cartography.py), skilling outfits (outfits.py), the stealth cloak, slippers and mask
# (thieving.py), and what only reads on its own: the training headband (training.py) and the slingshot (ranged_magic.py).
_OWN = ("masquerade_mask", "training_coif", "slingshot")
WORN_ICONS = {i: ("Items", drawing(i)) for i, look in LOOKS.items()
              if look.kind not in ("outfit", "cape", "boots") and not i.startswith("spyglass_") and i not in _OWN}
WORN_ICONS.update({"unstrung_" + i: ("Items", drawing(i, False)) for i in WORN_ICONS if LOOKS[i].kind == "ranged"})
WORN_ICONS.update({"blank_" + i: ("Items", drawing(i, False)) for i in LOOKS if i.startswith("staff_")})
WORN_ICONS["reapers_scythe"] = (("Items", "Hall"), WORN_ICONS["reapers_scythe"][1])  # the Hall sells it
