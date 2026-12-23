"""Mockup: 32 px item icons made from the worn art, so the icon and the thing on your character match. Pieces are doubled
with Scale2x (which rounds the steps, so they keep the icons' one-pixel look); weapons lie on the diagonal as today."""
import math

import kit
import plate
import weapons
from kit import Image, layer, palette, rows_of, stamp

N = 32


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
    drop = [q for q in out if sum((q[0] + i, q[1] + j) in out for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1]
    for q in drop:
        out.pop(q)
    return out


def centred(cells, dx=0, dy=0):
    xs, ys = [q[0] for q in cells], [q[1] for q in cells]
    ox, oy = (N - 1 - min(xs) - max(xs)) // 2 + dx, (N - 1 - min(ys) - max(ys)) // 2 + dy
    return {(x + ox, y + oy): v for (x, y), v in cells.items()}


def icon(cells):
    return layer(cells).crop((0, 0, N, N))


def piece(art, pal, face=None, hide="sSEh"):
    """face: None keeps it; "I": an empty, dark opening (hoods, open helms); "": cut away (hats)."""
    cells = stamp(art, pal, x0=0)
    if face is not None:
        cells = {q: (face, pal[face]) if v[0] in hide else v for q, v in cells.items() if face or v[0] not in hide}
    return icon(centred(fitted(scale2x(cells))))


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
            if votes and sum(votes.values()) > 11:
                out[x, y] = max(votes, key=votes.get)
    return out


def held(rows, pal, grip=None):
    w, h = max(map(len, rows)), len(rows)
    rows = [r.ljust(w, ".") for r in rows]
    if grip is None:  # a shield, upright and doubled
        cells = {(x, y): (ch, pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."}
        return icon(centred(scale2x(cells)))
    return icon(centred(kit.turned(rows, ((w - 1) / 2, h // 2), (16, 16), 45, pal)))


# Bodies and legs read badly from the side, so their icons need a front view: one set per style drawn here (left halves,
# mirrored with the right side a shade darker), the other 27 would follow in the build.
DARKER = {"1": "2", "2": "3", "3": "4", "5": "6", "W": "w", "D": "d", "s": "S", "T": "t", "A": "a"}
FRONT = {
    ("plate", "steel", "body"): (3, """
.....1222.IIII
..1122222GIIII
.112222222GIII
11222222222GGG
12222222231222
12222222231122
GGGGGGGGG31122
.3222222231122
..3333333311GG
....44431122GG
.....231122GGG
.....23112222G
.....23112222G
.....GGGGGGGGG
.....KKKKKKKGY
.....15555WWWW
....155555WWWW
....155555WWGG
....155555WWGG
...1555555WWWW
...2555555WWWW
...GGGGGGGGGGG"""),
    ("plate", "steel", "legs"): (3, """
...KKKKKKKKKGY
...12222222222
...12222222223
...1222222223.
...1222222223.
...1222222223.
...1222222223.
..GGGGGGGGGG..
.1122222222 3..
.122222G2222 3.
..GGGGGGGGGG..
...122222223..
...122222223..
...122222223..
...122222223..
...GGGGGGGGG..
..112222222 3..
.1122222222 3..
.3333333333 3..""".replace(" ", "")),
    ("leather", "drakehide", "body"): (3, """
D.............
DD..122.IIIII.
.DD12222.IIIII
..D122222dIIII
.12222222DdIII
12222222D3DDdd
12D22D222DDDDD
122222223ddddd
1D222D233DDDDD
.222222.3ddddd
..D2D2..3DDDDD
...D.D.13ddddd
.......12DDDDD
.....KKKKKKKGY
.....1222D3DDD
....12D222Dddd
....1222D2DDDD
...12D2222Dddd
...1222D22DDDD
...122222223dd
...D2DD2D2DDDD
....D..D.D..D."""),
    ("leather", "drakehide", "legs"): (3, """
...KKKKKKKKKGY
...12222222222
...12D22222223
...1222222D2..
...12222222 3..
...1222D222 3..
...12222222 3..
..DDDDDDDDDD..
..DDddDDddDD..
...12222222 3..
...12D22222 3..
...12222222 3..
...12222D22 3..
...12222222 3..
..KKKKKKKKKK..
..122222222 3..
.1222222222 3..
.W2W2W2W222 3..""".replace(" ", "")),
    ("robes", "astral", "body"): (3, """
.....WWWW.IIII
...11WDDDWIIII
..112222DDWIII
.1122Z222DDWII
.122222222DDWW
1122222Z222DDW
12Z222222222DD
1222222223222Z
122222.32222DD
12Z22..3Z222DD
DDDDD..32222ZD
WWWWW..32222DD
.......3222ZDD
......WDWDWDWZ
......1222222D
.....12Z22222D
.....122222Z2D
....1222222 22D
....12222Z222D
...1222222222Z
...12Z2222222D
...DDDDDDDDDDD""".replace(" ", "")),
    ("robes", "astral", "legs"): (3, """
....WDWDWDWDWZ
....1222222222
....122Z222222
....1222223222
...12222223222
...12222Z23222
...1222222322Z
...12Z22223222
..122222223222
..1222222232Z2
..12222Z223222
..122222223222
.1222222222322
.12Z2222222322
.122222Z222322
.1222222222Z22
1222222222223 2
12222Z22222232
DDDDDDDDDDDDDD
DDDDDDDDDDDDDD""".replace(" ", "")),
}


def front(key, pal):
    y0, rows = rows_of(FRONT[key])
    cells = {}
    p = dict(pal, a=kit.mix(pal.get("A", pal["2"]), (20, 14, 30, 255), 0.3))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row[:14]):
            if ch != ".":
                cells[2 + x, y0 + y] = (ch, p[ch])
                m = DARKER.get(ch, ch)
                cells[29 - x, y0 + y] = (m, p[m])
    return icon(centred(cells))


def weapon(rows, pal, scale=1.45, string=None):
    """A weapon on the diagonal, half as big again as it is in the hand."""
    w, h = max(map(len, rows)), len(rows)
    rows = [r.ljust(w, ".") for r in rows]
    big = scale2x({(x, y): (ch, pal[ch]) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."})
    k, c, s = scale / 2, math.cos(math.radians(45)), math.sin(math.radians(45))
    cells = {}
    for py in range(N):
        for px in range(N):
            votes = {}
            for i in range(5):
                for j in range(5):
                    dx, dy = (px + (i + 0.5) / 5 - 16) / k, (py + (j + 0.5) / 5 - 16) / k
                    u, v = dx * c - dy * s, dx * s + dy * c
                    q = big.get((math.floor(w + v), math.floor(h - u)))
                    if q:
                        votes[q] = votes.get(q, 0) + 1
            if votes and sum(votes.values()) > 11:
                cells[px, py] = max(votes, key=votes.get)
    cells = centred(cells)
    if string:
        solid = [q for q in cells if cells[q][0] not in "zZ"]
        a, b = min(solid, key=lambda q: q[0] + q[1] * 0.01 - 0.0), max(solid, key=lambda q: q[0] - q[1] * 0.0)
        a, b = min(solid, key=lambda q: q[0] - q[1]), max(solid, key=lambda q: q[0] - q[1])
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        for t in range(n + 1):
            q = (round(a[0] + (b[0] - a[0]) * t / n), round(a[1] + (b[1] - a[1]) * t / n))
            cells.setdefault(q, ("w", kit.hexc(string)))
    return icon({q: v for q, v in cells.items() if 1 <= q[0] < N - 1 and 1 <= q[1] < N - 1})
