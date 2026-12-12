"""Cartography's world map (Art/Ui/world_map): pixel terrain painted from the grid in Core's WorldMap, 10 px a tile.

The grid is read from Assets/Scripts/Core/Skills/Cartography.cs, so the picture can't drift from the rules: each tile
is painted as its terrain, with the borders between land wobbled by noise so they read as natural edges rather than
squares, then features on top (trees, peaks, rivers, the lake isle's cave, the tower). Only Pillow and the standard
library. Also the map marker (Art/Ui/map_marker): the surveyor's pennant on the tile being surveyed.
"""

import math
import os
import random
import re

from PIL import Image

from .core import ART, hexc

T = 10  # px per tile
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


def fbm(x, y, cell, seed, octaves=3):
    t, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        t += amp * noise(x, y, max(1.0, cell / (2 ** o)), seed + o)
        tot += amp
        amp *= 0.5
    return t / tot


# Ground colours per terrain: base, light, dark. W/I/L/U are water or isles, painted on their own below.
PAL = {
    "G": ("#688c48", "#70964e", "#608242"),
    "A": ("#9caa5c", "#b2a058", "#8c9c50"),
    "F": ("#406c3a", "#48763e", "#386034"),
    "P": ("#2c5030", "#325a34", "#26462a"),
    "M": ("#5c6c46", "#546440", "#64724a"),
    "C": ("#a08458", "#aa8c5c", "#947a52"),
    "H": ("#8a945c", "#949e62", "#7e8854"),
    "X": ("#4e4664", "#463e5c", "#564e6e"),
    "S": ("#e2e8ec", "#ecf0f2", "#d6dee4"),
    "T": ("#968060", "#a08866", "#8c785a"),
    "R": ("#688c48", "#70964e", "#608242"),  # river tiles are grassland with the river drawn through
    "K": ("#708c50", "#7a9656", "#647e48"),
    "Z": ("#6a7a5c", "#748462", "#5e6e54"),
    "I": ("#708c50", "#7a9656", "#647e48"),
}
SEA = (hexc("#16324c"), hexc("#1e4260"), hexc("#2c5c7c"), hexc("#588ca8"))  # deep, mid, shallow, surf
LAKE = (hexc("#28546f"), hexc("#34688a"), hexc("#6096aa"))
WATERISH = set("WLU")


