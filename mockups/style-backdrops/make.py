"""Mockup: abstract, animated backdrops for the combat style pages (Melee, Sorcery, Archery) and Hitpoints.

Each is drawn at the skill backdrop size (432x150, backdrop_kit.W/H) as a looping set of frames: light is summed
into a brightness field, then ordered-dithered onto a 7-colour ramp so it reads as pixel art. Bright accents
(blades, runes, arrows, the heart trace) go on top in exact colours.

Run: python3 mockups/style-backdrops/make.py   (needs Pillow + numpy)
"""

import math
import os
import random

import numpy as np
from PIL import Image

W, H = 432, 150
N = 48            # frames per loop
FPS = 12          # 4 s loop
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
TAU = math.tau


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp_map(field, ramp):
    """Brightness 0..1 → ramp colour, with a 4x4 ordered dither between neighbouring steps."""
    cols = np.array([hexc(c) for c in ramp], np.uint8)
    f = np.clip(field, 0, 1) * (len(ramp) - 1)
    lo = np.floor(f)
    idx = (lo + ((f - lo) > DITHER)).astype(int)
    return cols[np.clip(idx, 0, len(ramp) - 1)]


def disc(cx, cy, r, soft=1.0):
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    return np.clip(1 - d / max(r, 0.01), 0, 1) ** soft


def ring(cx, cy, r, w):
    d = np.abs(np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2) - r)
    return np.clip(1 - d / w, 0, 1)


def vignette():
    dx, dy = (XX - W / 2) / (W / 2), (YY - H / 2) / (H / 2)
    return np.clip(1.15 - np.sqrt(dx * dx * 0.8 + dy * dy * 1.1) * 0.75, 0, 1)


VIG = vignette()


class Canvas:
    """One frame: an RGB array plus helpers for exact-colour pixel accents."""

    def __init__(self, rgb):
        self.a = rgb.copy()

    def px(self, x, y, col, alpha=1.0):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            c = np.array(hexc(col) if isinstance(col, str) else col, np.float32)
            self.a[y, x] = (self.a[y, x] * (1 - alpha) + c * alpha).astype(np.uint8)

    def line(self, x0, y0, x1, y1, col, alpha=1.0):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(n, 1)
            self.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, col, alpha)

    def image(self):
        return Image.fromarray(self.a, "RGB")


def feather(img):
    """Fade the edges into the panel colour, as backdrop_kit.finish does (18 px)."""
    a = np.asarray(img).astype(np.float32)
    e = np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18
    e = np.clip(e, 0, 1)
    e = (e * e * (3 - 2 * e))[..., None]
    bg = np.array(hexc("#12100e"), np.float32)
    return Image.fromarray((a * e + bg * (1 - e)).astype(np.uint8), "RGB")


def periodic_noise(seed, t, k=5, scale=1.0):
    """Sum of drifting sine waves; every wave moves a whole number of cycles per loop, so frame N == frame 0."""
    r = random.Random(seed)
    f = np.zeros((H, W), np.float32)
    for _ in range(k):
        fx, fy = r.uniform(0.01, 0.05) * scale, r.uniform(0.02, 0.07) * scale
        sp = r.choice([-2, -1, 1, 2])
        ph = r.uniform(0, TAU)
        f += np.sin(XX * fx + YY * fy + TAU * sp * t + ph)
    return f / k * 0.5 + 0.5


# ---------------------------------------------------------------------------------------------------------------- melee

MELEE_RAMP = ["#0e0808", "#2a0e0e", "#4e1414", "#7e1c16", "#b03a1a", "#e07428", "#f6c45a", "#fff0c0"]


