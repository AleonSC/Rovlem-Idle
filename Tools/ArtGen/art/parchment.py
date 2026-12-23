"""The banner kit's parchment (Banner.Parchment: the Questing page; mockups/quest-parchment, look A), Art/Ui, shown at 3x: a
big sheet (parchment: the quest itself) and a slip (parchment_slip: a row of the quest log; parchment_slip_dim: the same,
darker, for a locked quest). Dithered, blotched paper with worn edges, a curled corner, and its shadow in the last SHADOW px
at the right and bottom. 9-sliced with the middles tiled (banner.uss has the same slices), so the blotches repeat instead of
stretching: the noise wraps at the middle's size (the slips' is the log's width in landscape). Pins: notices.py."""
import math
import os
import random

from PIL import Image

from .core import hexc

EDGE, SHADOW = 10, 2  # the slices: EDGE px at the left and top, EDGE + SHADOW at the right and bottom
TONES = [hexc(c) for c in ("#f6eacb", "#efdfb9", "#e8d5aa", "#dec797", "#cfb381", "#b99a68", "#96764a", "#6d5136")]
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
FOLD = 0  # the brightest tone: the lit edges


def _noise(seed, nx, ny, w, h):
    """Smooth 0..1 noise of nx by ny cells that wraps every w by h px."""
    rng = random.Random(seed)
    grid = [[rng.random() for _ in range(nx)] for _ in range(ny)]

    def at(x, y):
        fx, fy = x / w * nx, y / h * ny
        x0, y0 = math.floor(fx), math.floor(fy)
        u, v = ((t * t * (3 - 2 * t)) for t in (fx - x0, fy - y0))
        g = lambda i, j: grid[j % ny][i % nx]
        return (g(x0, y0) * (1 - u) + g(x0 + 1, y0) * u) * (1 - v) + (g(x0, y0 + 1) * (1 - u) + g(x0 + 1, y0 + 1) * u) * v
    return at


def _worn(rng, length, depth):
    """How far the edge is worn in at each px: long whole runs with small nicks, whole in the corner slices."""
    out, run, nick = [0] * length, rng.randint(6, 18), False
    for i in range(EDGE + 1, length - EDGE - 1):
        if run <= 0:
            nick = not nick
            run = rng.randint(1, 3) if nick else rng.randint(9, 30)
        run -= 1
        out[i] = (depth if rng.random() < 0.2 else 1) if nick else 0
    return out


def _sheet(mid_w, mid_h, cells, corner, wear, seed, dim=0.0):
    w, h = EDGE * 2 + mid_w, EDGE * 2 + mid_h
    rng = random.Random(seed)
    top, right, bottom, left = _worn(rng, w, wear), _worn(rng, h, wear), _worn(rng, w, wear), _worn(rng, h, wear)
    blotch = _noise(seed, cells[0], cells[1], mid_w, mid_h)
    grain = _noise(seed + 7, mid_w // 8, max(1, mid_h // 6), mid_w, mid_h)
    img = Image.new("RGBA", (w + SHADOW, h + SHADOW))

    def paper(x, y):
        return (0 <= x < w and 0 <= y < h and top[x] <= y < h - bottom[x] and left[y] <= x < w - right[y]
                and (w - x) + (h - y) > corner)

    for y in range(h + SHADOW):
        for x in range(w + SHADOW):
            if not paper(x, y):
                if paper(x - SHADOW, y - SHADOW) or paper(x - 1, y - 2):
                    img.putpixel((x, y), (18, 9, 4, 150))
                continue
            to_left, to_right = x - left[y], w - 1 - right[y] - x
            to_top, to_bottom = y - top[x], h - 1 - bottom[x] - y
            near = min(to_left, to_right, to_top, to_bottom)
            tone = (0.95 + dim + (blotch(x - EDGE, y - EDGE) - 0.5) * 1.5 + (grain(x - EDGE, y - EDGE) - 0.5) * 0.55
                    + max(0, (9 - near) / 9) * 1.15)
            i = int(tone + (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 * 0.9)
            if to_left == 0 or to_top == 0:
                i = FOLD + (1 if dim else 0)
            if to_right == 0 or to_bottom == 0:
                i = 5
            img.putpixel((x, y), TONES[max(0, min(7, i))])
    for _ in range(w * h // 260):  # flecks, clear of the slices' seams
        x, y = rng.randint(EDGE, w - EDGE - 3), rng.randint(4, h - 5)
        for k in range(rng.randint(1, 2)):
            r, g, b, a = img.getpixel((x + k, y))
            img.putpixel((x + k, y), (int(r * 0.9), int(g * 0.87), int(b * 0.82), a))
    for i in range(corner - 1):  # the curled corner
        for x in range(w - corner + 1, w - i):
            img.putpixel((x, h - corner + 1 + i), TONES[4 if i else 6])
    return img


def parchment(d):
    _sheet(128, 96, (4, 4), 9, 2, 11).save(os.path.join(d, "parchment.png"))
    _sheet(72, 16, (3, 1), 6, 1, 21).save(os.path.join(d, "parchment_slip.png"))
    _sheet(72, 16, (3, 1), 6, 1, 21, 0.85).save(os.path.join(d, "parchment_slip_dim.png"))