def world_map():
    rows = grid()
    cols, nrows = len(rows[0]), len(rows)
    w, h = cols * T, nrows * T
    rnd = random.Random(11)

    def terr_at(x, y):
        c, r = int(x // T), int(y // T)
        if c < 0 or r < 0 or c >= cols or r >= nrows:
            return "W"
        return rows[r][c]

    # Each pixel takes the terrain of a point nudged by noise, so tile edges wobble (by up to ~3 px).
    bio = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx = (fbm(x, y, 11, 101) - 0.5) * 13 + (noise(x, y, 3, 303) - 0.5) * 3
            dy = (fbm(x, y, 11, 202) - 0.5) * 13 + (noise(x, y, 3, 404) - 0.5) * 3
            own = terr_at(x, y)
            moved = terr_at(x + dx, y + dy)
            # Keep the shapes of water features that matter to the rules near their tiles: never let the sea
            # into a tower-isle or lake-isle tile's middle, and keep town whole.
            if own in "TZK" and 2 <= x % T <= 7 and 2 <= y % T <= 7:
                moved = own
            # Water stays where the rules put it (sea, lake), so coasts wobble less than land borders.
            if (moved in WATERISH) != (own in WATERISH) and abs(dx) + abs(dy) > 6:
                moved = own
            bio[y][x] = moved

    def is_water(t):
        return t in WATERISH

    # Distance to land for water pixels (small, so a capped brute-force search is fine).
    def near_land(x, y, r):
        for yy in range(max(0, y - r), min(h, y + r + 1)):
            for xx in range(max(0, x - r), min(w, x + r + 1)):
                if not is_water(bio[yy][xx]) and (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    return True
        return False

    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = bio[y][x]
            tex = fbm(x, y, 5, 77, 2)
            if t == "W" or t == "U":
                col = SEA[0]
                if near_land(x, y, 6):
                    col = SEA[1]
                if near_land(x, y, 3):
                    col = SEA[2]
                if near_land(x, y, 1):
                    col = SEA[3]
                if t == "U":
                    col = SEA[2] if tex > 0.45 else SEA[3]
                px[x, y] = col
                continue
            if t == "L":
                px[x, y] = LAKE[2] if near_land(x, y, 1) else LAKE[0] if not near_land(x, y, 3) else LAKE[1]
                continue
            base, light, dark = (hexc(c) for c in PAL[t])
            g = _hash(x, y, 5)
            col = dark if tex < 0.42 else light if tex > 0.6 else base
            if g < 0.08:
                col = dark
            elif g > 0.94:
                col = light
            px[x, y] = col

    # Soften land borders: near one, some pixels take the colour a step or two away.
    src = img.copy().load()
    for y in range(h):
        for x in range(w):
            t = bio[y][x]
            if t in WATERISH or _hash(x, y, 31) > 0.45:
                continue
            ox, oy = int(_hash(x, y, 41) * 5) - 2, int(_hash(x, y, 43) * 5) - 2
            xx, yy = min(w - 1, max(0, x + ox)), min(h - 1, max(0, y + oy))
            n = bio[yy][xx]
            if n != t and n not in WATERISH and n not in "TR" and t not in "TR":
                px[x, y] = src[xx, yy]

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = hexc(c) if isinstance(c, str) else c

    def tiles(letter):
        return [(c, r) for r in range(nrows) for c in range(cols) if rows[r][c] == letter]

    def spots(letter, per_tile, margin=1):
        """Random points inside each tile of a terrain (not too near its edge)."""
        out = []
        for c, r in tiles(letter):
            for _ in range(per_tile):
                out.append((c * T + rnd.randint(margin, T - 1 - margin), r * T + rnd.randint(margin + 1, T - 1 - margin)))
        return sorted(out, key=lambda p: p[1])

    # Sand on every coast (land next to sea).
    for y in range(h):
        for x in range(w):
            t = bio[y][x]
            if t in WATERISH or t in "TS":
                continue
            for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= xx < w and 0 <= yy < h and bio[yy][xx] in "WU":
                    px[x, y] = hexc("#d6c48c")
                    break
    # Lake shore: reeds and pale sand.
    for y in range(h):
        for x in range(w):
            if bio[y][x] not in WATERISH and any(0 <= xx < w and 0 <= yy < h and bio[yy][xx] == "L"
                                                 for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                px[x, y] = hexc("#c4b680") if _hash(x, y, 9) > 0.3 else hexc("#8a944e")

    # Farmland: furrows.
    for c, r in tiles("A"):
        for y in range(r * T, r * T + T):
            for x in range(c * T, c * T + T):
                if bio[y][x] == "A" and y % 3 == 0:
                    put(x, y, "#808c46" if (x // 5) % 2 else "#a8925a")
    # Marsh: dark pools and the odd light.
    for x, y in spots("M", 3):
        for dx in (-1, 0, 1):
            put(x + dx, y, "#3c6878")
        put(x, y - 1, "#aaa460")
    for x, y in spots("M", 1)[::4]:
        put(x, y, "#ffe28a")
    # River: a channel through the middle of each river tile, joined to river, lake and sea neighbours.
    water = "#5090b8"
    for c, r in tiles("R"):
        cx, cy = c * T + 4, r * T + 4
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nc, nr = c + dc, r + dr
            if not (0 <= nc < cols and 0 <= nr < nrows and rows[nr][nc] in "RLW"):
                continue
            reach = T // 2 + 1 if rows[nr][nc] == "R" else T + 2  # to the halfway point, or on into open water
            sign = 1 if (dc + dr) > 0 else -1
            for k in range(reach + 1):
                # Bends: the channel swings across the line between tile centres (the same swing from both
                # ends meets in the middle).
                along = k if sign > 0 else T - k
                off = int(round(1.6 * math.sin((along + (c if dr else r) * 3) * math.pi / T * 2)))
                x, y = cx + dc * k + (off if dr else 0), cy + dr * k + (off if dc else 0)
                for wx, wy in ((0, 0), (1, 0), (0, 1)):
                    put(x + wx, y + wy, water)
    # Copper hills: ridges and mine mouths.
    for x, y in spots("C", 2, 2):
        for dx in range(-2, 3):
            put(x + dx, y, "#7a6240")
        for dx in range(-1, 2):
            put(x + dx, y - 1, "#bea06e")
    for c, r in tiles("C")[::2]:
        put(c * T + 5, r * T + 6, "#1a1410")
        put(c * T + 6, r * T + 6, "#1a1410")
    # Troll hills: bumps and boulders.
    for x, y in spots("H", 2, 2):
        for dx in range(-2, 3):
            put(x + dx, y, "#6e7648")
        for dx in range(-1, 2):
            put(x + dx, y - 1, "#a8b074")
    for x, y in spots("H", 1, 2):
        put(x, y, "#828278")
        put(x + 1, y, "#646460")
        put(x, y - 1, "#a0a096")
    # Crater: a dark bowl with glass glints.
    crater = tiles("X")
    if crater:
        cx = sum(c for c, _ in crater) * T / len(crater) + 5
        cy = sum(r for _, r in crater) * T / len(crater) + 5
        rx, ry = 4.5 + 4 * (max(c for c, _ in crater) - min(c for c, _ in crater)), 4.0
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d < 0.6:
                    put(x, y, "#3e3652" if (x + y) % 3 else "#605478")
                elif d < 0.85:
                    put(x, y, "#9a8468")
                elif d < 1.0:
                    put(x, y, "#b4a080")
        for dx, dy in ((-3, 0), (2, -1), (0, 1), (4, 1)):
            put(int(cx) + dx, int(cy) + dy, "#dcd0ff")
    # Trees and pines.
    for x, y in spots("F", 5):
        for dx, dy, col in ((0, -2, "#56864a"), (-1, -1, "#28502a"), (0, -1, "#56864a"), (1, -1, "#28502a"),
                            (-1, 0, "#28502a"), (0, 0, "#28502a"), (1, 0, "#28502a"), (0, 1, "#4a3424")):
            put(x + dx, y + dy, col)
    for x, y in spots("P", 5):
        for dx, dy, col in ((0, -3, "#284e2c"), (0, -2, "#224226"), (-1, -1, "#1e3c22"), (0, -1, "#284e2c"), (1, -1, "#1e3c22"),
                            (-1, 0, "#1a341e"), (0, 0, "#224226"), (1, 0, "#1a341e"), (0, 1, "#4a3424")):
            put(x + dx, y + dy, col)
    for x, y in spots("G", 1)[::5]:
        for dx, dy, col in ((0, -1, "#60904a"), (-1, 0, "#345c30"), (0, 0, "#345c30"), (1, 0, "#345c30"), (0, 1, "#4a3424")):
            put(x + dx, y + dy, col)
    # Whitepeaks: snowy mountains.
    for x, y in spots("S", 1, 2):
        hgt = rnd.choice((4, 5, 6))
        for dy in range(hgt):
            for dx in range(-dy, dy + 1):
                col = "#827c74" if dx < 0 else "#645e58"
                if dy < hgt // 2:
                    col = "#f8fafc" if dx <= 0 else "#d6dee6"
                put(x + dx, y - hgt + dy + 1, col)
    # Town: walls and red roofs.
    for c, r in tiles("T"):
        for x, y in ((c * T + 2, r * T + 3), (c * T + 6, r * T + 2), (c * T + 3, r * T + 7), (c * T + 7, r * T + 6)):
            for dx in range(3):
                put(x + dx, y, "#9c4a33")
            put(x, y + 1, "#c9a679")
            put(x + 1, y + 1, "#3b2a1d")
            put(x + 2, y + 1, "#c9a679")
    # Sunken coast: drowned ruins.
    for c, r in tiles("U"):
        for x, y in ((c * T + 2, r * T + 3), (c * T + 6, r * T + 6), (c * T + 4, r * T + 8)):
            put(x, y, "#969488")
            put(x, y + 1, "#5a5850")
    # Lake isle: a rocky mound with the cave mouth in the middle tile.
    isle = tiles("K")
    if isle:
        mx = sum(c for c, _ in isle) * T // len(isle) + 5
        my = sum(r for _, r in isle) * T // len(isle) + 5
        for y in range(my - 5, my + 4):
            for x in range(mx - 7, mx + 8):
                rr = ((x - mx) / 6.5) ** 2 + ((y - my) / 4.2) ** 2
                if rr < 1:
                    put(x, y, "#58544e" if rr > 0.7 else "#968f86" if x < mx else "#706c64")
        for dx, dy in ((-1, 0), (0, 0), (1, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (0, -1)):
            put(mx + dx, my + dy, "#120e0c")
    # Tower isle: sand rim and the tower, lit windows and a beacon on top.
    tower = tiles("Z")
    if tower:
        c, r = tower[len(tower) // 2]
        tx, ty = c * T + 5, r * T + 7
        for y in range(ty - 12, ty + 2):
            for dx in range(-2, 3):
                col = "#b0aa9e" if dx < 0 else "#7c766e" if dx > 0 else "#969086"
                if (y + (dx > 0)) % 4 == 0:
                    col = "#6a655e"
                put(tx + dx, y, col)
        for dx in (-3, -1, 1, 3):
            put(tx + dx, ty - 13, "#9c968c")
        for y in (ty - 9, ty - 5):
            put(tx, y, "#ffd66e")
        put(tx, ty - 14, "#ffec96")
        put(tx, ty + 1, "#1e1612")
    # Wave flecks out at sea.
    for _ in range(220):
        x, y = rnd.randrange(w - 3), rnd.randrange(h)
        if bio[y][x] == "W" and bio[y][x + 2] == "W" and not near_land(x, y, 5):
            put(x, y, SEA[1])
            put(x + 1, y, SEA[1])
    return img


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


def map_poi(done=False):
    """10x10, one map tile: a point of interest's round sign. Gold with a "!" while there's something to find;
    faded with a tick once explored (MapScene)."""
    img = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    px = img.load()
    outline = (28, 20, 14, 255)
    face, shade, light = (("#8d8576", "#6b6458", "#b3aa98") if done else ("#f3cd75", "#c9952f", "#fff1c2"))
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
    if done:
        for x, y in ((2, 5), (3, 6), (4, 7), (5, 6), (6, 5), (7, 4), (7, 3)):
            px[x, y] = outline
    else:
        for y in (2, 3, 4, 5):
            px[4, y] = outline
            px[5, y] = outline
        px[4, 7] = outline
        px[5, 7] = outline
    return img


def build_map(d):
    os.makedirs(d, exist_ok=True)
    world_map().save(os.path.join(d, "world_map.png"))
    map_marker().save(os.path.join(d, "map_marker.png"))
    map_poi().save(os.path.join(d, "map_poi.png"))
    map_poi(True).save(os.path.join(d, "map_poi_done.png"))


def build():
    build_map(os.path.join(ART, "Ui"))
