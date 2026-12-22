"""Detailed world map (mockup): the game's own grid (Core's WorldMap) painted at 32 px a tile instead of 10.

Every tile keeps its terrain (tile centres never change), so rules and clicks are untouched; only the picture is new.
Writes detailed_world.png (1920x1440). Needs Pillow and numpy. Takes about 20 seconds.
"""
import math, os, random, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "..", "..", "Assets", "Scripts", "Core", "Skills", "Cartography.cs")
P = 32
src = open(CORE, encoding="utf-8").read()
ROWS = re.findall(r'"([A-Z]+)"', re.search(r"static readonly string\[\] grid =\s*\{(.*?)\};", src, re.S).group(1))
C, R = len(ROWS[0]), len(ROWS)
W, H = C * P, R * P
rnd = random.Random(5)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
at = lambda c, r: ROWS[r][c] if 0 <= c < C and 0 <= r < R else "W"
home = lambda c, r: (20 + c, 15 + r)
tiles = lambda ch: [(c, r) for r in range(R) for c in range(C) if ROWS[r][c] == ch]


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def white(seed):
    return np.random.default_rng(seed).random((H, W), np.float32)


def noise(cell, seed):
    g = np.random.default_rng(seed).random((int(H / cell) + 5, int(W / cell) + 5)).astype(np.float32)
    gx, gy = np.arange(W, dtype=np.float32) / cell + 1, np.arange(H, dtype=np.float32) / cell + 1
    x0, y0 = gx.astype(int), gy.astype(int)
    fx, fy = gx - x0, (gy - y0)[:, None]
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[:, x0] * (1 - fx) + g[:, x0 + 1] * fx  # across, then down
    return a[y0] * (1 - fy) + a[y0 + 1] * fy


def fbm(cell, seed, o=3):
    t, a, s = 0, 1.0, 0
    for i in range(o):
        t = t + a * noise(max(1.5, cell / 2 ** i), seed * 31 + i)
        s += a
        a *= .5
    return t / s


def blend(ch):
    """How much of a terrain is around each pixel (1 at its tiles' centres), eased between tile centres."""
    m = np.array([[1.0 if t in ch else 0.0 for t in row] for row in ROWS], np.float32)
    m = np.pad(m, 1, mode="edge")
    gx, gy = (XX + .5) / P + .5, (YY + .5) / P + .5
    x0, y0 = np.clip(gx.astype(int), 0, C), np.clip(gy.astype(int), 0, R)
    fx, fy = gx - x0, gy - y0
    return (m[y0, x0] * (1 - fx) + m[y0, x0 + 1] * fx) * (1 - fy) + (m[y0 + 1, x0] * (1 - fx) + m[y0 + 1, x0 + 1] * fx) * fy


def dist(mask, n):
    """Rough distance (px, up to n) from every pixel to the nearest one in mask."""
    d = np.where(mask, 0, n + 1).astype(np.float32)
    for _ in range(n):
        p = np.pad(d, 1, mode="edge")
        a = np.minimum(np.minimum(p[:-2, 1:-1], p[2:, 1:-1]), np.minimum(p[1:-1, :-2], p[1:-1, 2:])) + 1
        b = np.minimum(np.minimum(p[:-2, :-2], p[:-2, 2:]), np.minimum(p[2:, :-2], p[2:, 2:])) + 1.414
        d = np.minimum(d, np.minimum(a, b))
    return d


# ---- which terrain each pixel is ----
LAND, WATER = "GAFPMCHXSTRKZI", "WLU"
wob = (fbm(26, 1, 4) - .5) * .85
land = blend(LAND) + wob > .5
own = np.array([[c for c in row] for row in ROWS]).repeat(P, 0).repeat(P, 1)
mid = (np.abs(XX % P - 15.5) < 5) & (np.abs(YY % P - 15.5) < 5)  # a tile's centre is always its own terrain
land = np.where(mid, np.isin(own, list(LAND)), land)


def pick(chars, where, amp):
    best, out = np.full((H, W), -9, np.float32), np.full((H, W), chars[0])
    for i, ch in enumerate(chars):
        near = blend("GR" if ch == "G" else ch)  # river tiles are grassland
        v = np.where(near > .02, near + (fbm(22, 40 + i, 4) - .5) * amp + (.14 if ch == "T" else 0), -8 + near)
        better = v > best
        best, out = np.where(better, v, best), np.where(better, ch, out)
    return out


landT = "GAFPMCHXSTKZI"
terr = np.where(land, pick(landT, land, .9), pick(WATER, ~land, .7))
terr = np.where(mid & (own != "R"), own, terr)
is_ = lambda s: np.isin(terr, list(s))
land = is_(landT)
toLand, toWater = dist(land, 60), dist(~land, 26)
toSea = dist(is_("WU"), 14)
rand, rand2 = white(9), white(10)
img = np.zeros((H, W, 3), np.float32)
blocked = np.zeros((H, W), bool)  # no trees here


