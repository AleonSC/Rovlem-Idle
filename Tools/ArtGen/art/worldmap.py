"""Cartography's map art: what goes on and around the world map (Art/Ui/world_map, painted in worldland.py).

The grid is read from Assets/Scripts/Core/Skills/Cartography.cs, so the picture can't drift from the rules. Here: the map
marker (Art/Ui/map_marker, the surveyor's pennant on the tile being surveyed), the point of interest sign, and the edge
of the world past the map (the ice wall and the firmament, 10 px a tile).
"""

import math
import os
import random
import re

from PIL import Image

from . import worldareas, worldland
from .core import ART, hexc

T = 10  # px a tile of the rim (the map itself is 32: worldland.P)
CORE = os.path.join(os.path.dirname(__file__), "..", "..", "..", "Assets", "Scripts", "Core", "Skills", "Cartography.cs")


def grid():
    """The WorldMap rows, as written in Cartography.cs."""
    src = open(CORE, encoding="utf-8").read()
    body = re.search(r"static readonly string\[\] grid =\s*\{(.*?)\};", src, re.S).group(1)
    rows = re.findall(r'"([A-Z]+)"', body)
    assert rows and all(len(r) == len(rows[0]) for r in rows), "WorldMap grid not found in Cartography.cs"
    return rows


def _hash(x, y, seed):
    h = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