def blade(cv, cx, cy, ang, length, col_edge, col_flat, glint=None):
    """A pixel sword (blade, crossguard, grip, pommel) from its centre, rotated."""
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    tip = length * 0.62
    for s in np.arange(-length * 0.1, tip, 0.5):
        w = 2.4 if s < tip - 10 else 2.4 * (tip - s) / 10
        for o in np.arange(-w, w + 0.01, 0.5):
            col = col_edge if abs(o) > w - 0.9 else col_flat
            cv.px(cx + ux * s + vx * o, cy + uy * s + vy * o, col)
    for o in np.arange(-9, 9.01, 0.5):  # crossguard
        for th in (-1, -0.5, 0, 0.5):
            cv.px(cx - ux * (length * 0.1 + th) + vx * o, cy - uy * (length * 0.1 + th) + vy * o, "#c89838")
    for s in np.arange(length * 0.1, length * 0.3, 0.5):  # grip
        for o in (-1, -0.5, 0, 0.5, 1):
            cv.px(cx - ux * s + vx * o, cy - uy * s + vy * o, "#5a2a18" if int(s) % 3 else "#8a4a24")
    for o in np.arange(-2.5, 2.6, 0.5):  # pommel
        for th in np.arange(-2.5, 2.6, 0.5):
            if o * o + th * th < 7:
                cv.px(cx - ux * (length * 0.33 + th) + vx * o, cy - uy * (length * 0.33 + th) + vy * o, "#d8a848")
    if glint is not None:  # a bright notch running up the edge
        s = -length * 0.1 + (tip + length * 0.1) * glint
        for k in range(-3, 4):
            cv.px(cx + ux * (s + k) + vx * 1.5, cy + uy * (s + k) + vy * 1.5, "#ffffff", 1 - abs(k) / 4)


def melee(t, rng_seed=11):
    cx, cy = W / 2, H / 2 + 2
    clash = 0.5                                  # the blades meet here each loop
    since = (t - clash) % 1.0
    beat = math.exp(-since * 9)                  # flash just after the clash
    f = 0.10 + 0.16 * periodic_noise(1, t, 6) * (YY / H) ** 0.6       # heat rising from below
    f += 0.10 * periodic_noise(2, t, 4, 2.2) * (YY / H)
    f += 0.30 * disc(cx, cy, 120, 1.6) + 0.35 * beat * disc(cx, cy, 160, 1.3)
    # shockwave rings off the clash
    for k in range(2):
        s = since - k * 0.06
        if 0 <= s < 0.45:
            f += (0.7 - s * 1.5) * ring(cx, cy, 10 + s * 420, 3 + s * 12)
    # slashes: three arcs a loop, a bright leading edge and a fading trail
    r = random.Random(rng_seed)
    slashes = [(0.08, 110, 70, 64, -2.6, 0.9), (0.28, 320, 84, 58, 0.5, 1.0), (0.72, 230, 60, 80, 2.2, -0.95)]
    for (t0, sx, sy, rad, a0, sweep) in slashes:
        p = (t - t0) % 1.0
        if p < 0.22:
            head = min(p / 0.08, 1.0)
            fade = 1 - max(0, (p - 0.08) / 0.14)
            ang = np.arctan2(YY - sy, XX - sx)
            rel = ((ang - a0) * np.sign(sweep)) % TAU / abs(sweep * math.pi)   # 0..1 along the arc
            band = ring(sx, sy, rad, 2.5 + 4 * (1 - rel.clip(0, 1)))
            on = (rel <= head) & (rel >= 0)
            f += np.where(on, band * (0.25 + 0.75 * (rel / max(head, 0.01)) ** 2) * fade, 0)
    f = f * (0.65 + 0.35 * VIG)
    cv = Canvas(ramp_map(f, MELEE_RAMP))

    # crossed swords, swinging in to meet at the clash, then easing back
    swing = 0.5 - 0.5 * math.cos(TAU * t)                  # 0 at t=0, 1 at t=0.5
    swing = swing ** 3
    off = 0.30 * (1 - swing)
    glint = (since * 2.2) if since < 0.45 else None
    # hilts low and apart, tips crossing above the centre; they swing in to meet at the clash
    blade(cv, cx - 24, cy + 22, -math.pi / 2 + 0.62 - off, 120, "#d8dce4", "#8a909c", glint)
    blade(cv, cx + 24, cy + 22, -math.pi / 2 - 0.62 + off, 120, "#d8dce4", "#8a909c", glint)

    # embers: rise and sway, each wraps a whole number of times per loop
    r = random.Random(5)
    for _ in range(150):
        x0, y0 = r.uniform(0, W), r.uniform(0, H)
        loops = r.choice([1, 1, 2, 2, 3])
        y = (y0 - loops * H * t) % H
        x = x0 + 5 * math.sin(TAU * (t * loops * 2) + y0)
        life = y / H
        col = r.choice(["#f6c45a", "#e07428", "#fff0c0", "#b03a1a"])
        cv.px(x, y, col, 0.25 + 0.75 * life)
        if r.random() < 0.3:
            cv.px(x, y + 1, "#b03a1a", 0.5 * life)
    # sparks burst from the clash, fall with gravity
    r = random.Random(9)
    for _ in range(60):
        a, sp = r.uniform(0, TAU), r.uniform(60, 220)
        if since < 0.4:
            s = since
            x = cx + math.cos(a) * sp * s
            y = cy + math.sin(a) * sp * s + 260 * s * s
            x2 = cx + math.cos(a) * sp * (s - 0.02)
            y2 = cy + math.sin(a) * sp * (s - 0.02) + 260 * (s - 0.02) ** 2
            al = 1 - s / 0.4
            cv.line(x2, y2, x, y, "#f6c45a", al * 0.6)
            cv.px(x, y, "#fff0c0", al)
    return cv.image()


