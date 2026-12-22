"""The banner kit's wood and cloth (Banner.Plank and Banner.Ribbon; mockups/plank-ribbon, plank A and ribbon B), Art/Ui,
all shown at 2x and 9-sliced in banner.uss with the middles tiled, so the grain and the hem repeat instead of stretching.

The plank is one hewn oak board: rough sawn ends, a knot and a split at each, iron nails. Three heights, each with its own
grain: plank_wood (52 px, a page's title), plank_wood_mid (36-48 px: windows, popups, phones; its middle rows are plain
grain, so they may be cut or repeated) and plank_wood_small (22-26 px, names in lists).

The ribbon is a banner whose ends curl into rolls. ribbon_roll is grey, tinted by USS (gold, or brown while the button
can't be used). ribbon_face is only light and shade, see-through, over the button's own background colour: a satin sheen, a
stitched hem and the rolls' shadow, so it follows the theme and the hover. ribbon_face_off is the same, fainter, for a dark
button. "_small" ones have no sheen or hem: there is no room under 12 px text."""

import os

import numpy as np
from PIL import Image

from .core import hexc

OAK = ["#3a2110", "#54321a", "#6a4121", "#7c4e29", "#935f35", "#b57a48"]
EDGE, NAIL_HOLE = "#170c06", "#1d1008"


def _grain(w, h, seed):
    """0..1 wood grain: noise pulled out along the board. It wraps sideways."""
    r = np.random.RandomState(seed)
    out = np.zeros((h, w))
    for sx, sy, amp in ((30.0, 1.6, 0.55), (15.0, 1.0, 0.45)):
        gw, gh = max(2, int(round(w / sx))), int(h / sy) + 3
        g = r.rand(gh, gw)
        for y in range(h):
            for x in range(w):
                fx, fy = x / w * gw, y / sy
                x0, y0 = int(fx), int(fy)
                tx, ty = fx - x0, fy - y0
                tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
                a = g[y0, x0 % gw] * (1 - tx) + g[y0, (x0 + 1) % gw] * tx
                b = g[y0 + 1, x0 % gw] * (1 - tx) + g[y0 + 1, (x0 + 1) % gw] * tx
                out[y, x] += amp * (a * (1 - ty) + b * ty)
    return (out - out.min()) / (out.max() - out.min())