def noise(x, y, cell, seed):
    """Smooth value noise in 0..1."""
    gx, gy = x / cell, y / cell
    x0, y0 = int(math.floor(gx)), int(math.floor(gy))
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(x0, y0, seed), _hash(x0 + 1, y0, seed)
    c, d = _hash(x0, y0 + 1, seed), _hash(x0 + 1, y0 + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def map_marker():
    """12x16: the surveyor's stake and red pennant, its foot at the bottom middle (MapScene.Marker)."""
    img = Image.new("RGBA", (12, 16), (0, 0, 0, 0))
    px = img.load()
    outline = (28, 20, 14, 255)
    for y in range(2, 16):
        px[5, y] = hexc("#5a3b1f")
        px[4, y] = outline
        px[6, y] = outline
    for i, row in enumerate(range(2, 8)):
        span = 6 - abs(i - 2.5) * 2
        for x in range(6, 6 + int(span)):
            px[x, row] = hexc("#c8402e") if row < 5 else hexc("#9a3022")
    px[5, 1] = hexc("#f3cd75")
    px[5, 0] = outline
    return img


def map_poi():
    """10x10: the round gold "!" sign in the corner of an open point of interest's tile (MapScene)."""
    img = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    px = img.load()
    outline = (28, 20, 14, 255)
    face, shade, light = "#f3cd75", "#c9952f", "#fff1c2"
    for y in range(10):
        for x in range(10):
            dx, dy = x - 4.5, y - 4.5
            r = (dx * dx + dy * dy) ** 0.5
            if r <= 5.0:
                px[x, y] = outline
            if r <= 4.0:
                px[x, y] = hexc(shade) if dx + dy > 2.5 else hexc(face)
    px[3, 2] = hexc(light)
    px[2, 3] = hexc(light)
    for y in (2, 3, 4, 5, 7):
        px[4, y] = outline
        px[5, y] = outline
    return img


SEA = [hexc(c) for c in (worldland.SEA[0], worldland.SEA[2], worldland.SEA[5])]  # the map's own deep sea, and a glint
# The edge of the world (Core's WorldEdge): RIM tiles past each side of the map; The Crack's rows in the east wall.
RIM, CRACK = 4, (20, 23)
ICE = [hexc(c) for c in ("#5d86a6", "#8fb4cc", "#bcd8e8", "#dcedf6", "#f4fbff")]  # crack .. highlight
FIRMAMENT = [hexc(c) for c in ("#070b1c", "#0c1630", "#16244a", "#243a6a")]  # far .. near the wall


def world_rim():
    """Art/Ui/world_rim: the map plus RIM tiles on every side, 10 px a tile, transparent over the map itself. The ice
    wall rings the map on the ring of tiles just outside it (its jagged foot juts a few px in, with a shadow); past it
    the firmament, a starry glass dome. The Crack: open sea through the east wall that runs into the sky."""
    rows = grid()
    cols, nrows = len(rows[0]), len(rows)
    W, H = (cols + 2 * RIM) * T, (nrows + 2 * RIM) * T
    x0, y0, x1, y1 = RIM * T, RIM * T, (RIM + cols) * T, (RIM + nrows) * T
    gap0, gap1 = y0 + CRACK[0] * T, y0 + (CRACK[1] + 1) * T
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    for y in range(H):
        for x in range(W):
            d = max(x0 - x, x - (x1 - 1), y0 - y, y - (y1 - 1), 0)  # px outside the map
            east = x >= x1
            if d == 0:
                inside = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
                if x >= x1 - 8 and gap0 <= y < gap1:
                    continue  # the sea runs on through The Crack
                jag = noise(x, y, 4, 3) * 5 + (2 if _hash(x // 3, y // 3, 9) > 0.7 else 0)
                if inside >= jag + 3:
                    continue
                if inside >= jag:  # the wall's shadow on the land or sea at its foot
                    px[x, y] = (8, 16, 30, 120 if inside < jag + 2 else 60)
                    continue
                d = 0
            if east and gap0 <= y < gap1 and d <= 22:  # The Crack: the sea, then a bright line where it meets the sky
                col = SEA[0] if noise(x, y, 4, 61) < 0.6 else SEA[1]  # the same deep sea as the map's
                if _hash(x, y, 62) > 0.97:
                    col = SEA[2]
                if d >= 21:
                    col = hexc("#e8f6ff") if _hash(x, y, 63) > 0.3 else hexc("#9fe0ff")
                elif d >= 19:
                    col = hexc("#9fe0ff") if _hash(x, y, 64) > 0.5 else hexc("#588ca8")
                px[x, y] = col
                continue
            if east and d <= 11 and (gap0 - 3 <= y < gap0 or gap1 <= y < gap1 + 3):
                px[x, y] = ICE[4]  # the Crack's sunlit faces
                continue
            if d <= 11:  # the wall, a tile and a bit thick, brighter on its inner (sunlit) face
                n = noise(x, y, 5, 11) * 0.6 + noise(x, y, 2, 12) * 0.4
                k = min(4, max(0, int(n * 3 + (1 - d / 11) * 2.2)))
                along = y if max(x0 - x, x - (x1 - 1), 0) >= max(y0 - y, y - (y1 - 1), 0) else x
                if _hash(along // 2, 0, 21) > 0.86 and 2 < d < 10:  # cracks running along it
                    k = 0 if _hash(along, d, 22) > 0.3 else 1
                if d in (4, 8) and _hash(x + y, d, 23) > 0.55:  # ledges
                    k = max(0, k - 1)
                if d <= 1:
                    k = 4 if _hash(x, y, 24) > 0.5 else 3
                px[x, y] = hexc("#9fe0ff") if d >= 10 else ICE[k]
                continue
            f = min(1.0, (d - 11) / 28)  # the firmament: darker further out
            col = FIRMAMENT[3] if f < 0.12 else FIRMAMENT[2] if f < 0.35 else FIRMAMENT[1] if f < 0.75 else FIRMAMENT[0]
            if f < 0.35 and _hash(x, y, 31) < 0.25:
                col = FIRMAMENT[2] if col == FIRMAMENT[3] else FIRMAMENT[1]
            if (x + y) % 90 < 2 and noise(x, y, 14, 33) > 0.55:
                col = hexc("#5a78b0")  # glass glints
            if d == 16 and _hash(x, y, 34) > 0.25:
                col = hexc("#3e5c96")  # the dome's seam
            s = _hash(x, y, 35)
            if s > 0.993:
                col = hexc("#fff6d8")
            elif s > 0.985:
                col = hexc("#9db4e8")
            px[x, y] = col
    rnd = random.Random(7)
    for _ in range(40):  # a few bigger stars
        side = rnd.randrange(4)
        x = rnd.randrange(W) if side < 2 else (rnd.randrange(2, 22) if side == 2 else rnd.randrange(W - 22, W - 2))
        y = (rnd.randrange(2, 22) if side == 0 else rnd.randrange(H - 22, H - 2)) if side < 2 else rnd.randrange(H)
        for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + ox < W and 0 <= y + oy < H:
                px[x + ox, y + oy] = hexc("#fff6d8") if (ox, oy) == (0, 0) else hexc("#b8c8f0")
    return img


def world_sky():
    """Art/Ui/world_sky: the far firmament past world_rim's edge, a seamless 180x180 tile (MapScene repeats it out to
    the card's edges when zoomed right out)."""
    S = 180
    img = Image.new("RGBA", (S, S), FIRMAMENT[0])
    px = img.load()
    for y in range(S):
        for x in range(S):
            if (x + y) % 90 < 2 and _hash(x // 15, y // 15, 33) > 0.72:
                px[x, y] = hexc("#5a78b0")  # glass glints
            s = _hash(x, y, 36)
            if s > 0.993:
                px[x, y] = hexc("#fff6d8")
            elif s > 0.985:
                px[x, y] = hexc("#9db4e8")
    rnd = random.Random(11)
    for _ in range(8):  # a few bigger stars
        x, y = rnd.randrange(S), rnd.randrange(S)
        for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            px[(x + ox) % S, (y + oy) % S] = hexc("#fff6d8") if (ox, oy) == (0, 0) else hexc("#b8c8f0")
    return img


def build_map(d):
    os.makedirs(d, exist_ok=True)
    world = worldland.World(grid())
    world.map().save(os.path.join(d, "world_map.png"), optimize=True)
    with open(os.path.join(d, "world_trail.txt"), "w", newline="\n") as f:
        f.write(worldareas.trail(world))
    sites = os.path.join(os.path.dirname(d), "Sites")
    os.makedirs(sites, exist_ok=True)
    for poi, img in world.sites().items():
        img.save(os.path.join(sites, poi + ".png"))
    world_rim().save(os.path.join(d, "world_rim.png"))
    world_sky().save(os.path.join(d, "world_sky.png"))
    map_marker().save(os.path.join(d, "map_marker.png"))
    map_poi().save(os.path.join(d, "map_poi.png"))


def build():
    build_map(os.path.join(ART, "Ui"))