def tone(mask, v, cols, dither=.06):
    """Fill a mask with a ramp of flat colours, picked by v (0..1) with a little dither between steps."""
    k = np.clip((v + (rand - .5) * dither) * len(cols), 0, len(cols) - 1).astype(int)
    img[mask] = np.array([rgb(c) for c in cols])[k][mask]


# ---- water ----
swell = fbm(60, 3, 3)
depth = np.clip((toLand + (swell - .5) * 26) / 58, 0, 1)
tone(is_("W"), 1 - depth, ["#132c45", "#15304a", "#18364f", "#1b3d59", "#204866", "#285876", "#346c8a", "#4682a0"], .035)
# short swell lines, thinning out to sea
rip = np.sin((YY + noise(18, 5) * 14) * 2 * math.pi / 9)
sea = is_("W")
img[sea & (rip > .93) & (noise(14, 6) > .66) & (toLand > 9)] += np.array([10, 16, 20])
for d0, seed, a in ((4.5, 7, .75), (9, 8, .45)):  # surf lines that follow the coast
    m = sea & (np.abs(toLand - d0 - (noise(16, seed) - .5) * 3) < .7) & (noise(9, seed + 20) > .36)
    img[m] = img[m] * (1 - a) + rgb("#b8dbe4") * a
img[sea & (toLand <= 1.5)] = rgb("#d5ebee")
tone(is_("U"), fbm(10, 11), ["#2a6680", "#33748c", "#3f869b", "#5199aa", "#68adb8"], .1)
u = is_("U")
img[u & (toLand <= 1.5)] = rgb("#d5ebee")
lake = is_("L")
tone(lake, 1 - np.clip((toLand + (swell - .5) * 6) / 20, 0, 1), ["#205069", "#265c78", "#2e6a88", "#3b7d9a", "#589bb0"], .05)
img[lake & (rip > .9) & (noise(10, 6) > .6)] += np.array([26, 34, 36])
img[lake & (toLand <= 1.5)] = rgb("#8ec3cc")

# ---- ground ----
relief = fbm(38, 12, 4)
lit = np.clip(.5 + (np.roll(relief, (-3, -3), (0, 1)) - np.roll(relief, (3, 3), (0, 1))) * 3.2, 0, 1)  # sun from the top left
mott = .55 * lit + .45 * fbm(9, 13, 2)
GROUND = {
    "G": ["#557a3a", "#5f8641", "#698f48", "#74994f", "#80a457"],
    "F": ["#2f5630", "#355e34", "#3c6838", "#44713d", "#4e7b42"],
    "P": ["#1f3f28", "#24472c", "#294f30", "#305735", "#37603a"],
    "M": ["#47573a", "#506040", "#596946", "#63724a", "#6f7c50"],
    "C": ["#8a6640", "#997249", "#a77f52", "#b48c5c", "#c19b69"],
    "H": ["#74804a", "#808b52", "#8b965a", "#97a162", "#a5ad6c"],
    "X": ["#3a3150", "#423859", "#4a4063", "#54496f", "#5f547c"],
    "S": ["#bccbd8", "#ccd8e2", "#dbe4eb", "#e8eef2", "#f5f8fa"],
    "T": ["#8c7353", "#977d5a", "#a28762", "#ac916a", "#b69b73"],
    "K": ["#5d7c42", "#67874a", "#719151", "#7b9b58", "#86a55f"],
    "Z": ["#5b6a50", "#657458", "#6f7e60", "#7a8969", "#869473"],
    "I": ["#5d8044", "#698c4b", "#759752", "#81a25a", "#8dad63"],
    "A": ["#7f9148", "#8a9a4e", "#94a254", "#9eaa5a", "#a8b262"]}
for ch, ramp in GROUND.items():
    tone(terr == ch, mott, ramp, .16)
