"""Combat's areas on Cartography's world map: a landmark each, in the order you fight through them, and the trail of dots
that joins them (looks only: no rule depends on either). worldland.py paints them into Art/Ui/world_map after everything
that grows, taking away only what stands in their way, so the rest of the map doesn't move. The trail is data
(Art/Ui/world_trail.txt): MapScene draws each leg once its area is open in Combat.
"""
import math
import random

from .worldland import P, SITES, ascii_, ctr, dot, grid_, rgb, spline, stone

# Every area's tile, as in ContentDb.CombatAreas (the core tests compare them): on land that suits it, further out as it
# gets harder.
AREAS = {
    "training_yard": (31, 27), "town_outskirts": (26, 25), "forest_road": (33, 24), "old_barrow": (38, 23),
    "troll_hills": (29, 19), "wyvern_crags": (34, 17), "deep_quarry": (8, 26), "hollow_marsh": (4, 20),
    "frostreach": (23, 8), "drakes_spire": (41, 5), "astral_rift": (41, 2)}
# The room each takes, in px from its tile's centre (the Rift hangs in the sky: nothing makes way for it).
ROOM = {"training_yard": 17, "town_outskirts": 19, "forest_road": 20, "old_barrow": 20, "troll_hills": 22, "wyvern_crags": 24,
        "deep_quarry": 34, "hollow_marsh": 24, "frostreach": 30, "drakes_spire": 44, "astral_rift": 0}


def ell(a, cx, cy, rx, ry, cols, rs=None, only=None):
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if e <= 1 and (only is None or only(x, y)):
                v = (x - cx) / rx * .7 + (y - cy) / ry * .7 + (rs.uniform(-.25, .25) if rs else 0)
                dot(a, x, y, cols[min(len(cols) - 1, max(0, int((v + 1) / 2 * len(cols))))])


def paste(a, s, x, y):
    for yy in range(s.shape[0]):
        for xx in range(s.shape[1]):
            if s[yy, xx, 3] and 0 <= y + yy < a.shape[0] and 0 <= x + xx < a.shape[1]: a[y + yy, x + xx] = s[yy, xx]


# ---- one flat ground patch (drawn first) and the standing pieces, per area ----
def yard():
    g = grid_(42, 26); rs = random.Random(1)
    ell(g, 20.5, 13, 20, 11.5, ("#d9bd84", "#cbad73", "#bd9f66", "#ad8f58"), rs)
    for i in range(26):
        t = i / 26 * math.tau; x, y = int(20.5 + 19 * math.cos(t)), int(13 + 10.5 * math.sin(t))
        if abs(t - 4.71) > .25:
            for k in range(3): dot(g, x, y - k, "#8d6640" if k else "#5b4028")
            dot(g, x + 1, y - 1, "#a87a4c"); dot(g, x + 2, y - 1, "#a87a4c")
    dummy = ascii_([" sss ", " sks ", "bsssb", " sss ", " srs ", " sss ", "  b  ", " bbb "], {"s": "#e8c868", "k": "#6a4a2e", "b": "#7a5433", "r": "#b0402f"})
    wood = ascii_([" www ", " wkw ", "bwwwb", " www ", " wrw ", " www ", "  b  ", " bbb "], {"w": "#b08050", "k": "#4a3020", "b": "#6a4a2e", "r": "#d8d2c0"})
    iron = ascii_([" iii ", " iki ", "biwib", " iwi ", " iii ", " iii ", "  b  ", " bbb "], {"i": "#8d98a3", "w": "#c9d3dc", "k": "#2b2f35", "b": "#6a4a2e"})
    flag = ascii_(["brrrr", "brrr ", "brrrr", "b    ", "b    ", "b    ", "b    ", "b    ", "b    ", "b    "], {"b": "#5b4028", "r": "#c2483f"})
    return g, [(dummy, -10, 1), (wood, 0, 4), (iron, 10, 1), (flag, 17, -5)]