# -------------------------------------------------------------------------------------------------------------- sorcery

SORC_RAMP = ["#08061a", "#160e34", "#2a1658", "#46208a", "#6a34b8", "#9a5ae0", "#c8a0f6", "#f4e8ff"]

RUNES = []
_rr = random.Random(77)
for _ in range(24):  # 5x7 glyphs made of strokes
    g = np.zeros((7, 5), bool)
    g[_rr.randint(0, 6), :] = True if _rr.random() < 0.5 else False
    g[:, _rr.choice([0, 2, 4])] = True
    for _ in range(3):
        y, x = _rr.randint(0, 6), _rr.randint(0, 4)
        dy, dx = _rr.choice([(1, 1), (1, -1), (0, 1), (1, 0)])
        for k in range(_rr.randint(2, 4)):
            if 0 <= y + dy * k < 7 and 0 <= x + dx * k < 5:
                g[y + dy * k, x + dx * k] = True
    RUNES.append(g)


def rune(cv, x, y, idx, col, alpha=1.0):
    g = RUNES[idx % len(RUNES)]
    for j in range(7):
        for i in range(5):
            if g[j, i]:
                cv.px(x - 2 + i, y - 3 + j, col, alpha)


def sorcery(t):
    cx, cy = W / 2, H / 2
    pulse = 0.5 + 0.5 * math.cos(TAU * t * 2)
    ang = np.arctan2(YY - cy, XX - cx)
    dist = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    # a slow nebula swirl around the circle
    swirl = np.sin(ang * 3 + dist * 0.05 - TAU * t) * 0.5 + 0.5
    f = 0.08 + 0.16 * periodic_noise(3, t, 6, 1.4) + 0.10 * swirl * np.clip(1 - dist / 220, 0, 1)
    f += (0.30 + 0.12 * pulse) * disc(cx, cy, 95, 1.4)
    # god rays turning slowly (6-fold, 1/6 turn per loop)
    rays = np.clip(np.cos(ang * 6 - TAU * t), 0, 1) ** 6
    f += 0.18 * rays * np.clip(1 - dist / 200, 0, 1) * (dist > 30)
    # the circle's rings
    for rad, w, b in ((62, 1.2, 0.9), (56, 0.9, 0.6), (40, 1.0, 0.7), (22, 1.0, 0.5 + 0.4 * pulse)):
        f += b * ring(cx, cy, rad, w)
    f = f * (0.6 + 0.4 * VIG)
    cv = Canvas(ramp_map(f, SORC_RAMP))

    # stars twinkling on their own phases
    r = random.Random(21)
    for _ in range(140):
        x, y = r.uniform(0, W), r.uniform(0, H)
        ph, sp = r.uniform(0, 1), r.choice([1, 2, 3])
        tw = 0.5 + 0.5 * math.sin(TAU * (t * sp + ph))
        if tw > 0.35:
            cv.px(x, y, "#c8a0f6" if tw < 0.8 else "#f4e8ff", tw)
            if tw > 0.92:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.px(x + dx, y + dy, "#9a5ae0", 0.6)
    # outer rune ring: 12 runes, turns 1/12 a loop (seamless by symmetry)
    rot = TAU / 12 * t
    for k in range(12):
        a = rot + TAU * k / 12
        lit = 0.55 + 0.45 * max(0, math.cos(a - TAU * t * 1))   # a wave of light runs round
        rune(cv, cx + math.cos(a) * 49, cy + math.sin(a) * 49, k, "#f4e8ff" if lit > 0.85 else "#c8a0f6", lit)
    # ticks on the outer band, counter-turning
    for k in range(48):
        a = -TAU / 48 * t * 2 + TAU * k / 48
        l = 4 if k % 4 == 0 else 2
        cv.line(cx + math.cos(a) * 62, cy + math.sin(a) * 62, cx + math.cos(a) * (62 + l),
                cy + math.sin(a) * (62 + l), "#c8a0f6", 0.8)
    # hexagram, turning the other way (1/6 a loop)
    a6 = -TAU / 6 * t
    for tri in (0, 1):
        pts = [(cx + math.cos(a6 + tri * math.pi / 3 + TAU * k / 3) * 40,
                cy + math.sin(a6 + tri * math.pi / 3 + TAU * k / 3) * 40) for k in range(3)]
        for k in range(3):
            cv.line(*pts[k], *pts[(k + 1) % 3], "#9a5ae0" if tri else "#c8a0f6", 0.9)
    # core eye: a diamond that breathes
    s = 5 + 3 * pulse
    for k in range(int(s) + 1):
        cv.line(cx - (s - k), cy - k, cx + (s - k), cy - k, "#f4e8ff", 0.9)
        cv.line(cx - (s - k), cy + k, cx + (s - k), cy + k, "#f4e8ff", 0.9)
    cv.px(cx, cy, "#ffffff")
    # motes orbiting on tilted ellipses, with short trails
    r = random.Random(31)
    for k in range(10):
        rx, ry, tilt = r.uniform(70, 150), r.uniform(18, 45), r.uniform(-0.4, 0.4)
        laps, ph = r.choice([1, -1, 2]), r.uniform(0, TAU)
        for tr in range(6):
            a = TAU * laps * (t - tr * 0.006) + ph
            ex, ey = math.cos(a) * rx, math.sin(a) * ry
            x = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
            y = cy + ex * math.sin(tilt) + ey * math.cos(tilt)
            cv.px(x, y, "#f4e8ff" if tr == 0 else "#9a5ae0", 1 - tr / 6)
    # loose runes drifting up the sides and fading
    r = random.Random(41)
    for k in range(14):
        x = r.choice([r.uniform(24, 130), r.uniform(W - 130, W - 24)])
        y0, sp = r.uniform(0, H), r.choice([1, 1, 2])
        y = (y0 - sp * H * t) % H
        life = math.sin(math.pi * y / H)
        rune(cv, x, y, 12 + k, "#9a5ae0", 0.7 * life)
    return cv.image()


