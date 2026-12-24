"""The 32 px item icons of the newest leather and robes, made from the same rows as the piece on you, until they are redrawn in the icon
standard. Heads are doubled with Scale2x (it rounds the steps); bodies and legs have a front view (fronts.py)."""
from .fronts import FRONT
from .looks import LOOKS
from .pixels import GLOW, halo, mix, stamp

N = 32
# Heads: the letters of the face and hair under it, and what the icon shows there: an open hood's dark inside ("I"), or
# nothing (a hat). Default: as worn (a closed helm).
HOOD, HAT = ("sSE", "I"), ("sSEhKx", "")
FACE = {t + "_hat": HOOD for t in ("shroud", "spidersilk", "harpy", "mothsilk", "phoenix")}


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


def cells(item):
    """{(x, y): (letter, colour)} of the item's icon, without its outline."""
    c = (_front if item in FRONT else _head)(item, LOOKS[item])
    return {q: v for q, v in centred(c).items() if 1 <= q[0] < N - 1 and 1 <= q[1] < N - 1}


def drawing(item):
    """The icon as a draw function for artgen's SUBJECTS (core.render outlines it, then calls glow for the halo)."""
    memo = []

    def draw(c):
        if not memo:
            memo.append(cells(item))
        k = c.n // N
        for (x, y), (_, col) in memo[0].items():
            c.d.rectangle([x * k, y * k, x * k + k - 1, y * k + k - 1], fill=col)

    draw.glow = lambda img: halo(img, {q: v[1] for q, v in memo[0].items() if v[0] in GLOW})
    return draw


# The sets still to be redrawn in the icon standard: draw one in art/item_icons/cloth.py, then take it out here and in fronts.py.
LEATHER, ROBES = ("snakeskin", "pigskin", "shadowhide"), ("linen", "cotton", "shroud", "wool", "spidersilk", "harpy", "mothsilk", "wispweave", "phoenix")
WORN_ICONS = {t + p: ("Items", drawing(t + p)) for ts, ps in ((LEATHER, ("_coif", "_body", "_chaps")), (ROBES, ("_hat", "_robe_top", "_robe_bottom"))) for t in ts for p in ps}