def outskirts():
    mill = grid_(23, 32)
    for y in range(12, 32):
        w = 4 + (y - 12) * .16
        for x in range(23):
            d = x - 11
            if abs(d) <= w: dot(mill, x, y, "#e4d8bd" if d < -1 else "#c9b996" if d < 2 else "#9c8c6c")
    for y in range(7, 13):
        for x in range(23):
            if abs(x - 11) <= (y - 5) * .75: dot(mill, x, y, "#a5493a" if x < 11 else "#7f3529")
    for x, y in ((11, 29), (11, 30), (11, 31), (12, 29), (12, 30), (12, 31)): dot(mill, x, y, "#3b2a1d")
    for x, y in ((9, 20), (9, 21)): dot(mill, x, y, "#ffd66e")
    for k in range(2, 12):  # sails
        for sx, sy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            x, y = 11 + int(k * .8) * sx, 11 + int(k * .8) * sy
            dot(mill, x, y, "#5b4028")
            if k > 3: dot(mill, x + (1 if sx * sy > 0 else -1), y, "#f3ead2")
            if k > 3: dot(mill, x + (2 if sx * sy > 0 else -2), y, "#d9cba8")
    dot(mill, 11, 11, "#2b1d14")
    hen = ascii_([" r ", "ww ", "www", " y "], {"r": "#c2483f", "w": "#f4efe2", "y": "#d9a03a"})
    fence = ascii_(["b  b  b  b  b", "bBBbBBbBBbBBb", "b  b  b  b  b", "bBBbBBbBBbBBb"], {"b": "#6a4a2e", "B": "#a87a4c"})
    gob = ascii_([" ggg ", "gkgkg", " ggg ", " bbb ", " g g "], {"g": "#6f9b45", "k": "#1c1a12", "b": "#7a5433"})
    return None, [(mill, -6, -8), (fence, 11, 9), (hen, 7, 5), (hen, 14, 4), (gob, 18, -5), (fence, -8, 13)]


def road():
    tent = ascii_(["     k     ", "    rrd    ", "   rrrdd   ", "  rrrkkdd  ", " rrrkkkkdd ", "rrrrkkkkddd"], {"r": "#a8894f", "d": "#7a6034", "k": "#2a1e14"})
    tent2 = ascii_(["     k     ", "    rrd    ", "   rrrdd   ", "  rrrkkdd  ", " rrrkkkkdd ", "rrrrkkkkddd"], {"r": "#8d4a3c", "d": "#63322a", "k": "#1c120d"})
    fire = ascii_(["  y  ", " yoy ", " oro ", "bBbBb"], {"y": "#ffe28a", "o": "#ffae42", "r": "#e2572b", "b": "#4a3424", "B": "#7a5433"})
    cart = ascii_(["          b", "cccccccc b ", "BBBBBBBBb  ", "bBbBbBbB   ", " kk   kk   ", "kddk kddk  ", " kk   kk   "], {"c": "#d9cba8", "B": "#a5794a", "b": "#6f4d2d", "k": "#2e2017", "d": "#8d6640"})
    sign = ascii_([" BBBBB", " bbbbB", "  b   ", "BBBBb ", "  b   ", "  b   ", "  b   "], {"B": "#b98a55", "b": "#6a4a2e"})
    return None, [(tent, -13, -7), (tent2, 1, -11), (fire, -4, -1), (cart, 11, 5), (sign, -14, 9)]