# fray the borders between lands
ox, oy = ((white(21) * 9).astype(int) - 4), ((white(22) * 9).astype(int) - 4)
yy, xx = np.clip(YY.astype(int) + oy, 0, H - 1), np.clip(XX.astype(int) + ox, 0, W - 1)
swap = land & land[yy, xx] & (terr[yy, xx] != terr) & (rand < .5) & ~is_("T") & (terr[yy, xx] != "T")
img = np.where(swap[..., None], img[yy, xx], img)
# grass blades and flowers
g = is_("GKI") & (rand2 > .955)
img[g] = rgb("#8fb463"); img[np.roll(g, 1, 0) & is_("GKI")] = rgb("#567a3a")
fl = is_("G") & (noise(20, 30) > .72) & (rand2 < .02)
for i, col in enumerate(("#f0e6b8", "#e9c95a", "#d98a9c")):
    img[fl & (white(31) * 3 // 1 == i)] = rgb(col)

# fields: a crooked patchwork of crops with hedges between
fa = is_("A")
wx, wy = XX + (noise(50, 33) - .5) * 22, YY + (noise(50, 34) - .5) * 22
fu, fv = wx * .96 + wy * .28, wy * .96 - wx * .28
fw = 21
col_ = (fu // fw).astype(int)
off = np.random.default_rng(3).integers(0, 14, 400)[col_ % 400]
row_ = ((fv + off) // 16).astype(int)
crop = np.random.default_rng(4).integers(0, 6, (400, 400))[col_ % 400, row_ % 400]
du, dv = fu % fw, (fv + off) % 16
CROPS = [("#d8b654", "#c09a40", "v", 3), ("#7f9b45", "#6a8639", "u", 4), ("#8f6a44", "#7a5838", "v", 3), ("#e2c873", "#cfb05a", "u", 3), ("#93a950", "#7f9445", "v", 4), ("#a47f4e", "#6f8f42", "u", 4)]
for i, (a, b, ax, st) in enumerate(CROPS):
    m = fa & (crop == i)
    line = ((dv if ax == "v" else du) // 1 % st) < 1
    img[m] = rgb(a); img[m & line] = rgb(b)
    img[m & (rand > .93)] *= 1.07
hedge = fa & ((du < 1.6) | (dv < 1.6)) & (rand2 > .12)
img[hedge] = rgb("#4c6a34"); img[hedge & (rand > .6)] = rgb("#628244")
img[fa & (np.roll(hedge, 1, 0)) & ~hedge] *= .82

# marsh pools
ma = is_("M")
pool = fbm(13, 35, 3) + (noise(50, 36) - .5) * .16
pm = ma & (toWater > 3)
img[pm & (pool > .585)] = rgb("#6f7a48"); img[pm & (pool > .6)] = rgb("#2c4f50")
deep = pm & (pool > .625)
img[deep] = rgb("#355f63"); img[pm & (pool > .67)] = rgb("#417277")
img[deep & (rip > .93) & (noise(9, 43) > .62)] = rgb("#6d9a98")
img[deep & (rand2 > .985)] = rgb("#7da052")
blocked |= pm & (pool > .59)

# snow: blue drift lines; crater: a rim, a slope and a cracked glowing floor
sn = is_("S")
img[sn & (np.abs(fbm(22, 37, 2) - .5) < .012)] = rgb("#a9bdce")
cr = is_("X")
dx = dist(~cr, 22)
img[cr & (dx <= 4)] = rgb("#a08a72"); img[cr & (dx <= 4) & (rand > .6)] = rgb("#bba58a")
img[cr & (dx <= 1.5)] = rgb("#6e5f56"); img[cr & (dx > 4) & (dx <= 8)] = rgb("#2a2239")
crack = cr & (dx > 8) & (np.abs(fbm(13, 38, 2) - .5) < .018)
img[np.roll(crack, 1, 0) & cr & (dx > 8)] = rgb("#8a6fd0"); img[crack] = rgb("#d9c8ff")
blocked |= cr

# coasts: beach on low land, cliffs where high land drops south into the sea
low, high = is_("GAFMTKIC"), is_("HSPZX")
bw = 2.2 + noise(24, 39) * 4.5
b = low & (toSea <= bw)
img[b] = rgb("#dcc88f"); img[b & (rand > .8)] = rgb("#e9d9a6"); img[b & (toSea <= 1.5)] = rgb("#bda571")
edge = low & (toSea > bw) & (toSea <= bw + 1.2)
img[edge] *= .84
for k in range(1, 8):
    m = high & np.roll(is_("WU"), -k, 0)
    m[-8:] = False
    f = rgb("#6b5d50") if k < 6 else rgb("#94836f")
    img[m & (k <= 5 + (rand2 > .5))] = f
face = high & np.any([np.roll(is_("WU"), -k, 0) for k in range(1, 7)], 0)
img[face & (noise(2.5, 41) > .6)] = rgb("#54483e"); img[face & (noise(3, 42) > .72)] = rgb("#86766a")
rock = high & (toSea <= 2) & ~face
img[rock] = rgb("#8d8478")
sh = lambda s: is_(s) & (dist(lake, 3) <= 2.4)
m = sh("GAFMCHK"); img[m] = rgb("#bfae78"); img[m & (rand > .66)] = rgb("#7f8c4a")
blocked |= land & (toWater <= 4)

# ---- lines: rivers and roads ----
def spline(pts, step=.5):
    pts = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (np.array(p, float) for p in pts[i - 1:i + 3])
        n = max(2, int(np.hypot(*(p2 - p1)) / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out


def stamp(mask, pts, r0, r1):
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / len(pts)
        x0, x1, y0, y1 = int(x - r - 1), int(x + r + 2), int(y - r - 1), int(y + r + 2)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        yy_, xx_ = np.mgrid[y0:y1, x0:x1]
        mask[y0:y1, x0:x1] |= (xx_ - x) ** 2 + (yy_ - y) ** 2 <= r * r


ctr = lambda c, r, j=0, s=0: (c * P + 16 + (random.Random(c * 97 + r * 13 + s).random() - .5) * j, r * P + 16 + (random.Random(c * 31 + r * 71 + s).random() - .5) * j)


def meander(cells, j, s=0):
    """Through the tiles, with a bend between each pair."""
    pts = [ctr(*cells[0], j, s)]
    for i in range(1, len(cells)):
        a, b_ = np.array(pts[-1]), np.array(ctr(*cells[i], j, s))
        d = b_ - a
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) + .01)
        pts += [tuple((a + b_) / 2 + n * (5 if i % 2 else -5) * (j / 12)), tuple(b_)]
    return pts


river = np.zeros((H, W), bool)
main = [(35, 17), (35, 18), (35, 19), (35, 20), (35, 21), (35, 22), (35, 23), (36, 23), (37, 24), (38, 24), (39, 24)]
stamp(river, spline(meander(main, 12)), 1.6, 4.6)
stamp(river, spline(meander([(37, 19), (36, 19), (35, 20)], 10)), 1.1, 2.0)
stamp(river, spline(meander([(34, 21), (35, 22)], 8)), 1.1, 1.8)
river &= land
rd = dist(~river, 6); nr = dist(river, 4)
img[land & ~river & (nr <= 1.5) & ~is_("S")] = rgb("#8d8a55"); img[river] = rgb("#3f7fa6"); img[river & (rd > 2)] = rgb("#5596ba")
img[river & (rd > 1) & (rip > .8) & (rand2 > .35)] = rgb("#a5d0dd")
blocked |= dist(river, 6) <= 5

SITES = {"post": home(4, 12), "shack": home(7, 10), "barn": home(12, 11), "watch": home(12, 10), "mill": home(15, 6), "falls": home(14, 7), "pits": home(7, 8),
         "barrow": home(17, 9), "shrine": home(4, 7), "troll": home(10, 5), "hermit": home(3, 3), "bell": home(0, 12), "cave": home(10, 7), "star": home(8, 2), "summit": home(12, 2), "tower": home(18, 2)}
if len(sys.argv) > 1: print(SITES)
road = np.zeros((H, W), bool)
TOWN = home(9, 11)
for cells in ([TOWN, (28, 26), (27, 26), (26, 26), (25, 26), SITES["post"]], [(27, 26), SITES["shack"], (27, 24), SITES["pits"]], [TOWN, (30, 26), SITES["barn"], SITES["watch"], (33, 24), (34, 24), (35, 24), (36, 24), SITES["barrow"]],
              [(33, 24), (33, 23), (34, 22), (34, 21), SITES["mill"]]):
    stamp(road, spline(meander(cells, 9, 5)), 1.5, 1.5)
road &= land & ~is_("T")
bridge = road & (dist(river, 2) <= 1.5)
rdE = dist(road, 2)
img[land & (rdE > 0) & (rdE <= 1.2) & ~river] *= .85
img[road & ~river] = rgb("#b99a68"); img[road & (rand > .7) & ~river] = rgb("#a78857")
img[bridge] = rgb("#7a5433"); img[bridge & (XX % 3 < 1)] = rgb("#a87a4c")
blocked |= dist(road, 4) <= 3

# ---- sprites (all lit from the top left, sorted by their foot) ----
objs = []  # (foot y, x, rgba array, shadow width)


def grid_(w, h): return np.zeros((h, w, 4), np.float32)


def dot(a, x, y, c):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
        a[y, x, :3] = rgb(c); a[y, x, 3] = 255


def ascii_(art, key):
    a = grid_(max(len(l) for l in art), len(art))
    for y, l in enumerate(art):
        for x, ch in enumerate(l):
            if ch in key: dot(a, x, y, key[ch])
    return a


def leafy(rs, ramp):
    r = rs.choice((3.6, 4.2, 4.8)); n = 11
    a = grid_(n, 13)
    blobs = [(5, 5, r)] + [(5 + rs.uniform(-2, 2), 5 + rs.uniform(-1.6, 1.6), r * .72) for _ in range(3)]
    for y in range(n):
        for x in range(n):
            if any((x - bx) ** 2 + (y - by) ** 2 <= br * br for bx, by, br in blobs):
                v = (x - 5) * .55 + (y - 5) * .85 + rs.uniform(-1.6, 1.6)
                dot(a, x, y, ramp[0 if v > 2.6 else 1 if v > .4 else 2 if v > -2.4 else 3])
    for y in (10, 11): dot(a, 5, y, "#4a3424") if a[y, 5, 3] == 0 else None
    return a


def pine(rs, ramp, snow=False):
    h = rs.choice((11, 12, 14)); a = grid_(9, h + 2)
    for y in range(h):
        tier = (y % 4) / 4
        w = min(4, int(y / h * 3.6 + tier * 1.3))
        for x in range(4 - w, 5 + w):
            k = 0 if x > 4 + w * .3 else 1 if x > 4 - w * .4 else 2
            if y % 4 == 3 and k: k -= 1
            c = ramp[k]
            if snow and y % 4 < 2 and x <= 4 + w * .2: c = "#eef4f8"
            dot(a, x, y, c)
    dot(a, 4, h, "#4a3424"); dot(a, 4, h + 1, "#38271b")
    return a


def peak(rs, big):
    h = rs.randint(17, 23) if big else rs.randint(10, 14)
    w = int(h * 1.05); a = grid_(2 * w + 1, h + 1)
    lft, rgt = [0.0], [0.0]
    for y in range(h): lft.append(min(w, lft[-1] + rs.uniform(.55, 1.5))); rgt.append(min(w, rgt[-1] + rs.uniform(.55, 1.5)))
    ridge = 0.0
    snowl = h * rs.uniform(.42, .55)
    for y in range(h + 1):
        ridge += rs.uniform(-.75, .8)
        for x in range(int(w - lft[y]), int(w + rgt[y]) + 1):
            d = x - w - ridge
            left = d < 0
            spur = (abs(d) * 1.15 + y * .5 + rs.uniform(0, 1.2)) % 7 < 1.7 and y > 3
            sl = snowl + math.sin(x * 1.3) * 2 + (0 if left else -1)
            if y < sl: c = ("#ffffff" if not spur else "#dfe8ef") if left else ("#b4c5d5" if not spur else "#98acc0")
            else: c = ("#978d83" if not spur else "#7b7168") if left else ("#5f564f" if not spur else "#4b433e")
            dot(a, x, y, c)
    return a


def hill(rs, ramp):
    w, h = rs.randint(7, 11), rs.randint(6, 9); a = grid_(2 * w + 1, h + 1)
    for y in range(h + 1):
        for x in range(2 * w + 1):
            e = ((x - w) / w) ** 2 + ((h - y) / h) ** 2
            if e <= 1:
                v = (x - w) / w * .9 + (y / h - .45) * .5 + rs.uniform(-.13, .13)
                k = 0 if v > .55 else 1 if v > .2 else 2 if v > -.3 else 3
                if e > .86 and x > w: k = 0
                dot(a, x, y, ramp[k])
    return a


rs = random.Random(8)
LEAF = [["#23462a", "#2f5a32", "#417540", "#5d9350"], ["#28492a", "#365f33", "#4b7b41", "#6d9b52"], ["#1f4030", "#2a5538", "#3a6f45", "#549058"]]
AUT = ["#6b4a24", "#8a6430", "#b0863c", "#cda650"]
PINE = [["#14301f", "#1d4029", "#2c5838"], ["#173424", "#22482f", "#356441"]]
S_LEAF = [leafy(rs, r) for r in LEAF for _ in range(5)]
S_AUT = [leafy(rs, AUT) for _ in range(3)]
S_PINE = [pine(rs, r) for r in PINE for _ in range(5)]
S_SNOWP = [pine(rs, PINE[0], True) for _ in range(4)]
S_PEAK, S_PEAKS = [peak(rs, True) for _ in range(14)], [peak(rs, False) for _ in range(10)]
S_HILL = [hill(rs, ["#5f6a3c", "#7c874d", "#99a361", "#b7bf79"]) for _ in range(10)]
S_COP = [hill(rs, ["#69472c", "#8a6240", "#b08455", "#cfa671"]) for _ in range(8)]
S_ROCK = [ascii_(l, {"l": "#b5b0a4", "m": "#8b867b", "d": "#5f5b54"}) for l in ([" ll ", "llmd", "mmdd"], [" l ", "lmd", "mdd"], ["  ll  ", " llmm ", "llmmdd", "mmmddd"])]
S_REED = ascii_(["b   b", "t b t", "t t t", " ttt "], {"b": "#7a5230", "t": "#9aa556"})
S_DEAD = ascii_(["b   b ", " b b b", "  bb  ", "b b   ", " bb   ", "  b   ", "  b   "], {"b": "#4a4034"})
S_CRYS = ascii_(["  l  ", " lw  ", " lm l", "dlmdm", "dmmdm"], {"l": "#c9b3ff", "w": "#ffffff", "m": "#8f74dc", "d": "#5b4899"})
S_PALM = ascii_([" gg gg ", "gdgggdg", "g dtd g", "   t   ", "   t   ", "  t    "], {"g": "#5f9a4a", "d": "#3c6e34", "t": "#7a5736"})
S_COL = ascii_(["www", "lmd", "lmd", "lmd", "sss"], {"w": "#d6d2c2", "l": "#c2beae", "m": "#9d998b", "d": "#706d63", "s": "#cfe7ea"})
S_SHEEP = ascii_(["ww ", "wwk"], {"w": "#efeade", "k": "#3a332c"})


def house(w, wall, roof, dark, thatch=False, lit_=False):
    h = 4; rh = 4; a = grid_(w, rh + h)
    for y in range(rh):
        for x in range(w):
            if x < (rh - 1 - y) // 2 or x >= w - (rh - 1 - y) // 2: continue
            dot(a, x, y, roof if (y + (x if thatch else 0)) % 2 == 0 else dark)
    for x in range(w): dot(a, x, 0, roof) if a[0, x, 3] else None
    for y in range(rh, rh + h):
        for x in range(w): dot(a, x, y, wall if x < w - 2 else "#a08a68")
    dot(a, w // 2, rh + h - 1, "#3b2a1d"); dot(a, w // 2, rh + h - 2, "#3b2a1d")
    dot(a, 1, rh + 1, "#ffd66e" if lit_ else "#4a3a2c")
    return a


def tower(h, w=7, c=("#c2bcae", "#9a9488", "#6c675e"), ruin=False, beacon=False):
    a = grid_(w + 2, h)
    for y in range(h):
        for x in range(1, w + 1):
            if ruin and y < 4 and (x > w * .55 - y): continue
            if y == 0 and x % 2 == 0 and not ruin: continue
            col = c[0] if x <= w * .35 else c[1] if x <= w * .7 else c[2]
            if (y % 4 == 3) and (x + y // 4) % 3: col = c[2] if x > 2 else c[1]
            dot(a, x, y, col)
    if not ruin:
        for x in range(w + 2): dot(a, x, 2, c[1] if x < w * .6 else c[2])
    for y in (6, h // 2 + 2): dot(a, w // 2 + 1, y, "#ffd66e" if beacon else "#2a221b"); dot(a, w // 2 + 1, y + 1, "#ffd66e" if beacon else "#2a221b")
    for y in (h - 1, h - 2, h - 3): dot(a, w // 2 + 1, y, "#241a14")
    return a


def put(x, y, a, shadow=True): objs.append((y, x, a, shadow))


def clear(x, y, r):
    blocked[max(0, int(y - r)):int(y + r), max(0, int(x - r)):int(x + r)] = True


# landmarks: every point of interest gets its own building or feature
def lm(name, a, dx=0, dy=0, r=12):
    x, y = ctr(*SITES[name]); put(x + dx, y + a.shape[0] / 2 + dy, a); clear(x + dx, y + dy, r)


STONE = {"l": "#c0baac", "m": "#97917f", "d": "#69645a", "k": "#17110d", "g": "#6d8c49", "G": "#86a459", "h": "#557239", "w": "#ffffff", "b": "#6a4a2e", "B": "#8d6640", "y": "#ffe28a", "p": "#c9b3ff", "r": "#b0402f", "c": "#d9d2bd", "f": "#cfe7ea"}
lm("post", house(15, "#d2b98c", "#4f7fa3", "#3c6585", lit_=True)); x, y = ctr(*SITES["post"])
put(x + 12, y + 8, ascii_(["rcrcrc", "crcrcr", "b    b", "bBBBBb"], STONE)); put(x - 12, y + 7, ascii_(["BBB", "BbB", "BBB"], STONE))
lm("shack", house(10, "#8d7a5e", "#6b6150", "#564d40", True))
lm("barn", house(14, "#a5493a", "#7d5a3a", "#684a2f"))
lm("watch", tower(19, ruin=True))
mx_, my_ = ctr(*SITES["mill"])  # a watermill: a stone house on the bank, its wheel in the river
bank = int(np.where(river[int(my_)])[0].min())
wheel = grid_(11, 11)
for y in range(11):
    for x in range(11):
        d = math.hypot(x - 5, y - 5)
        if 3.6 <= d <= 5.3: dot(wheel, x, y, "#a5794a" if x + y < 10 else "#6f4d2d")
        elif x == 5 or y == 5 or abs(x - 5) == abs(y - 5): dot(wheel, x, y, "#5a3e26") if d < 4 else None
put(bank - 7, my_ + 7, house(13, "#c9c2b0", "#8a6a48", "#6f5439", lit_=True)); put(bank + 2, my_ + 8, wheel, False); clear(bank - 5, my_, 13)
for i in range(3): put(ctr(*SITES["pits"])[0] - 9 + i * 9, ctr(*SITES["pits"])[1] + 5 * (i % 2) + 3, ascii_([" BBBBB ", "BkkkkkB", "bkkkkkb", " bbbbb "], {"B": "#c49a66", "b": "#6e4d30", "k": "#17100c"}), False)
clear(*ctr(*SITES["pits"]), 12)
lm("barrow", ascii_(["      GGGGGGG      ", "    GGGGGgggggh    ", "   GGGGgggggggghh  ", "  GGGgglllllggghh  ", " GGGgglkkkkklgghhh ", " GGgggmkkkkkdgghhhh", "GGggggmkkkkkdggghhh", "hhhhhhhkkkkkhhhhhhh"],
                     dict(STONE, G="#b3cc78", g="#82a052", h="#3f5b2f")), -10, -12)
lm("shrine", ascii_(["  y  ", " lll ", "lmmmd", " l d ", " lyd ", " l d ", "lmmmd"], STONE), r=9)
lm("troll", ascii_(["     lllm     ", "   llllmmmd   ", "  lllkkkkmmdd ", " lllkkkkkkmdd ", "lllkkykkykkmdd", "llmkkkkkkkkddd"], STONE))
lm("hermit", house(9, "#8d6a48", "#b08f55", "#8f7140", True, True), r=10)
lm("bell", tower(18, 7, ("#a9b8ae", "#82938c", "#5b6b67"), beacon=False), r=10)
lm("cave", ascii_(["       llll       ", "     llllmmmd     ", "   llllmmmmmmdd   ", "  lllmmkkkkmmmdd  ", " lllmmkkkkkkmmddd ", "lllmmkkkkkkkkmmddd", "llmmmkkkppkkkmmddd"], STONE), 0, 1, 14)
lm("star", ascii_(["   w   ", "   p   ", " p w p ", "wpwwwpw", " p w p ", "   p   ", "   w   "], STONE))
lm("tower", tower(34, 9, beacon=True), 0, -12, 12)
x, y = ctr(*SITES["summit"]); put(x, y + 12, peak(random.Random(3), True)); put(x + 1, y - 10, ascii_(["brr ", "brrr", "b   ", "b   "], STONE), False); clear(x, y, 15)
x, y = ctr(*SITES["falls"]); clear(x, y, 6)
fy = int(ctr(35, 22, 12)[1])
band = river[fy - 4:fy + 3]; img[fy - 4:fy + 3][band] = rgb("#e8f5f8"); img[fy - 2:fy][river[fy - 2:fy] & (XX[fy - 2:fy] % 2 < 1)] = rgb("#9cc9da")

# town: walls of houses round a square with a well, a chapel, and a quay
tw = is_("T")
occ = []
def town_put(x, y, a, r=7):
    if all(abs(x - q[0]) > r + q[2] - 3 or abs(y - q[1]) > 9 for q in occ): occ.append((x, y, r)); put(x, y, a); return True
sx, sy = 29 * P + 14, 27 * P - 1
img[(((XX - sx) / 13) ** 2 + ((YY - sy) / 8) ** 2 < 1) & tw] = rgb("#c6b48e"); img[(((XX - sx) / 13) ** 2 + ((YY - sy) / 8) ** 2 < 1) & tw & ((XX + YY * 2) % 5 < 1)] = rgb("#a99570")
occ.append((sx, sy + 3, 12))
put(sx, sy + 3, ascii_([" rrr ", "rrrrr", "b   b", "lffml", "lmmmd"], STONE))
town_put(29 * P + 14, 26 * P + 16, np.concatenate([ascii_(["     b     ", "    bbb    ", "     b     "], STONE), house(11, "#e8dfc8", "#4f6f8f", "#3d5874", lit_=True)]), 8)
for _ in range(900):
    x, y = rnd.uniform(28 * P + 4, 31 * P - 4), rnd.uniform(26 * P + 9, 28 * P - 6)
    xi, yi = int(x), int(y)
    if tw[yi, max(0, xi - 5):xi + 6].all() and tw[yi - 6, xi] and toSea[yi, xi] > 5:
        town_put(x, y, house(rnd.choice((8, 9, 10)), "#dcc79c", *rnd.choice((("#b5523a", "#93402d"), ("#c0643f", "#9c4e31"), ("#a54a3a", "#83392d"), ("#8a6a48", "#6f5439"))), lit_=rnd.random() < .5), 5)
clear(29.5 * P, 27 * P, 1)
blocked |= tw
for qx in (28 * P + 20, 30 * P + 6):  # jetties
    col = np.where(sea[:, qx] & (np.arange(H) > 27 * P))[0]
    if len(col):
        q = col[0]; img[q - 3:q + 15, qx:qx + 4] = rgb("#8d6640"); img[q - 3:q + 15:3, qx:qx + 4] = rgb("#6a4a2e"); img[q - 3:q + 15, qx + 4] = rgb("#132c45")
BOAT = ascii_(["   b    ", "   bww  ", "   bwww ", "   bwwww", "   b    ", "BBBBBBBB", " bbbbbb "], STONE)
for bx, by in ((29 * P + 8, 28 * P + 26), (31 * P + 14, 28 * P + 14), (25 * P, 32 * P), (44 * P + 8, 31 * P), (12 * P, 12 * P), (52 * P, 14 * P)): put(bx, by, BOAT, False)


def scatter(ch, step, sprites, keep=1.0, minw=4, jit=.45, sh_=True, cond=None):
    for gy in np.arange(step / 2, H, step):
        for gx in np.arange(step / 2, W, step):
            x, y = gx + rnd.uniform(-jit, jit) * step, gy + rnd.uniform(-jit, jit) * step
            xi, yi = int(min(max(x, 0), W - 1)), int(min(max(y, 0), H - 1))
            if terr[yi, xi] not in ch or blocked[yi, xi] or rnd.random() > keep or (land[yi, xi] and toWater[yi, xi] < minw): continue
            if cond is not None and not cond[yi, xi]: continue
            put(x, y, rnd.choice(sprites), sh_)


range_ = fbm(80, 62, 2)  # mountain chains with snowfields and snowy pines between them
inhome = (XX >= 20 * P) & (XX < 40 * P) & (YY >= 15 * P) & (YY < 30 * P)
clump, glade = noise(44, 60), noise(30, 61)
scatter("S", 21, S_PEAK, .95, 9, .32, cond=(range_ < .6) | inhome); scatter("S", 14, S_PEAKS, .45, 7, cond=(range_ < .68) | inhome)
scatter("S", 9, S_SNOWP, .6, 5, cond=np.where(inhome, clump > .6, (range_ > .66) & (clump > .42)))
scatter("H", 17, S_HILL, .72, 7); scatter("H", 13, S_ROCK, .3); scatter("H", 14, S_PINE, .5, cond=clump > .62)
scatter("C", 15, S_COP, .8, 6); scatter("C", 12, S_ROCK, .3)
scatter("F", 7.4, S_LEAF * 3 + S_AUT, .95, 5, cond=glade < .8); scatter("P", 6.8, S_PINE, .96, 5, cond=glade < .84)
scatter("G", 9, S_LEAF, .75, 6, cond=clump > .7); scatter("G", 26, S_LEAF + S_ROCK, .5, 6); scatter("G", 40, [S_SHEEP], .35, 8, sh_=False)
scatter("M", 12, [S_REED], .55, sh_=False); scatter("M", 24, [S_DEAD] + S_LEAF[:2], .6)
scatter("X", 15, [S_CRYS], 1, cond=None) if False else None
for c, r in tiles("X"):
    if (c, r) != SITES["star"]: put(c * P + rnd.randint(8, 24), r * P + rnd.randint(12, 26), S_CRYS)
scatter("KI", 15, S_LEAF[:4] + S_ROCK, .5, 5); scatter("Z", 15, S_ROCK, .7, 4)
for c, r in tiles("I"): put(c * P + rnd.randint(10, 22), r * P + rnd.randint(14, 24), S_PALM)
for c, r in tiles("U"):
    if (c, r) != SITES["bell"]:
        for _ in range(4): put(c * P + rnd.randint(5, 27), r * P + rnd.randint(8, 28), S_COL, False)
for c, r in tiles("A"):  # farmsteads
    if (c, r) != SITES["barn"] and (c * 7 + r * 5) % 4 == 0 and toWater[r * P + 16, c * P + 16] > 7: put(c * P + 16, r * P + 20, house(10, "#dcc79c", "#c9a24e", "#a98438", True))
for c, r in tiles("C")[::2]:  # mine mouths
    if (c, r) != SITES["pits"]: put(c * P + 17, r * P + 24, ascii_([" BBBBBBB ", "BBkkkkkBB", "BkkkkkkkB", "BkkkkkkkB"], {"B": "#8d6640", "k": "#17100c"}), False)
scatter("W", 120, S_ROCK, .8, 0, cond=(toLand > 7) & (toLand < 26), sh_=False)

for y, x, a, shadow in sorted(objs, key=lambda o: o[0]):
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h))
    if shadow:  # a soft shadow thrown to the lower right
        sw, shh = max(3, w * .55), max(2, h * .16)
        X0, X1, Y0, Y1 = max(0, int(x - sw)), min(W, int(x + sw * 1.6) + 1), max(0, int(y - shh - 1)), min(H, int(y + shh) + 2)
        if X1 > X0 and Y1 > Y0:
            e = ((XX[Y0:Y1, X0:X1] - x - sw * .3) / sw) ** 2 + ((YY[Y0:Y1, X0:X1] - y + .5) / shh) ** 2 < 1
            img[Y0:Y1, X0:X1][e] *= .74
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: continue
    s = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    m = s[..., 3] > 0
    img[Y0:Y1, X0:X1][m] = s[..., :3][m]
for c, r in tiles("M")[::5]:  # marsh lights
    x, y = c * P + rnd.randint(6, 26), r * P + rnd.randint(6, 26)
    img[y - 1:y + 2, x - 1:x + 2] = img[y - 1:y + 2, x - 1:x + 2] * .5 + rgb("#ffe28a") * .5; img[y, x] = rgb("#fff6cf")
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(HERE, "detailed_world.png"), optimize=True)