# -------------------------------------------------------------------------------------------------------------- archery

ARCH_RAMP = ["#060c0a", "#0c1c16", "#143024", "#1e4a32", "#2e6c40", "#5a9a50", "#a8d070", "#f0f6c8"]


def archery(t):
    tx, ty = W * 0.74, H / 2               # the target, right of centre
    # wind: long streamlines rolling left to right, two speeds
    wave = np.sin(XX * 0.018 + np.sin(YY * 0.05) * 1.5 - TAU * t * 2) * 0.5 + 0.5
    lanes = np.clip(np.sin(YY * 0.42 + np.sin(XX * 0.02 - TAU * t) * 2.2), 0, 1) ** 10
    f = 0.10 + 0.12 * periodic_noise(4, t, 5, 0.8) + 0.22 * lanes * wave
    # the target's rings, breathing; brighter after each hit
    hits = (0.18, 0.52, 0.84)
    last = min(((t - h) % 1.0) for h in hits)
    hitflash = math.exp(-last * 14)
    f += (0.25 + 0.35 * hitflash) * disc(tx, ty, 70, 1.8)
    breathe = 1 + 0.04 * math.sin(TAU * t * 2)
    for rad, b in ((52, 0.55), (38, 0.6), (24, 0.7), (11, 0.9)):
        f += b * ring(tx, ty, rad * breathe, 1.1)
    for k in range(2):  # ripples off each hit
        s = last - k * 0.05
        if 0 <= s < 0.3:
            f += (0.6 - s * 2) * ring(tx, ty, 6 + s * 330, 2 + s * 8)
    f = f * (0.6 + 0.4 * VIG)
    cv = Canvas(ramp_map(f, ARCH_RAMP))

    # crosshair ticks, a quarter turn a loop
    a0 = TAU / 4 * t
    for k in range(4):
        a = a0 + TAU * k / 4
        for o in (-0.5, 0, 0.5):
            px, py = -math.sin(a) * o, math.cos(a) * o
            cv.line(tx + math.cos(a) * 56 + px, ty + math.sin(a) * 56 + py,
                    tx + math.cos(a) * 68 + px, ty + math.sin(a) * 68 + py, "#f0f6c8")
        for j in (-1, 1):
            b = a + j * 0.18
            cv.px(tx + math.cos(b) * 60, ty + math.sin(b) * 60, "#a8d070")
    cv.px(tx, ty, "#ffffff")
    # leaves and feathers tumbling on the wind
    r = random.Random(51)
    for _ in range(36):
        x0, y0, sp = r.uniform(0, W), r.uniform(0, H), r.choice([1, 2])
        x = (x0 + sp * W * t) % W
        y = y0 + 8 * math.sin(TAU * (t * 3 * sp) + x0)
        spin = math.sin(TAU * (t * 4 + x0 / 50))
        col = r.choice(["#a8d070", "#5a9a50", "#d8c070"])
        cv.px(x, y, col, 0.8)
        cv.px(x - 1, y + (1 if spin > 0 else -1), col, 0.6)
        if abs(spin) > 0.5:
            cv.px(x + 1, y, col, 0.5)
    # wind dashes
    r = random.Random(52)
    for _ in range(40):
        x0, y0, sp, ln = r.uniform(0, W), r.uniform(10, H - 10), r.choice([2, 3]), r.randint(6, 16)
        x = (x0 + sp * W * t) % (W + 40) - 20
        y = y0 + 3 * math.sin(x * 0.03 + y0)
        cv.line(x - ln, y, x, y, "#5a9a50", 0.5)
    # arrows of light: fly in from the left, strike the target, linger, fade
    origins = (32, 118, 64)
    for h, oy in zip(hits, origins):
        p = (t - h + 0.16) % 1.0           # 0..0.16 in flight, then stuck
        sx, sy = -20, oy
        if p < 0.16:
            u = p / 0.16
            u = u * u * (3 - 2 * u) * 0.3 + u * 0.7
            ax = sx + (tx - sx) * u
            ay = sy + (ty - sy) * u - 26 * math.sin(math.pi * u)
            dx = (tx - sx)
            dy = (ty - sy) - 26 * math.pi * math.cos(math.pi * u)
            n = math.hypot(dx, dy)
            ux, uy = dx / n, dy / n
            for k in range(60):  # trail
                cv.px(ax - ux * k * 1.6, ay - uy * k * 1.6, "#a8d070", (1 - k / 60) * 0.8)
            arrow(cv, ax, ay, ux, uy, 1.0)
        elif p < 0.5:
            al = 1 - (p - 0.16) / 0.34
            ang = math.atan2((ty - sy) + 26 * math.pi, tx - sx) * 0.15 + math.atan2(ty - sy, tx - sx) * 0.85
            jit = math.exp(-(p - 0.16) * 30) * math.sin((p - 0.16) * 160) * 0.12   # the shaft quivers
            arrow(cv, tx - 1, ty, math.cos(ang + jit), math.sin(ang + jit), al)
    return cv.image()