def barrow():
    def mound(w, h, door):
        a = grid_(2 * w + 1, h + 1); rs = random.Random(w)
        ell(a, w, h, w, h, ("#b3cc78", "#93b060", "#7a994c", "#5f7d3e", "#486434"), rs)
        if door:
            for y in range(h - 5, h + 1):
                for x in range(w - 3, w + 4):
                    dot(a, x, y, "#17110d" if abs(x - w) < 2 and y > h - 4 else "#a9a392" if x < w else "#7b7567")
        return a
    st = stone(" ll", "llm", "llm", "lmd", "lmd", "lmd", "mmd"); lean = stone("  ll ", " llm ", " lmd ", "llm  ", "lmd  ", "mmd  ")
    grave = stone(" l ", "llm", "lkm", "lmd"); cross = stone(" l ", "lll", " m ", " m ")
    return None, [(mound(11, 11, True), -5, -8), (mound(7, 6, False), 11, -9), (st, -17, 3), (lean, -9, 7), (st, 0, 8), (lean, 9, 6), (st, 17, 1),
                  (grave, -8, 0), (cross, -2, 1), (grave, 5, 0), (cross, 11, 0)]


def trolls():
    rs = random.Random(3); t = grid_(27, 27); C = ("#c6c1b2", "#a8a293", "#878174", "#676258", "#4c4841")
    ell(t, 13, 18, 12, 8.6, C, rs); ell(t, 14, 9, 7.5, 7, C, rs); ell(t, 3.5, 17, 3.6, 6, C, rs); ell(t, 23.5, 17, 3.4, 6, C, rs)
    for x in (11, 12, 16, 17): dot(t, x, 9, "#ffd66e")
    for x in range(11, 18): dot(t, x, 13, "#2b2723")
    for x, y in ((11, 12), (17, 12)): dot(t, x, y, "#efe8d6")
    for x, y in ((9, 3), (10, 2), (11, 2), (12, 1), (13, 1), (14, 2), (6, 11), (5, 11), (8, 12), (20, 12), (21, 11), (10, 3), (13, 2)): dot(t, x, y, "#6d8c3c")
    club = ascii_([" bbB", "bbBB", "bbBB", " bB ", " bB ", " b  ", " b  ", " b  ", " b  "], {"b": "#6a4a2e", "B": "#8d6640"})
    b1 = grid_(13, 9); ell(b1, 6, 5, 6, 4.4, C, rs); b2 = grid_(17, 11); ell(b2, 8, 6, 8, 5.2, C, rs)
    bone = ascii_(["w  w", "wwww", "w  w"], {"w": "#efe8d6"})
    return None, [(t, 0, -5), (club, 17, -2), (b2, -18, 1), (b1, 17, 9), (bone, -5, 12), (bone, 5, 13)]