def _plank(w, h, seed, lip, knots, nails, bites):
    """lip: rows of the board's thickness in shadow at its foot. bites: how far each row is sawn short, left and right."""
    bw, bh = w - 2, h - 2
    g = _grain(bw, bh, seed)
    for kx, ky, kr in knots:
        for y in range(bh):
            for x in range(bw):
                d = np.hypot((x - kx) / 1.7, y - ky)
                if d < kr * 2.4:
                    k = max(0, 1 - d / (kr * 2.4))
                    g[y, x] = g[y, x] * (1 - k) + (0.05 if d < kr * 0.6 else (0.5 + 0.5 * np.cos(d * 2.6)) * 0.75) * k
    px = {}
    for y in range(bh):
        for x in range(bw):
            v = g[y, x]
            i = 1 if v < 0.2 else 2 if v < 0.55 else 3 if v < 0.88 else 4
            if y == 0:
                i = 5 if v > 0.3 else 4
            elif y == 1:
                i = min(4, i + 1)
            elif y >= bh - lip:
                i = 0 if y > bh - lip or v < 0.5 else 1
            px[x + 1, y + 1] = OAK[i]
        left, right = bites[0][y], bites[1][y]
        for x in range(left):
            del px[1 + x, y + 1]
        for x in range(right):
            del px[bw - x, y + 1]
        foot = y >= bh - 3
        px[1 + left, y + 1] = OAK[1 if foot else 4]  # pale sawn end, left; shaded end, right
        px[bw - right, y + 1] = OAK[0 if foot else 1]
    if knots:  # splits running in from the ends
        for x in range(4, 13):
            px[x, 19 + (x > 8)] = OAK[0]
            px[w - 1 - x, 13 - (x > 9)] = OAK[0]
    img = Image.new("RGBA", (w, h))
    for x in range(w):
        for y in range(h):
            if (x, y) in px:
                img.putpixel((x, y), hexc(px[x, y]))
            elif any(p in px for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                img.putpixel((x, y), hexc(EDGE))
    big = h > 13
    for y in nails:
        for x in ((6, w - 9) if big else (4, w - 6)):
            if big:
                for dx, dy in ((2, 0), (0, 2), (2, 1), (1, 2), (2, 2)):
                    img.putpixel((x + dx, y + dy), hexc(NAIL_HOLE))
                for dx, dy, c in ((0, 0, "#d8dbe4"), (1, 0, "#9a9eac"), (0, 1, "#9a9eac"), (1, 1, "#5c6070")):
                    img.putpixel((x + dx, y + dy), hexc(c))
            else:
                img.putpixel((x, y), hexc("#c6cad6"))
                img.putpixel((x + 1, y + 1), hexc(NAIL_HOLE))
    return img


# Light levels, dark to light, as grey for a tint (the rolls) and as see-through black or white over a button's colour.
GREY = ["#2c2923", "#615c54", "#918c86", "#c2bfba", "#e3dfd6", "#ffffff"]
OVER = [(8, 5, 3, 205), (0, 0, 0, 148), (0, 0, 0, 94), (0, 0, 0, 40), (0, 0, 0, 0), (255, 250, 225, 82)]
OVER_OFF = [(0, 0, 0, 160), (0, 0, 0, 80), (0, 0, 0, 50), (0, 0, 0, 22), (0, 0, 0, 0), (255, 250, 225, 26)]


def _roll(small):
    """The left roll: a cylinder with a lit band and a curl at its top; the right one is it mirrored (USS)."""
    levels, h = ([3, 5, 5, 4, 2], 18) if small else ([2, 3, 4, 5, 5, 4, 3, 2], 26)
    w = len(levels) + 2
    a = np.full((h, w), -1)
    for i, v in enumerate(levels):
        end = i in (0, len(levels) - 1)
        a[1 + end:h - 1 - end, i + 1] = v
    a[2, 2:w - 2] = 1
    if not small:
        a[3, 2] = a[3, w - 3] = 1
        a[4, 3:w - 3] = 2
        a[h - 3, 2:w - 2] = 2
    on = np.pad(a >= 0, 1)
    near = on[:-2, 1:-1] | on[2:, 1:-1] | on[1:-1, :-2] | on[1:-1, 2:]
    a[(a < 0) & near] = 0
    img = Image.new("RGBA", (w, h))
    for (y, x), v in np.ndenumerate(a):
        if v >= 0:
            img.putpixel((x, y), hexc(GREY[v]))
    return img


def _face(small, ramp):
    """The cloth between the rolls: 2 px of their shadow at each side (the side slices) and a middle that tiles."""
    w = 12
    if small:
        rows = ["0", "5", "4", "4", "4", "3", "2", "0"]
    else:  # light checks above, shade checks below ("a5" = every other pixel), a hem of stitches ("s") near each edge
        rows = ["0", "5", "4", "s", "5a", "5b", "5a", "4", "4", "3b", "3a", "3b", "s", "3", "2", "0"]
    img = Image.new("RGBA", (w, len(rows)))
    for y, row in enumerate(rows):
        for x in range(w):
            if row == "s":
                v = 2 if (x - 2) % 4 < 2 else 4
            elif len(row) == 2:
                v = int(row[0]) if (x + (row[1] == "b")) % 2 == 0 else 4
            else:
                v = int(row)
            side = min(x, w - 1 - x)
            if side < 2 and v:
                v = min(v, 2 + side)
            img.putpixel((x, y), ramp[v])
    return img


def signs(d):
    def save(img, name):
        img.save(os.path.join(d, name + ".png"))

    bl = [2, 1, 1, 0, 0, 1, 2, 2, 1, 0, 0, 0, 1, 3, 2, 1, 1, 0, 0, 1, 1, 0, 1, 2]
    br = [1, 0, 1, 1, 2, 1, 0, 0, 1, 2, 3, 1, 1, 0, 0, 0, 1, 2, 1, 0, 0, 1, 1, 2]
    save(_plank(104, 26, 7, 3, ((13, 15, 2.6), (87, 7, 2.0)), (4, 18), (bl, br)), "plank_wood")
    save(_plank(104, 22, 11, 3, (), (3, 15), (bl[:8] + bl[12:], br[:8] + br[12:])), "plank_wood_mid")
    save(_plank(60, 13, 3, 2, (), (3, 8), ([1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1], [0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1])), "plank_wood_small")
    for small in (False, True):
        s = "_small" if small else ""
        save(_roll(small), "ribbon_roll" + s)
        save(_face(small, OVER), "ribbon_face" + s)
        save(_face(small, OVER_OFF), "ribbon_face_off" + s)