def arrow(cv, x, y, ux, uy, al):
    vx, vy = -uy, ux
    for k in np.arange(0, 46, 0.5):  # shaft, two pixels thick: light top, dark underside
        cv.px(x - ux * k, y - uy * k, "#f0f6c8" if k < 6 else "#d8c070", al)
        cv.px(x - ux * k + vx, y - uy * k + vy, "#8a6a30", al)
    for k in np.arange(0, 7, 0.5):  # head
        for o in np.arange(-k * 0.55, k * 0.55 + 0.01, 0.5):
            cv.px(x - ux * k + vx * o, y - uy * k + vy * o, "#ffffff" if abs(o) < k * 0.3 else "#c8d0d8", al)
    for k in np.arange(0, 10, 0.5):  # fletching
        for side in (1, -1):
            for o in np.arange(1, 2 + k * 0.45, 0.5):
                cv.px(x - ux * (35 + k) + vx * side * o, y - uy * (35 + k) + vy * side * o,
                      "#a8d070" if o < 1 + k * 0.3 else "#5a9a50", al)


# ------------------------------------------------------------------------------------------------------------ hitpoints

HP_RAMP = ["#0c0608", "#240a10", "#440e18", "#701424", "#a01e30", "#d04450", "#f49098", "#ffe4e4"]