def crags():
    rs = random.Random(9)
    def spire(w, h):
        a = grid_(2 * w + 1, h); l = r = 1.0
        for y in range(h):
            l, r = min(w, l + rs.uniform(0, 2 * w / h)), min(w, r + rs.uniform(0, 2 * w / h))
            for x in range(int(w - l), int(w + r) + 1):
                d = x - w
                c = ("#b39a80" if d < -l * .3 else "#93795f" if d < r * .25 else "#5f4b3c")
                if (y + (x // 3)) % 6 == 0: c = "#4d3c30" if d > 0 else "#86705a"
                if y < 3: c = "#ffffff" if d <= 0 else "#c3d0dc"
                dot(a, x, y, c)
        return a
    nest = ascii_([" e e e ", "bBbBbBb", " bBbBb "], {"e": "#cfe0c4", "b": "#5b4028", "B": "#8d6640"})
    wyv = ascii_(["g           g", "gg         gg", "ggg  gg   ggg", " gggggggggggg", "  GgggggGggG ", "    GggG     ", "     gg      ", "      gg     ", "       g     "], {"g": "#8fe0a4", "G": "#3f8a62"})
    return None, [(spire(7, 38), -11, -9), (spire(9, 47), 3, -11), (spire(6, 29), 16, -2), (nest, -11, -28), (wyv, 21, -30), (wyv[:, ::-1][:7], -25, -22)]


def quarry():
    g = grid_(76, 48); rs = random.Random(4)
    ramps = (("#b8a78c", "#a08f75"), ("#a39277", "#897860"), ("#8d7d65", "#71624e"), ("#75664f", "#5a4d3d"), ("#594c3c", "#41372c"), ("#33302f", "#211e1e"))
    for i, (lt, dk) in enumerate(ramps):
        rx, ry, cy = 37 - i * 5.6, 22.5 - i * 3.6, 23 + i * 1.3
        for y in range(48):
            for x in range(76):
                n = math.sin(x * .7 + i) * .04 + math.sin(y * .9 + i * 2) * .04
                e = ((x - 37.5) / rx) ** 2 + ((y - cy) / ry) ** 2 + n
                if e <= 1: dot(g, x, y, dk if (e > .82 and y < cy) or rs.random() < .12 else lt)
    for k in range(34):  # a ramp winding down
        t = -2.6 + k * .14; q = 1 - k * .017
        x, y = int(37.5 + 33 * q * math.cos(t)), int(24 + 19 * q * math.sin(t))
        for d in (0, 1, 2): dot(g, x + d, y, "#d2bf9c")
    crane = grid_(26, 30)
    for y in range(4, 30): dot(crane, 5, y, "#8d6640"); dot(crane, 6, y, "#5b4028")
    for x in range(1, 25): dot(crane, x, 4 + (x > 18), "#a87a4c"); dot(crane, x, 5 + (x > 18), "#6a4a2e")
    for k in range(8): dot(crane, 6 + k, 12 - k, "#7a5433")
    for y in range(6, 18): dot(crane, 23, y, "#cfc6b2")
    for y in range(18, 23):
        for x in range(20, 26): dot(crane, x, y, "#c0baac" if x < 23 else "#8b867b")
    gol = grid_(17, 18); C = ("#cfc6b6", "#a89f90", "#827a6d", "#5f5850"); ell(gol, 8, 9, 5.5, 5, C, rs); ell(gol, 8, 3.5, 3.4, 3.2, C, rs)
    ell(gol, 2, 10, 2, 4.5, C, rs); ell(gol, 14.4, 10, 2, 4.5, C, rs); ell(gol, 5.5, 15, 2, 2.6, C, rs); ell(gol, 11, 15, 2, 2.6, C, rs)
    for x in (7, 9): dot(gol, x, 3, "#7fe0ff")
    block = stone("lllllm", "lmmmmd", "lmmmmd", "mddddd")
    return g, [(gol, 1, 3), (crane, -29, -11), (block, 27, 14), (block, 33, 9), (block, 31, 17)]


def marsh():
    g = grid_(60, 40)
    for y in range(40):
        for x in range(60):
            e = ((x - 30) / 28) ** 2 + ((y - 22) / 16) ** 2 + math.sin(x * .5) * .06 + math.sin(y * .8) * .06
            if e < 1: dot(g, x, y, "#1f3b3f" if e < .72 else "#2c5052" if e < .88 else "#4f5f3d")
            if e < .7 and (y * 7 + x) % 23 < 3 and y % 4 == 0: dot(g, x, y, "#5b8f8c")
    tree = grid_(30, 37); rs = random.Random(2)
    for y in range(14, 37):
        w = 3.4 + max(0, y - 29) * .7
        for x in range(30):
            if abs(x - 15) <= w: dot(tree, x, y, "#7b7061" if x < 13 else "#5a5146" if x < 17 else "#3c362f")
    def branch(x, y, dx, dy, n):
        for k in range(n):
            dot(tree, int(x), int(y), "#5a5146"); dot(tree, int(x) + 1, int(y), "#3c362f"); x += dx + rs.uniform(-.4, .4); y += dy
            if k in (5, 9) and n > 7: branch(x, y, -dx * .7, dy * 1.1, 6)
    for b in ((14, 15, -1, -.8, 14), (16, 15, 1, -.8, 14), (15, 14, .1, -1.1, 12), (13, 20, -1, -.4, 9), (17, 21, 1, -.3, 9)): branch(*b)
    for y in range(21, 31):
        for x in range(12, 18):
            if ((x - 14.7) / 2.6) ** 2 + ((y - 26) / 5) ** 2 < 1: dot(tree, x, y, "#bdf5e2" if abs(x - 14.7) < 1.2 and 23 < y < 29 else "#3f8f86")
    wr = ascii_(["  www  ", " wkwkw ", " wwwww ", "wwwwwww", " wwwww ", " cwwwc ", "  cwc  ", "  c c  ", "   c   "], {"w": "#d5fff1", "k": "#17302e", "c": "#7fcdbb"})
    arch = stone(" llllll ", "lmmmmmmd", "lm    md", "lm    md", "lm    md", "lm    md", "lm     d"); lamp = ascii_([" y ", "yYy", " y "], {"y": "#6fe0c0", "Y": "#f2fffa"})
    return g, [(tree, -3, -10), (arch, 17, -1), (wr, -17, 0), (wr, 12, 8), (lamp, -22, -10), (lamp, 23, -11), (lamp, 2, 13), (lamp, -10, 12), (stone(" l ", "llm", "lkm", "lmd"), 20, 11)]


def frost():
    g = grid_(84, 46)
    for y in range(46):
        for x in range(84):
            e = ((x - 42) / 41) ** 2 + ((y - 23) / 22) ** 2 + math.sin(x * .4) * .05 + math.sin(y * .7) * .05
            if e < 1: dot(g, x, y, ("#f4f8fb", "#e8eff4", "#dce6ee")[(x // 5 + y // 4 + int(math.sin(x * .31 + y * .2) * 2)) % 3])
    foot = ascii_([" d dd ", "dd dd ", " dddd ", " cccd ", " ccc  ", " ccd  ", "  dd  "], {"d": "#7f9ab3", "c": "#a3bace"})
    for i, (x, y) in enumerate(((8, 34), (18, 28), (29, 37), (40, 31), (51, 38), (62, 32), (72, 37))): paste(g, foot, x, y)
    hall = grid_(35, 27)
    for y in range(8, 27):
        for x in range(2, 33):
            if y > 8 + abs(x - 17) * .55: dot(hall, x, y, "#a9c9de" if x < 13 else "#86abc6" if x < 23 else "#5f86a5")
    for x in range(35):
        for k in range(4):
            y = int(4 + abs(x - 17) * .62) + k
            dot(hall, x, y, "#ffffff" if k < 2 else "#c9dcea")
    for x in (4, 5, 11, 12, 23, 24, 30, 31):
        for y in range(15, 27): dot(hall, x, y, "#dff1fb" if x % 2 == 0 else "#b8d8ea")
    for y in range(16, 27):
        for x in range(14, 22): dot(hall, x, y, "#ffcf70" if y > 22 and 16 <= x <= 19 else "#16283a")
    ice = lambda h: ascii_([(" " * (2 - min(2, y * 3 // h)) + "w" + "i" * (min(2, y * 3 // h)) + "d" * (1 + min(2, y * 3 // h) - 0)).ljust(6) for y in range(h)], {"w": "#ffffff", "i": "#bfe4f5", "d": "#6fa5c6"})
    giant = ascii_(["  hhh  ", " hffhh ", " fkfkf ", " bbbbb ", "ibbbbbi", "ibibibi", "f iii f", "  iii  ", "  i i  ", " ii ii "], {"h": "#f2f6fa", "f": "#8fb8d6", "k": "#16283a", "b": "#dfe8ef", "i": "#5b7f9e"})
    return g, [(hall, -9, -12), (ice(17), 16, -10), (ice(12), 23, -6), (ice(14), -31, -8), (ice(9), -36, -2), (giant, -27, 7)]


def spire():
    g = grid_(100, 40); rs = random.Random(6)
    for y in range(40):
        for x in range(100):
            e = ((x - 50) / 49) ** 2 + ((y - 20) / 19) ** 2 + rs.uniform(-.06, .06)
            if e < 1: dot(g, x, y, "#3a3231" if e < .6 else "#51474a" if e < .85 else "#8d8c93")
    for k in range(5):
        x, y = 50 + (k - 2) * 7, 14.0
        for i in range(17):
            x += (k - 2) * .8 + rs.uniform(-1, 1); y += .9
            dot(g, int(x), int(y), "#ffb347" if i < 10 else "#e2572b"); dot(g, int(x) + 1, int(y), "#e2572b")
    w, h = 27, 84; a = grid_(2 * w + 1, h); l = r = 2.0
    for y in range(h):
        gr = .1 if y < 30 else .42 if y < 60 else .75
        l, r = min(w, l + rs.uniform(0, gr * 1.6)), min(w, r + rs.uniform(0, gr * 1.6))
        for x in range(int(w - l), int(w + r) + 1):
            d = x - w; c = "#77696a" if d < -l * .45 else "#574b4e" if d < r * .1 else "#332b30"
            if (abs(d) * 1.2 + y * .45 + rs.uniform(0, 1)) % 8 < 1.6: c = "#443a3d" if d < 0 else "#231d22"
            dot(a, x, y, c)
    for x, y0, n in ((w, 8, 70), (w - 6, 44, 38), (w + 8, 40, 40)):
        px = float(x)
        for y in range(y0, y0 + n):
            if y >= h: break
            px += rs.uniform(-.8, .8)
            if a[y, int(px), 3]: dot(a, int(px), y, "#ffe28a" if y % 5 == 0 else "#ff9a3c"); dot(a, int(px) + 1, y, "#d9481f")
    drake = ascii_(["rr               ", "rrrr         rr  ", " rrrrr     rrrr  ", "  rrrrrr rrrrrr  ", "   RrrrrrrrrrR yk", "    RRrrrrrrrrrrr", " r   RRrrrrrRR   ", "rrrrrrrRR        ", " R               "], {"r": "#c2483f", "R": "#7f2620", "y": "#ffe28a", "k": "#5a1a15"})
    return g, [(a, 0, -40), (drake, 33, -47), (drake[:, ::-1], -33, -23)]


def rift():
    w, h = 91, 58; a = grid_(w, h); rs = random.Random(12)
    mid, half = [], []
    x = 45.0
    for i in range(w):
        t = i / (w - 1); mid.append(29 + math.sin(t * 9) * 4 + math.sin(t * 23) * 2 - (t - .5) * 16); half.append(max(0, math.sin(t * math.pi)) ** .8 * 9 * (.75 + .25 * math.sin(t * 31)))
    for i in range(w):
        for y in range(h):
            d = abs(y - mid[i]) - half[i]
            if d < 0: dot(a, i, y, "#fff6ff" if d > -1.2 else "#0d0820" if d < -4 else "#2a1656" if d < -2.4 else "#7d4fe0")
            elif d < 9 and half[i] > .5:
                c = rgb("#b18cff") if d < 2 else rgb("#8d63ea"); a[y, i, :3] = c; a[y, i, 3] = 200 if d < 1.4 else max(0, 120 - d * 13)
    for _ in range(40):
        i = rs.randint(14, w - 15); y = mid[i] + rs.uniform(-1, 1) * half[i] * .6
        if half[i] > 4: dot(a, i, int(y), rs.choice(("#ffffff", "#ffd9f4", "#9fd8ff")))
    for _ in range(9):
        i, y = rs.randint(8, w - 12), rs.randint(8, h - 8)
        paste(a, ascii_([" ll ", "lmmd", " dd "], {"l": "#a79bc4", "m": "#6d6290", "d": "#413a5c"}), i, y)
    return a


PIECES = {"training_yard": yard, "town_outskirts": outskirts, "forest_road": road, "old_barrow": barrow, "troll_hills": trolls,
          "wyvern_crags": crags, "deep_quarry": quarry, "hollow_marsh": marsh, "frostreach": frost, "drakes_spire": spire}

# The way to each area, in tiles, from the one before (the Crags are a spur off the Troll Hills; the Rift is over the Spire).
TRAIL = {
    "town_outskirts": [(28, 26.2), (27.4, 25.9), (26, 25.5)],
    "forest_road": [(26.4, 25.3), (28, 25.1), (31, 25), (33, 24.3)],
    "old_barrow": [(33, 24.3), (35, 24.1), (37, 24), (38, 23.2)],
    "troll_hills": [(38, 23.2), (37, 21.6), (34.4, 20.6), (31.6, 20.2), (29, 19.5)],
    "wyvern_crags": [(29, 19.4), (30.4, 18.6), (32.4, 18.2), (34, 17.6)],
    "deep_quarry": [(28.4, 19.2), (26.8, 19.6), (25.7, 21), (22.5, 23), (19, 22.4), (15, 23.5), (11.5, 25), (8.6, 26)],
    "hollow_marsh": [(8, 25.6), (6.4, 24), (5.6, 22), (4.2, 20.4)],
    "frostreach": [(4, 19.6), (4.6, 17), (7, 13.6), (13, 11.4), (19, 10.8), (22.6, 8.9)],
    "drakes_spire": [(23.4, 8.2), (27, 7.4), (31, 7.4), (35, 6.6), (38.4, 6.4), (41, 5.9)],
    "astral_rift": []}


def blit(img, s, x, y):
    """Lays a sprite on the map with its own see-through pixels, its corner at (x, y)."""
    x, y, (h, w) = int(x), int(y), s.shape[:2]
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    part = s[Y0 - y:Y1 - y, X0 - x:X1 - x]
    a = part[..., 3:] / 255
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + part[..., :3] * a


def place(world, grown):
    """Puts every landmark's ground on the map and its pieces among the things to draw. What grew in its room (world.objs
    from index grown on) goes."""
    for area, tile in AREAS.items():
        x, y = ctr(*tile)
        r = ROOM[area]
        world.objs[grown:] = [o for o in world.objs[grown:] if not (x - r <= o[1] < x + r and y - r <= o[0] < y + r + 7)]
    for area, draw in PIECES.items():
        x, y = ctr(*AREAS[area])
        ground, pieces = draw()
        if ground is not None:
            blit(world.img, ground, x - ground.shape[1] // 2, y - ground.shape[0] // 2)
        for sprite, dx, dy in pieces:
            world.objs.append((y + dy + sprite.shape[0] / 2, x + dx, sprite, dy > -20))  # what flies throws no shadow


def sky(world):
    """The Astral Rift, over everything drawn."""
    x, y = ctr(*AREAS["astral_rift"])
    blit(world.img, rift(), x - 45, y - 34)


def trail(world):
    """Art/Ui/world_trail.txt: a line an area, its id and then x y sea for each dot on the way there (map px; sea 1 over water).
    The dots keep off the landmarks and the points of interest."""
    lines = ["# Combat's trail on the world map (worldareas.py): area id, then x y sea of each dot, in px of world_map"]
    keep = [(ctr(*t), max(21, ROOM[a])) for a, t in AREAS.items() if a in PIECES] + [(ctr(*t), 13) for t in SITES.values()]
    for area, leg in TRAIL.items():
        out, run = [area], 0.0
        pts = [p[:2] for p in spline([((c + .5) * P, (r + .5) * P) for c, r in leg])] if leg else []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            run += math.hypot(x1 - x0, y1 - y0)
            if run < 11:
                continue
            run = 0.0
            if all(math.hypot(x1 - x, y1 - y) >= far for (x, y), far in keep):
                out.append("%d %d %d" % (round(x1), round(y1), world.sea[int(y1), int(x1)]))
        lines.append(" ".join(out))
    return "\n".join(lines) + "\n"
