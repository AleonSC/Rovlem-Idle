"""Mockup: simpler takes on the combat style / Hitpoints backdrops (Tools/ArtGen/art/backdrop_styles.py).

Same symbols and motion, closer to the game's other backdrops: flat colour bands (4 steps, no dither, no noise haze),
one main motion per style and only a few particles. Reuses the shapes from backdrop_styles.

Run: python3 mockups/style-backdrops-simple/make.py   (Pillow + numpy)
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import backdrop_styles as bs  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
N, FPS, TAU = bs.N, bs.FPS, math.tau


def flat(field, ramp):
    """Brightness → one of a few flat colours (hard bands, no dither)."""
    cols = np.array([bs.hexc(c) for c in ramp], np.uint8)
    idx = np.clip(np.floor(np.clip(field, 0, 0.999) * len(ramp)), 0, len(ramp) - 1).astype(int)
    return cols[idx]


def glow_bands(cx, cy, r, strength):
    """A round light in hard rings, a little wider than tall."""
    return strength * np.clip(1 - np.sqrt((bs.XX - cx) ** 2 + (bs.YY - cy) * (bs.YY - cy) * 1.6) / r, 0, 1)


def melee(t):
    W, H = bs.W, bs.H
    cx, cy = W / 2, H / 2 + 2
    since = (t - 0.5) % 1.0
    beat = math.exp(-since * 9)
    f = 0.10 + glow_bands(cx, cy, 130, 0.62 + 0.18 * beat)
    if since < 0.3:  # one clash ring
        f += 0.5 * bs.ring(cx, cy, 12 + since * 260, 2.5)
    cv = bs.Canvas(flat(f, ["#1a0c0c", "#2a0e0e", "#3e1412", "#5a1c16", "#7e2a18"]))
    swing = (0.5 - 0.5 * math.cos(TAU * t)) ** 3
    off = 0.30 * (1 - swing)
    glint = (since * 2.2) if since < 0.45 else None
    bs.blade(cv, cx - 24, cy + 22, -math.pi / 2 + 0.62 - off, 120, "#d8dce4", "#8a909c", glint)
    bs.blade(cv, cx + 24, cy + 22, -math.pi / 2 - 0.62 + off, 120, "#d8dce4", "#8a909c", glint)
    r = random.Random(9)
    for _ in range(10):  # a handful of sparks off the clash
        a, sp = r.uniform(-math.pi, 0), r.uniform(60, 140)
        if since < 0.3:
            x, y = cx + math.cos(a) * sp * since, cy + math.sin(a) * sp * since + 200 * since * since
            cv.px(x, y, "#f6c45a", 1 - since / 0.3)
            cv.px(x + 1, y, "#f6c45a", 0.6 * (1 - since / 0.3))
    r = random.Random(5)
    for _ in range(22):  # a few embers
        x0, y0, loops = r.uniform(30, W - 30), r.uniform(0, H), r.choice([1, 2])
        y = (y0 - loops * H * t) % H
        cv.px(x0 + 3 * math.sin(TAU * t * 2 * loops + y0), y, "#e07428", 0.4 + 0.6 * y / H)
    return cv.image()


def sorcery(t):
    W, H = bs.W, bs.H
    cx, cy = W / 2, H / 2
    pulse = 0.5 + 0.5 * math.cos(TAU * t * 2)
    f = 0.10 + glow_bands(cx, cy, 120, 0.60 + 0.08 * pulse)
    f += 0.9 * bs.ring(cx, cy, 58, 1.2) + 0.9 * bs.ring(cx, cy, 36, 1.0)
    cv = bs.Canvas(flat(f, ["#0e0a22", "#160f34", "#221648", "#321e64", "#7a4ad0"]))
    r = random.Random(21)
    for _ in range(36):  # a few stars, twinkling
        x, y, ph = r.uniform(20, W - 20), r.uniform(10, H - 10), r.uniform(0, 1)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph))
        if tw > 0.5:
            cv.px(x, y, "#c8a0f6", tw)
    for k in range(8):  # 8 runes on the ring, turning 1/8 a loop
        a = TAU / 8 * t + TAU * k / 8
        bs.rune(cv, cx + math.cos(a) * 47, cy + math.sin(a) * 47, k, "#c8a0f6", 0.9)
    s = 5 + 3 * pulse  # the core diamond breathes
    for k in range(int(s) + 1):
        cv.line(cx - (s - k), cy - k, cx + (s - k), cy - k, "#f4e8ff")
        cv.line(cx - (s - k), cy + k, cx + (s - k), cy + k, "#f4e8ff")
    for k in range(3):  # three motes on one orbit
        a = TAU * t + TAU * k / 3
        cv.px(cx + math.cos(a) * 82, cy + math.sin(a) * 30, "#f4e8ff")
    return cv.image()


def archery(t):
    W, H = bs.W, bs.H
    tx, ty = W * 0.72, H / 2
    hit = 0.4  # one arrow a loop, landing here
    since = (t - hit) % 1.0
    flash = math.exp(-since * 14)
    f = 0.10 + glow_bands(tx, ty, 110, 0.58 + 0.2 * flash)
    for rad in (50, 36, 22, 9):
        f += 0.9 * bs.ring(tx, ty, rad, 1.2)
    cv = bs.Canvas(flat(f, ["#0a1610", "#0f1e16", "#16291e", "#1e3828", "#5a9a50"]))
    r = random.Random(52)
    for _ in range(14):  # wind dashes
        x0, y0, ln = r.uniform(0, W), r.uniform(14, H - 14), r.randint(8, 16)
        x = (x0 + 2 * W * t) % (W + 40) - 20
        cv.line(x - ln, y0, x, y0, "#2e6c40")
    p = (t - hit + 0.14) % 1.0
    sx, sy = -20, 40
    if p < 0.14:  # in flight
        u = p / 0.14
        ax, ay = sx + (tx - sx) * u, sy + (ty - sy) * u - 22 * math.sin(math.pi * u)
        dx, dy = tx - sx, (ty - sy) - 22 * math.pi * math.cos(math.pi * u)
        n = math.hypot(dx, dy)
        for k in range(30):
            cv.px(ax - dx / n * k * 1.5, ay - dy / n * k * 1.5, "#a8d070", (1 - k / 30) * 0.6)
        bs.arrow(cv, ax, ay, dx / n, dy / n, 1.0)
    elif p < 0.7:  # stuck, then fades
        ang = math.atan2(ty - sy, tx - sx) * 0.8 + math.atan2((ty - sy) + 22 * math.pi, tx - sx) * 0.2
        jit = math.exp(-(p - 0.14) * 30) * math.sin((p - 0.14) * 160) * 0.12
        bs.arrow(cv, tx - 1, ty, math.cos(ang + jit), math.sin(ang + jit), 1 - (p - 0.14) / 0.56)
    cv.px(tx, ty, "#f0f6c8")
    return cv.image()


def hitpoints(t):
    W, H = bs.W, bs.H
    cx, cy = W / 2, H / 2
    bt = (t * 2) % 1.0
    beat = math.exp(-((bt - 0.28) % 1.0) * 12) + 0.6 * math.exp(-((bt - 0.40) % 1.0) * 14)
    f = 0.10 + glow_bands(cx, cy, 130, 0.60 + 0.2 * beat)
    cv = bs.Canvas(flat(f, ["#160a0c", "#220c10", "#321016", "#46141c", "#8a1e2a"]))
    hs = 7 if beat < 0.5 else 8  # two sizes: resting, and the beat
    hx, hy = cx - 6 * hs, cy - 5.5 * hs + 2
    for j, row in enumerate(bs.HEART):
        for i, ch in enumerate(row):
            if ch == "X":
                def filled(ii, jj):
                    return 0 <= jj < len(bs.HEART) and 0 <= ii < len(row) and bs.HEART[jj][ii] == "X"
                for a in range(hs):
                    for b in range(hs):
                        edge = ((a == 0 and not filled(i - 1, j)) or (a == hs - 1 and not filled(i + 1, j))
                                or (b == 0 and not filled(i, j - 1)) or (b == hs - 1 and not filled(i, j + 1)))
                        cv.px(hx + i * hs + a - hs / 2, hy + j * hs + b - hs / 2, "#f49098" if edge else "#c83040")
    for (i, j) in ((2, 1), (1, 2)):  # one gloss block
        for a in range(hs - 2):
            for b in range(hs - 2):
                cv.px(hx + i * hs + a - hs / 2 + 1, hy + j * hs + b - hs / 2 + 1, "#f49098")
    base, head = cy + 50, (t * 2) % 1.0 * (W + 60) - 30
    beat_w = (W + 60) / 2
    for x in range(W):  # the trace, no glow
        age = (head - x) % (W + 60)
        if age > 220:
            continue
        y = base + bs.ecg(((x + 30) % beat_w) / beat_w) * 0.7
        y2 = base + bs.ecg(((x + 31) % beat_w) / beat_w) * 0.7
        cv.line(x, y, x + 1, y2, "#f49098" if age < 40 else "#a01e30", max(0.0, 1 - age / 220))
    return cv.image()


STYLES = [("melee", melee), ("sorcery", sorcery), ("archery", archery), ("hitpoints", hitpoints)]
OLD = {"melee": bs.melee, "sorcery": bs.sorcery, "archery": bs.archery, "hitpoints": bs.hitpoints}


def main():
    pad = 8
    cmp = Image.new("RGB", (2 * bs.W * 2 + 3 * pad, 4 * bs.H * 2 + 5 * pad), bs.hexc("#0d0b09"))
    for r, (key, fn) in enumerate(STYLES):
        frames = [bs.feather(fn(i / N)) for i in range(N)]
        big = [Image.alpha_composite(Image.new("RGBA", f.size, (18, 16, 14, 255)), f).convert("RGB")
               .resize((bs.W * 2, bs.H * 2), Image.NEAREST) for f in frames]
        big[0].save(os.path.join(OUT, key + ".gif"), save_all=True, append_images=big[1:],
                    duration=1000 // FPS, loop=0, disposal=1)
        k = {"melee": 24, "archery": 22}.get(key, 8)
        old = bs.feather(OLD[key](k / N))
        old = Image.alpha_composite(Image.new("RGBA", old.size, (18, 16, 14, 255)), old).convert("RGB")
        cmp.paste(old.resize((bs.W * 2, bs.H * 2), Image.NEAREST), (pad, pad + r * (bs.H * 2 + pad)))
        cmp.paste(big[k], (2 * pad + bs.W * 2, pad + r * (bs.H * 2 + pad)))
        print("wrote", key)
    cmp.save(os.path.join(OUT, "0-current-vs-simple.png"))


if __name__ == "__main__":
    main()