HEART = [
    "..XXX...XXX..",
    ".XXXXX.XXXXX.",
    "XXXXXXXXXXXXX",
    "XXXXXXXXXXXXX",
    "XXXXXXXXXXXXX",
    ".XXXXXXXXXXX.",
    "..XXXXXXXXX..",
    "...XXXXXXX...",
    "....XXXXX....",
    ".....XXX.....",
    "......X......",
]


def ecg(u):
    """One heartbeat's trace, u in 0..1: flat, P bump, QRS spike, T bump."""
    if 0.10 < u < 0.18:
        return -5 * math.sin(math.pi * (u - 0.10) / 0.08)
    if 0.24 < u < 0.27:
        return 6 * (u - 0.24) / 0.03
    if 0.27 <= u < 0.30:
        return 6 - 40 * (u - 0.27) / 0.03
    if 0.30 <= u < 0.34:
        return -34 + 44 * (u - 0.30) / 0.04
    if 0.34 <= u < 0.36:
        return 10 - 10 * (u - 0.34) / 0.02
    if 0.46 < u < 0.60:
        return -9 * math.sin(math.pi * (u - 0.46) / 0.14)
    return 0.0


def hitpoints(t):
    cx, cy = W / 2, H / 2
    # two beats a loop: lub-dub
    bt = (t * 2) % 1.0
    beat = math.exp(-((bt - 0.28) % 1.0) * 12) + 0.6 * math.exp(-((bt - 0.40) % 1.0) * 14)
    scale = 1 + 0.10 * beat
    f = 0.08 + 0.12 * periodic_noise(6, t, 5, 0.9)
    f += (0.22 + 0.25 * beat) * disc(cx, cy, 150, 1.5)
    s = ((bt - 0.28) % 1.0)
    for k in range(2):  # a pulse ring off each beat
        ss = s - k * 0.08
        if 0 <= ss < 0.7:
            f += (0.45 - ss * 0.6) * ring(cx, cy, 30 + ss * 300, 3 + ss * 10)
    # the big heart, glowing
    hs = 7 * scale
    hx, hy = cx - 6.5 * hs + 0.5 * hs, cy - 5.5 * hs + 2
    heart = np.zeros((H, W), np.float32)
    for j, row in enumerate(HEART):
        for i, ch in enumerate(row):
            if ch == "X":
                x0, y0 = int(hx + i * hs - hs / 2), int(hy + j * hs - hs / 2)
                heart[max(0, y0):max(0, y0 + int(math.ceil(hs))), max(0, x0):max(0, x0 + int(math.ceil(hs)))] = 1
    shade = np.clip(1 - (YY - (cy - 30)) / 90, 0.3, 1)   # lit from the top
    f += heart * (0.32 + 0.22 * beat) * shade
    f = f * (0.6 + 0.4 * VIG)
    cv = Canvas(ramp_map(f, HP_RAMP))

    # heart outline + highlight in exact colours
    for j, row in enumerate(HEART):
        for i, ch in enumerate(row):
            if ch != "X":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                jj, ii = j + dy, i + dx
                if not (0 <= jj < len(HEART) and 0 <= ii < len(row)) or HEART[jj][ii] != "X":
                    x0, y0 = hx + i * hs, hy + j * hs
                    for q in np.arange(-hs / 2, hs / 2, 0.5):
                        if dx:
                            cv.px(x0 + dx * hs / 2, y0 + q, "#f49098", 0.55 + 0.45 * beat)
                        else:
                            cv.px(x0 + q, y0 + dy * hs / 2, "#f49098", 0.55 + 0.45 * beat)
    for (i, j) in ((2, 1), (3, 1), (1, 2), (1, 3)):  # gloss
        x0, y0 = hx + i * hs - hs / 2, hy + j * hs - hs / 2
        for a in range(int(hs * 0.6)):
            for b in range(int(hs * 0.6)):
                cv.px(x0 + a + 1, y0 + b + 1, "#ffe4e4", 0.35 + 0.3 * beat)
    # cells drifting slowly right to left in two layers
    r = random.Random(61)
    for _ in range(26):
        x0, y0, sp, rad = r.uniform(0, W), r.uniform(8, H - 8), r.choice([1, 2]), r.choice([3, 4, 5])
        x = (x0 - sp * (W + 20) * t) % (W + 20) - 10
        y = y0 + 4 * math.sin(TAU * t * sp + x0)
        al = 0.35 if sp == 1 else 0.6
        for a in np.arange(0, TAU, 0.25):
            cv.px(x + math.cos(a) * rad, y + math.sin(a) * rad * 0.7, "#a01e30", al)
        cv.px(x, y, "#d04450", al * 0.7)
        cv.px(x - 1, y - 1, "#f49098", al * 0.6)
    # the ECG trace: a sweeping head draws the line, the old line fades behind it
    base = cy + 44
    head = (t * 2) % 1.0 * (W + 60) - 30
    beat_w = (W + 60) / 2
    for x in range(W):
        age = (head - x) % (W + 60)
        if age > 300:
            continue
        u = ((x + 30) % beat_w) / beat_w
        y = base + ecg(u) * 0.8
        u2 = ((x + 31) % beat_w) / beat_w
        y2 = base + ecg(u2) * 0.8
        al = max(0.0, 1 - age / 300)
        col = "#ffe4e4" if age < 8 else ("#f49098" if age < 60 else "#d04450")
        cv.line(x, y, x + 1, y2, col, al)
        if age < 4:
            for g in range(1, 4):
                cv.px(x, y - g, "#d04450", 0.4 / g)
                cv.px(x, y + g, "#d04450", 0.4 / g)
    return cv.image()


# --------------------------------------------------------------------------------------------------------------- output

STYLES = [("melee", "Melee", melee), ("sorcery", "Sorcery", sorcery), ("archery", "Archery", archery),
          ("hitpoints", "Hitpoints", hitpoints)]


def in_game(frame, opacity):
    """How it would sit behind the page: the scene at `opacity` over the panel colour, with mock ability tiles."""
    bg = Image.new("RGB", (W, H), hexc("#12100e"))
    img = Image.blend(bg, frame, opacity)
    a = np.asarray(img).copy()
    for i in range(4):  # four see-through tiles with gold edges
        x0, x1, y0, y1 = 22 + i * 100, 22 + i * 100 + 88, 40, 132
        a[y0:y1, x0:x1] = (a[y0:y1, x0:x1] * 0.55 + np.array(hexc("#181512")) * 0.45).astype(np.uint8)
        a[y0, x0:x1] = a[y1 - 1, x0:x1] = hexc("#8a6a30")
        a[y0:y1, x0] = a[y0:y1, x1 - 1] = hexc("#8a6a30")
        a[y0 + 8:y0 + 36, x0 + 30:x0 + 58] = hexc("#2a241e")
    a[10:26, 22:410] = hexc("#2a1e14")
    a[10, 22:410] = a[25, 22:410] = hexc("#d9ad55")
    return Image.fromarray(a, "RGB")


def main():
    sheet_rows = []
    for key, name, fn in STYLES:
        frames = [feather(fn(i / N)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        big[0].save(os.path.join(OUT, f"{key}.gif"), save_all=True, append_images=big[1:],
                    duration=1000 // FPS, loop=0, disposal=1)
        game = [in_game(f, 0.35).resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        game[0].save(os.path.join(OUT, f"{key}-in-page.gif"), save_all=True, append_images=game[1:],
                     duration=1000 // FPS, loop=0, disposal=1)
        sheet_rows.append([frames[k] for k in (0, 12, 24, 36)])
        print("wrote", key)
    pad = 6
    sheet = Image.new("RGB", (4 * W + 5 * pad, 4 * H + 5 * pad), hexc("#0d0b09"))
    for r, row in enumerate(sheet_rows):
        for c, fr in enumerate(row):
            sheet.paste(fr, (pad + c * (W + pad), pad + r * (H + pad)))
    sheet.save(os.path.join(OUT, "0-all-frames.png"))
    # one close-up still each at 3x
    for key, _, fn in STYLES:
        feather(fn(0.5 if key == "melee" else 0.2)).resize((W * 3, H * 3), Image.NEAREST).save(
            os.path.join(OUT, f"{key}-closeup.png"))


if __name__ == "__main__":
    main()
