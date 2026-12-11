#!/usr/bin/env python3
"""Rovlem Idle art generator: item, node and monster sprites drawn from shapes.

Every subject is drawn once in normalized 0..1 coordinates (base shapes, shadows, highlights);
a style decides resolution, anti-aliasing, outline and lighting:
  pixel   - 32x32, hard edges, 1px dark outline (Unity: point filter)
  painted - 128x128, anti-aliased, soft outline, top-left light and a drop shadow

Usage:
  python3 Tools/ArtGen/artgen.py sample            # style comparison sheet -> Tools/ArtGen/out/
  python3 Tools/ArtGen/artgen.py build [style]     # write Assets/Resources/Art/** + contact sheet + anim strips
  python3 Tools/ArtGen/artgen.py backgrounds       # only the Background cosmetic tiles (also part of build)
  python3 Tools/ArtGen/artgen.py cursors           # only the Cursor cosmetic sprites (also part of build)
  python3 Tools/ArtGen/artgen.py buttons           # only the Button cosmetic sprites (also part of build)
  python3 Tools/ArtGen/anim.py preview             # chop_preview.gif + chop_frames.png
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Tools", "ArtGen", "out")
ART = os.path.join(ROOT, "Assets", "Resources", "Art")
OUTLINE = (26, 18, 12, 255)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, f):
    """f < 1 darkens, f > 1 lightens (towards white)."""
    if f <= 1:
        return tuple(int(v * f) for v in c[:3]) + (c[3],)
    return tuple(int(v + (255 - v) * (f - 1)) for v in c[:3]) + (c[3],)


# ---------------------------------------------------------------- canvas

class Canvas:
    """Draws in 0..1 coordinates onto an N x N RGBA image."""

    def __init__(self, n):
        self.n = n
        self.img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def _p(self, x, y):
        return (x * self.n, y * self.n)

    def _box(self, x0, y0, x1, y1):
        a, b = x0 * self.n, y0 * self.n
        return [a, b, max(a, x1 * self.n - 1), max(b, y1 * self.n - 1)]

    def ellipse(self, x0, y0, x1, y1, c):
        self.d.ellipse(self._box(x0, y0, x1, y1), fill=c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle(self._box(x0, y0, x1, y1), fill=c)

    def poly(self, pts, c):
        self.d.polygon([self._p(x, y) for x, y in pts], fill=c)

    def line(self, pts, c, w):
        self.d.line([self._p(x, y) for x, y in pts], fill=c, width=max(1, round(w * self.n)), joint="curve")


# ---------------------------------------------------------------- styles

class Style:
    def __init__(self, name, size, ss, outline_px, painted):
        self.name, self.size, self.ss, self.outline_px, self.painted = name, size, ss, outline_px, painted


STYLES = {
    "pixel": Style("pixel", 32, 1, 1, False),
    "painted": Style("painted", 128, 4, 2.5, True),
}


def render(draw_fn, style):
    n = style.size * style.ss
    cv = Canvas(n)
    draw_fn(cv)
    body = cv.img
    alpha = body.getchannel("A").point(lambda a: 255 if a > 0 else 0)

    if style.painted:
        # Light from the top-left: brighten towards it, darken away from it, inside the shape only.
        light = Image.linear_gradient("L").resize((n, n))
        diag = Image.new("L", (n, n))
        diag.paste(light.rotate(45, resample=Image.BILINEAR, expand=False))
        dark = Image.new("RGBA", (n, n), (0, 0, 0, 255))
        bright = Image.new("RGBA", (n, n), (255, 245, 220, 255))
        shadow_mask = diag.point(lambda v: int(max(0, v - 128) * 0.55))
        bright_mask = diag.point(lambda v: int(max(0, 128 - v) * 0.30))
        lit = body.copy()
        lit.paste(dark, (0, 0), Image.composite(shadow_mask, Image.new("L", (n, n)), alpha))
        lit.paste(bright, (0, 0), Image.composite(bright_mask, Image.new("L", (n, n)), alpha))
        lit.putalpha(body.getchannel("A"))
        body = lit

    # Outline: dilate the silhouette and put a dark copy behind the body.
    radius = max(1, round(style.outline_px * style.ss))
    grown = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    if style.painted:
        # Soft drop shadow under the subject.
        sh = grown.filter(ImageFilter.GaussianBlur(radius * 2)).point(lambda v: int(v * 0.45))
        shadow = Image.new("RGBA", (n, n), (0, 0, 0, 255))
        out.paste(shadow, (0, int(radius * 1.5)), sh)
    out.paste(Image.new("RGBA", (n, n), OUTLINE), (0, 0), grown)
    out.alpha_composite(body)

    if style.ss > 1:
        out = out.resize((style.size, style.size), Image.LANCZOS)
    return out


# ---------------------------------------------------------------- subjects

def log(bark, end):
    bark, end = hexc(bark), hexc(end)

    def draw(c):
        # Body lying diagonally: a thick line with a rounded far end.
        c.line([(0.20, 0.72), (0.70, 0.34)], bark, 0.30)
        c.circle(0.20, 0.72, 0.15, shade(bark, 0.85))
        c.line([(0.26, 0.80), (0.74, 0.44)], shade(bark, 0.70), 0.06)  # underside shadow
        c.line([(0.20, 0.62), (0.58, 0.33)], shade(bark, 1.25), 0.035)  # top highlight
        for t in (0.35, 0.55):
            x, y = 0.20 + (0.70 - 0.20) * t, 0.72 + (0.34 - 0.72) * t
            c.line([(x - 0.06, y - 0.06), (x + 0.03, y + 0.09)], shade(bark, 0.65), 0.025)  # bark cracks
        # Cut end with growth rings.
        c.circle(0.72, 0.36, 0.16, shade(end, 0.80))
        c.circle(0.72, 0.36, 0.13, end)
        c.circle(0.72, 0.36, 0.085, shade(end, 0.85))
        c.circle(0.72, 0.36, 0.06, end)
        c.circle(0.72, 0.36, 0.022, shade(end, 0.75))
    return draw


def ore(rock, metal, specks=5):
    rock, metal = hexc(rock), hexc(metal)

    def draw(c):
        pts = [(0.14, 0.70), (0.22, 0.38), (0.42, 0.22), (0.66, 0.26), (0.84, 0.44), (0.86, 0.70), (0.66, 0.84), (0.32, 0.84)]
        c.poly(pts, rock)
        c.poly([(0.14, 0.70), (0.32, 0.84), (0.66, 0.84), (0.86, 0.70), (0.70, 0.66), (0.40, 0.70)], shade(rock, 0.72))
        c.poly([(0.22, 0.38), (0.42, 0.22), (0.56, 0.26), (0.40, 0.36)], shade(rock, 1.25))
        spots = [(0.36, 0.48, 0.07), (0.58, 0.40, 0.06), (0.66, 0.60, 0.075), (0.44, 0.66, 0.05), (0.26, 0.60, 0.045), (0.74, 0.48, 0.04)]
        for x, y, r in spots[:specks]:
            c.circle(x, y, r, shade(metal, 0.75))
            c.circle(x - r * 0.2, y - r * 0.2, r * 0.7, metal)
            c.circle(x - r * 0.35, y - r * 0.35, r * 0.28, shade(metal, 1.5))
    return draw


def bar(metal):
    metal = hexc(metal)

    def draw(c):
        top = [(0.26, 0.40), (0.66, 0.30), (0.86, 0.42), (0.46, 0.53)]
        front = [(0.12, 0.58), (0.46, 0.53), (0.46, 0.74), (0.14, 0.78)]
        side = [(0.46, 0.53), (0.86, 0.42), (0.88, 0.60), (0.46, 0.74)]
        # Sloped ingot: wide base, narrower top.
        c.poly([(0.12, 0.58), (0.26, 0.40), (0.46, 0.53)], shade(metal, 0.90))
        c.poly(front, shade(metal, 0.85))
        c.poly(side, shade(metal, 0.62))
        c.poly(top, shade(metal, 1.15))
        c.line([(0.32, 0.41), (0.62, 0.34)], shade(metal, 1.6), 0.025)
        c.line([(0.18, 0.62), (0.40, 0.59)], shade(metal, 1.3), 0.02)
    return draw


def shrimp(body):
    body = hexc(body)

    def draw(c):
        # C-shaped curl: head top-left, body arcs round the right, tail tucks in at the bottom.
        cx, cy, R = 0.50, 0.50, 0.24
        angles = [150, 112, 74, 36, -2, -40, -78]
        pts = []
        for i, deg in enumerate(angles):
            a = math.radians(deg)
            pts.append((cx + math.cos(a) * R, cy - math.sin(a) * R, 0.15 - i * 0.013))
        tx, ty, tr = pts[-1]
        c.poly([(tx - 0.02, ty), (tx - 0.20, ty - 0.02), (tx - 0.16, ty + 0.10)], shade(body, 0.80))  # tail fan
        c.line([(tx - 0.03, ty + 0.01), (tx - 0.17, ty + 0.03)], shade(body, 1.2), 0.012)
        for i, (x, y, r) in reversed(list(enumerate(pts))):
            c.circle(x, y + 0.012, r, shade(body, 0.72))
            c.circle(x, y, r * 0.92, body if i % 2 == 0 else shade(body, 0.93))
            c.circle(x - r * 0.25, y - r * 0.35, r * 0.32, shade(body, 1.35))
        hx, hy, hr = pts[0]
        for k in range(3):  # little legs under the body
            x, y, r = pts[2 + k]
            c.line([(x - r * 0.5, y + r * 0.6), (x - r * 0.9, y + r * 1.1)], shade(body, 0.6), 0.015)
        c.line([(hx - 0.06, hy - 0.08), (0.10, 0.12), (0.34, 0.06)], shade(body, 0.55), 0.015)  # antennae
        c.line([(hx - 0.02, hy - 0.10), (0.24, 0.08), (0.46, 0.10)], shade(body, 0.55), 0.012)
        c.circle(hx - 0.04, hy - 0.03, 0.028, (20, 14, 10, 255))
    return draw


def tree(leaf, trunk="#6b4426", shape="round", marks=None, sparkle=None):
    """marks: dark streaks on the trunk (birch); sparkle: glints in the crown (silverbark)."""
    leaf, trunk = hexc(leaf), hexc(trunk)

    def draw(c):
        c.ellipse(0.22, 0.86, 0.78, 0.96, (0, 0, 0, 70))  # ground shadow
        c.poly([(0.44, 0.92), (0.47, 0.55), (0.53, 0.55), (0.56, 0.92)], trunk)
        c.poly([(0.50, 0.92), (0.51, 0.55), (0.53, 0.55), (0.56, 0.92)], shade(trunk, 0.7))
        c.poly([(0.40, 0.93), (0.45, 0.86), (0.48, 0.93)], trunk)
        c.poly([(0.52, 0.93), (0.56, 0.86), (0.62, 0.93)], shade(trunk, 0.8))
        if marks:
            for y, x0, x1 in ((0.62, 0.46, 0.51), (0.72, 0.49, 0.55), (0.82, 0.45, 0.50)):
                c.line([(x0, y), (x1, y)], hexc(marks), 0.03)
        _crown(c, leaf, shape)
        if sparkle:
            for x, y in ((0.34, 0.30), (0.62, 0.22), (0.68, 0.46), (0.44, 0.48)):
                c.rect(x - 0.02, y - 0.02, x + 0.02, y + 0.02, hexc(sparkle))
    return draw


def _crown(c, leaf, shape):
    """Leaves for tree(): pine tiers, willow fronds, or round/oak blobs."""
    if shape == "pine":  # tall conifer: stacked tiers
        for y0, w in ((0.62, 0.34), (0.44, 0.28), (0.26, 0.20)):
            c.poly([(0.50 - w, y0), (0.50, y0 - 0.26), (0.50 + w, y0)], shade(leaf, 0.75))
            c.poly([(0.50 - w + 0.03, y0 - 0.02), (0.50, y0 - 0.26), (0.50 + w - 0.03, y0 - 0.02)], leaf)
            c.poly([(0.50 - w + 0.06, y0 - 0.04), (0.50, y0 - 0.24), (0.50, y0 - 0.04)], shade(leaf, 1.2))
        c.poly([(0.47, 0.02), (0.50, -0.04), (0.53, 0.02)], leaf)
        return
    if shape == "willow":
        c.ellipse(0.18, 0.10, 0.82, 0.58, shade(leaf, 0.8))
        for i in range(9):
            x = 0.20 + i * 0.075
            c.line([(x, 0.30), (x - 0.02, 0.78 - abs(4 - i) * 0.04)], shade(leaf, 0.85 + (i % 2) * 0.2), 0.05)
        c.ellipse(0.24, 0.10, 0.76, 0.46, leaf)
        c.ellipse(0.32, 0.14, 0.56, 0.30, shade(leaf, 1.3))
        return
    blobs = [(0.32, 0.46, 0.17), (0.68, 0.46, 0.17), (0.50, 0.30, 0.21), (0.36, 0.28, 0.14), (0.64, 0.28, 0.14), (0.50, 0.50, 0.16)]
    if shape == "oak":
        blobs = [(0.26, 0.44, 0.17), (0.74, 0.44, 0.17), (0.50, 0.28, 0.22), (0.32, 0.26, 0.16), (0.68, 0.26, 0.16), (0.50, 0.50, 0.18)]
    for x, y, r in blobs:
        c.circle(x, y + 0.03, r, shade(leaf, 0.70))
    for x, y, r in blobs:
        c.circle(x, y, r * 0.93, leaf)
    for x, y, r in blobs[2:5]:
        c.circle(x - r * 0.3, y - r * 0.3, r * 0.45, shade(leaf, 1.22))
    if shape == "oak":
        for x, y in ((0.30, 0.48), (0.62, 0.40), (0.48, 0.56)):
            c.circle(x, y, 0.025, hexc("#a06a2c"))


def chicken():
    white, red, beak = hexc("#efe9de"), hexc("#d23b30"), hexc("#e8a533")

    def draw(c):
        c.ellipse(0.24, 0.86, 0.76, 0.95, (0, 0, 0, 70))
        c.line([(0.42, 0.70), (0.40, 0.88)], beak, 0.03)
        c.line([(0.56, 0.70), (0.58, 0.88)], beak, 0.03)
        c.poly([(0.66, 0.40), (0.86, 0.24), (0.84, 0.48)], shade(white, 0.85))  # tail
        c.ellipse(0.20, 0.36, 0.78, 0.78, white)
        c.ellipse(0.24, 0.58, 0.76, 0.78, shade(white, 0.84))
        c.ellipse(0.40, 0.46, 0.66, 0.64, shade(white, 0.9))  # wing
        c.circle(0.32, 0.32, 0.14, white)  # head
        c.poly([(0.24, 0.18), (0.28, 0.12), (0.32, 0.18), (0.36, 0.13), (0.38, 0.22), (0.26, 0.22)], red)  # comb
        c.poly([(0.16, 0.32), (0.06, 0.36), (0.17, 0.39)], beak)
        c.ellipse(0.18, 0.38, 0.24, 0.48, red)  # wattle
        c.circle(0.28, 0.30, 0.025, (20, 14, 10, 255))
    return draw


def _dummy_post(c, wood):
    """Shared base of the training dummies: a post in a little mound, and a crossbar for arms."""
    c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 70))
    c.ellipse(0.32, 0.82, 0.68, 0.94, hexc("#6b5a3c"))  # mound
    c.rect(0.46, 0.30, 0.54, 0.90, wood)  # post
    c.rect(0.50, 0.30, 0.54, 0.90, shade(wood, 0.8))


def straw_dummy():
    straw, wood, rope = hexc("#d9b85a"), hexc("#8a6034"), hexc("#7a5a2e")

    def draw(c):
        _dummy_post(c, wood)
        c.line([(0.16, 0.42), (0.84, 0.42)], wood, 0.05)  # arms
        for x in (0.14, 0.86):  # straw tufts at the hands
            c.poly([(x - 0.06, 0.36), (x + 0.06, 0.36), (x + 0.04, 0.50), (x - 0.04, 0.50)], straw)
        c.ellipse(0.32, 0.34, 0.68, 0.74, straw)  # body sack
        c.ellipse(0.52, 0.34, 0.68, 0.74, shade(straw, 0.82))
        c.line([(0.34, 0.50), (0.66, 0.50)], rope, 0.025)  # rope belt
        for x in (0.38, 0.46, 0.56, 0.62):  # loose straws at the hem
            c.line([(x, 0.70), (x - 0.02, 0.80)], shade(straw, 0.9), 0.02)
        c.circle(0.50, 0.22, 0.13, straw)  # head
        c.ellipse(0.50, 0.10, 0.63, 0.35, shade(straw, 0.84))
        c.line([(0.44, 0.20), (0.48, 0.24)], rope, 0.02)  # stitched eyes
        c.line([(0.48, 0.20), (0.44, 0.24)], rope, 0.02)
        c.line([(0.54, 0.20), (0.58, 0.24)], rope, 0.02)
        c.line([(0.58, 0.20), (0.54, 0.24)], rope, 0.02)
    return draw


def wooden_dummy():
    wood, light = hexc("#9a6a3a"), hexc("#b8854e")

    def draw(c):
        _dummy_post(c, shade(wood, 0.85))
        c.line([(0.14, 0.40), (0.36, 0.48)], light, 0.07)  # peg arms
        c.line([(0.86, 0.40), (0.64, 0.48)], shade(light, 0.85), 0.07)
        c.ellipse(0.34, 0.32, 0.66, 0.78, light)  # carved torso
        c.ellipse(0.52, 0.32, 0.66, 0.78, shade(light, 0.82))
        for y in (0.44, 0.56, 0.68):  # wood grain
            c.line([(0.40, y), (0.58, y + 0.02)], shade(light, 0.75), 0.015)
        c.circle(0.50, 0.22, 0.12, light)  # head
        c.ellipse(0.50, 0.10, 0.62, 0.34, shade(light, 0.82))
        c.circle(0.50, 0.22, 0.05, hexc("#c23a2a"))  # painted target
        c.circle(0.50, 0.22, 0.02, hexc("#efe8da"))
    return draw


def armoured_dummy():
    wood, iron, bronze = hexc("#8a6034"), hexc("#9aa0a8"), hexc("#c08a3e")

    def draw(c):
        _dummy_post(c, wood)
        c.line([(0.14, 0.40), (0.86, 0.40)], wood, 0.05)  # arms
        _sword(c, (0.84, 0.44), (0.96, 0.14), blade="#b8a07a", guard="#6b4426")  # wooden practice sword
        c.ellipse(0.06, 0.40, 0.26, 0.66, bronze)  # small round shield
        c.ellipse(0.06, 0.40, 0.16, 0.66, shade(bronze, 1.18))
        c.circle(0.16, 0.53, 0.025, shade(bronze, 0.7))
        c.poly([(0.32, 0.34), (0.68, 0.34), (0.64, 0.76), (0.36, 0.76)], iron)  # dented breastplate
        c.poly([(0.50, 0.34), (0.68, 0.34), (0.64, 0.76), (0.50, 0.76)], shade(iron, 0.82))
        c.line([(0.40, 0.48), (0.46, 0.54)], shade(iron, 0.6), 0.02)  # dent
        c.line([(0.36, 0.64), (0.64, 0.64)], shade(iron, 0.7), 0.02)
        c.ellipse(0.36, 0.08, 0.64, 0.34, iron)  # helmet
        c.ellipse(0.50, 0.08, 0.64, 0.34, shade(iron, 0.82))
        c.rect(0.40, 0.20, 0.60, 0.23, (28, 22, 18, 255))  # visor slit
        c.line([(0.50, 0.08), (0.50, 0.02)], hexc("#c23a2a"), 0.03)  # plume
    return draw


def _perp(p0, p1, w):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    return (-dy / L * w, dx / L * w)


def _sword(c, hilt, tip, blade="#c9ced6", guard="#c9a13a", grip="#6b4426"):
    blade, guard, grip = hexc(blade), hexc(guard), hexc(grip)
    t = 0.24  # where the guard sits along hilt->tip
    gx, gy = hilt[0] + (tip[0] - hilt[0]) * t, hilt[1] + (tip[1] - hilt[1]) * t
    px, py = _perp(hilt, tip, 0.13)
    c.line([(gx, gy), tip], shade(blade, 0.75), 0.10)
    c.line([(gx, gy), tip], blade, 0.065)
    c.line([(gx + px * 0.1, gy + py * 0.1), (tip[0] + px * 0.1, tip[1] + py * 0.1)], shade(blade, 1.4), 0.02)
    c.line([hilt, (gx, gy)], grip, 0.06)
    c.line([(gx - px, gy - py), (gx + px, gy + py)], guard, 0.06)
    c.circle(hilt[0], hilt[1], 0.045, guard)


def feather():
    body = hexc("#efe8da")

    def draw(c):
        c.poly([(0.22, 0.84), (0.30, 0.56), (0.48, 0.32), (0.74, 0.14), (0.80, 0.20), (0.66, 0.46), (0.44, 0.68)], body)
        c.poly([(0.22, 0.84), (0.44, 0.68), (0.66, 0.46), (0.80, 0.20), (0.70, 0.52), (0.46, 0.74)], shade(body, 0.80))
        c.line([(0.16, 0.92), (0.30, 0.72), (0.52, 0.46), (0.78, 0.17)], hexc("#9c8f78"), 0.03)
        c.line([(0.38, 0.48), (0.30, 0.56)], shade(body, 0.7), 0.02)
    return draw


def bones():
    ivory = hexc("#e6dcc4")

    def bone(c, a, b):
        c.line([a, b], shade(ivory, 0.75), 0.12)
        c.line([a, b], ivory, 0.08)
        for (x, y) in (a, b):
            px, py = _perp(a, b, 0.055)
            c.circle(x + px, y + py, 0.065, ivory)
            c.circle(x - px, y - py, 0.065, shade(ivory, 0.85))

    def draw(c):
        bone(c, (0.22, 0.24), (0.78, 0.78))
        bone(c, (0.78, 0.24), (0.22, 0.78))
    return draw


def coins():
    gold = hexc("#e2b23f")

    def draw(c):
        for i, (x, y) in enumerate([(0.30, 0.74), (0.30, 0.66), (0.30, 0.58), (0.30, 0.50)]):
            c.ellipse(x - 0.20, y - 0.07, x + 0.20, y + 0.09, shade(gold, 0.62))
            c.ellipse(x - 0.20, y - 0.09, x + 0.20, y + 0.06, gold if i % 2 == 0 else shade(gold, 0.92))
        c.circle(0.64, 0.58, 0.24, shade(gold, 0.62))
        c.circle(0.62, 0.56, 0.22, gold)
        c.circle(0.62, 0.56, 0.15, shade(gold, 0.82))
        c.circle(0.60, 0.54, 0.11, gold)
        c.circle(0.55, 0.47, 0.05, shade(gold, 1.5))
    return draw


def nest():
    twig, egg = hexc("#8a6237"), hexc("#bfe0e8")

    def draw(c):
        c.ellipse(0.10, 0.42, 0.90, 0.86, shade(twig, 0.7))
        c.ellipse(0.12, 0.40, 0.88, 0.78, twig)
        c.ellipse(0.22, 0.44, 0.78, 0.64, shade(twig, 0.5))
        for x in (0.36, 0.50, 0.62):
            c.ellipse(x - 0.08, 0.38, x + 0.08, 0.58, shade(egg, 0.8))
            c.ellipse(x - 0.07, 0.38, x + 0.06, 0.55, egg)
            c.circle(x - 0.03, 0.43, 0.02, shade(egg, 1.4))
        for k in range(4):
            y = 0.66 + k * 0.04
            c.line([(0.16 + k * 0.03, y), (0.84 - k * 0.04, y - 0.03)], shade(twig, 1.25 if k % 2 else 0.8), 0.02)
    return draw


def coal():
    lump = hexc("#2a2725")

    def draw(c):
        for x, y, r in [(0.34, 0.62, 0.20), (0.64, 0.64, 0.19), (0.50, 0.40, 0.20)]:
            c.circle(x, y + 0.02, r, shade(lump, 0.6))
            c.circle(x, y, r * 0.92, lump)
            c.poly([(x - r * 0.5, y - r * 0.2), (x - r * 0.1, y - r * 0.6), (x + r * 0.1, y - r * 0.3)], hexc("#5d5a58"))
            c.circle(x - r * 0.35, y - r * 0.4, r * 0.12, hexc("#8f8c88"))
    return draw


def rock_node(rock, metal, dark_specks=False, style="specks"):
    """style: "specks" (ore nuggets), "vein" (thick seams of ore), "star" (a fallen star: glowing cracks) or "crystal"
    (gem crystals growing out of the rock)."""
    rock, metal = hexc(rock), hexc(metal)

    def draw(c):
        c.ellipse(0.06, 0.82, 0.94, 0.96, (0, 0, 0, 70))
        c.poly([(0.06, 0.88), (0.12, 0.52), (0.30, 0.28), (0.56, 0.18), (0.80, 0.30), (0.94, 0.58), (0.92, 0.88)], rock)
        c.poly([(0.06, 0.88), (0.30, 0.74), (0.62, 0.78), (0.92, 0.68), (0.92, 0.88)], shade(rock, 0.70))
        c.poly([(0.12, 0.52), (0.30, 0.28), (0.56, 0.18), (0.48, 0.32), (0.26, 0.46)], shade(rock, 1.25))
        c.line([(0.56, 0.18), (0.58, 0.48), (0.80, 0.62)], shade(rock, 0.8), 0.02)  # crack
        if style == "vein":
            for pts in ([(0.12, 0.62), (0.34, 0.50), (0.52, 0.58), (0.86, 0.44)], [(0.24, 0.80), (0.46, 0.70), (0.70, 0.76), (0.90, 0.66)],
                        [(0.30, 0.36), (0.44, 0.30), (0.60, 0.36)]):
                c.line(pts, shade(metal, 0.6), 0.07)
                c.line(pts, metal, 0.045)
                c.line(pts[1:3], shade(metal, 1.4), 0.02)
            return
        if style == "crystal":
            for x, y, w, h in ((0.30, 0.62, 0.10, 0.30), (0.46, 0.50, 0.12, 0.38), (0.64, 0.58, 0.09, 0.28), (0.78, 0.70, 0.07, 0.18)):
                c.poly([(x - w, y), (x, y - h), (x + w, y), (x, y + w * 0.8)], shade(metal, 0.65))
                c.poly([(x - w * 0.7, y), (x, y - h * 0.9), (x + w * 0.5, y)], metal)
                c.line([(x - w * 0.2, y - h * 0.15), (x, y - h * 0.75)], shade(metal, 1.6), 0.02)
            return
        if style == "star":
            for pts in ([(0.50, 0.22), (0.46, 0.42), (0.30, 0.56), (0.18, 0.70)], [(0.46, 0.42), (0.64, 0.56), (0.84, 0.62)],
                        [(0.64, 0.56), (0.60, 0.80)], [(0.30, 0.56), (0.40, 0.82)]):
                c.line(pts, shade(metal, 0.7), 0.06)
                c.line(pts, metal, 0.035)
            c.circle(0.46, 0.42, 0.08, metal)
            c.circle(0.45, 0.41, 0.04, hexc("#fff6dc"))
            return
        for x, y, r in [(0.30, 0.50, 0.07), (0.46, 0.40, 0.06), (0.70, 0.44, 0.075), (0.62, 0.64, 0.06), (0.38, 0.68, 0.055), (0.80, 0.70, 0.045), (0.20, 0.72, 0.04)]:
            c.circle(x, y, r, shade(metal, 0.7))
            c.circle(x - r * 0.15, y - r * 0.15, r * 0.75, metal)
            c.circle(x - r * 0.35, y - r * 0.35, r * 0.3, hexc("#8f8c88") if dark_specks else shade(metal, 1.5))
    return draw


def fishing_spot():
    water, foam = hexc("#3f7fa6"), hexc("#bfe2f0")

    def draw(c):
        c.ellipse(0.04, 0.40, 0.96, 0.94, shade(water, 0.7))
        c.ellipse(0.06, 0.40, 0.94, 0.90, water)
        c.ellipse(0.20, 0.50, 0.80, 0.80, shade(water, 1.15))
        c.ellipse(0.30, 0.56, 0.70, 0.74, water)
        c.ellipse(0.40, 0.60, 0.60, 0.70, shade(water, 1.25))
        for x, y, r in [(0.26, 0.30, 0.04), (0.34, 0.20, 0.03), (0.72, 0.26, 0.035), (0.66, 0.14, 0.025)]:
            c.circle(x, y, r, foam)
        # A shrimp jumping out of the water.
        body = hexc("#d9a39a")
        for i, (x, y) in enumerate([(0.48, 0.44), (0.54, 0.36), (0.60, 0.32), (0.66, 0.34)]):
            c.circle(x, y, 0.06 - i * 0.008, body)
        c.circle(0.46, 0.44, 0.018, (20, 14, 10, 255))
    return draw


def goblin():
    skin, cloth = hexc("#6f9e3e"), hexc("#7a5532")

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        c.rect(0.36, 0.80, 0.44, 0.92, shade(skin, 0.7))
        c.rect(0.56, 0.80, 0.64, 0.92, shade(skin, 0.7))
        c.poly([(0.28, 0.84), (0.34, 0.54), (0.66, 0.54), (0.72, 0.84)], cloth)  # tunic
        c.poly([(0.50, 0.54), (0.66, 0.54), (0.72, 0.84), (0.52, 0.84)], shade(cloth, 0.75))
        c.line([(0.72, 0.60), (0.86, 0.36)], hexc("#5a3b1f"), 0.06)  # club
        c.circle(0.87, 0.33, 0.07, hexc("#6b4426"))
        c.poly([(0.20, 0.28), (0.04, 0.18), (0.24, 0.40)], skin)  # ears
        c.poly([(0.80, 0.28), (0.96, 0.18), (0.76, 0.40)], skin)
        c.circle(0.50, 0.36, 0.25, skin)  # head
        c.ellipse(0.30, 0.42, 0.70, 0.62, shade(skin, 0.82))
        c.circle(0.40, 0.33, 0.055, hexc("#f2d23c"))
        c.circle(0.60, 0.33, 0.055, hexc("#f2d23c"))
        c.circle(0.41, 0.34, 0.025, (20, 14, 10, 255))
        c.circle(0.59, 0.34, 0.025, (20, 14, 10, 255))
        c.line([(0.40, 0.50), (0.60, 0.50)], shade(skin, 0.45), 0.025)  # mouth
        c.poly([(0.44, 0.50), (0.46, 0.55), (0.48, 0.50)], hexc("#f0ead8"))  # tooth
    return draw


def player():
    steel, cloth, skin = hexc("#a9b0ba"), hexc("#7a2f2a"), hexc("#e0b48e")

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        c.rect(0.38, 0.78, 0.46, 0.92, hexc("#4a3423"))
        c.rect(0.54, 0.78, 0.62, 0.92, hexc("#4a3423"))
        c.poly([(0.30, 0.82), (0.34, 0.48), (0.66, 0.48), (0.70, 0.82)], cloth)  # tunic
        c.poly([(0.50, 0.48), (0.66, 0.48), (0.70, 0.82), (0.50, 0.82)], shade(cloth, 0.75))
        c.rect(0.32, 0.64, 0.68, 0.69, hexc("#5a3b1f"))  # belt
        c.circle(0.50, 0.33, 0.15, skin)
        c.poly([(0.33, 0.32), (0.36, 0.16), (0.50, 0.10), (0.64, 0.16), (0.67, 0.32)], steel)  # helmet
        c.poly([(0.50, 0.10), (0.64, 0.16), (0.67, 0.32), (0.56, 0.32)], shade(steel, 0.75))
        c.rect(0.48, 0.28, 0.52, 0.42, steel)  # nose guard
        c.circle(0.43, 0.36, 0.02, (20, 14, 10, 255))
        c.circle(0.57, 0.36, 0.02, (20, 14, 10, 255))
        _sword(c, (0.76, 0.84), (0.92, 0.30))
        c.circle(0.24, 0.66, 0.15, hexc("#6b4426"))  # shield
        c.circle(0.24, 0.66, 0.11, hexc("#8a5a32"))
        c.circle(0.24, 0.66, 0.04, hexc("#c9a13a"))
    return draw


# ---- skill / UI icons

def _skill_tool_xf(pts):
    """Shared placement for the skill tool icons: scaled to 86% about the centre so blades keep off the edge."""
    return [(0.50 + 0.86 * (x - 0.55), 0.51 + 0.86 * (y - 0.50)) for x, y in pts]


def _skill_tool_handle(c, X):
    wood, dark, light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    c.line(X([(0.18, 0.92), (0.64, 0.14)]), wood, 0.10)
    c.line(X([(0.20, 0.86), (0.60, 0.18)]), light, 0.03)
    c.poly(X([(0.15, 0.88), (0.25, 0.94), (0.21, 0.99), (0.11, 0.93)]), dark)  # pommel


def _axe_head(steel, dark, light):
    def draw(c):
        X = _skill_tool_xf
        _skill_tool_handle(c, X)
        c.poly(X([(0.46, 0.10), (0.70, 0.12), (0.94, 0.04), (0.98, 0.40), (0.86, 0.56), (0.80, 0.34), (0.62, 0.36), (0.44, 0.30)]), steel)
        c.poly(X([(0.80, 0.34), (0.86, 0.56), (0.98, 0.40), (0.90, 0.36)]), dark)  # beard
        c.line(X([(0.94, 0.06), (0.97, 0.40)]), light, 0.035)  # edge
        c.poly(X([(0.46, 0.10), (0.58, 0.10), (0.56, 0.34), (0.44, 0.30)]), dark)  # socket
    return draw


def _pickaxe_head(steel, dark, light):
    def draw(c):
        X = _skill_tool_xf
        _skill_tool_handle(c, X)
        # Curved head across the top of the handle: thick in the middle, tapering to points.
        c.poly(X([(0.14, 0.30), (0.30, 0.12), (0.52, 0.02), (0.74, 0.06), (0.96, 0.24), (1.00, 0.46),
                  (0.86, 0.32), (0.70, 0.22), (0.56, 0.22), (0.40, 0.26)]), steel)
        c.poly(X([(0.14, 0.30), (0.40, 0.26), (0.56, 0.22), (0.70, 0.22), (0.86, 0.32), (1.00, 0.46),
                  (0.84, 0.26), (0.68, 0.16), (0.52, 0.16), (0.34, 0.20)]), dark)  # underside
        c.line(X([(0.32, 0.12), (0.52, 0.04), (0.74, 0.08), (0.94, 0.25)]), light, 0.03)  # top edge
        c.poly(X([(0.52, 0.04), (0.66, 0.06), (0.66, 0.24), (0.54, 0.24)]), dark)  # socket
    return draw


def icon_axe():
    """Woodcutting: a slanted bearded axe. The shop's tool_axe tiers reuse this shape in their metal."""
    return _axe_head(hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0"))


def icon_pickaxe():
    """Mining: a slanted heavy pickaxe, same handle and placement as icon_axe."""
    return _pickaxe_head(hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0"))


def icon_fish():
    body = hexc("#4f97bd")

    def draw(c):
        c.poly([(0.70, 0.50), (0.94, 0.30), (0.90, 0.50), (0.94, 0.72)], shade(body, 0.8))
        c.ellipse(0.08, 0.30, 0.78, 0.72, body)
        c.ellipse(0.12, 0.50, 0.74, 0.72, shade(body, 0.75))
        c.poly([(0.36, 0.32), (0.50, 0.18), (0.58, 0.34)], shade(body, 0.8))
        c.circle(0.24, 0.44, 0.04, (20, 14, 10, 255))
        c.circle(0.40, 0.42, 0.05, shade(body, 1.4))
    return draw


def icon_anvil():
    """Smithing: a cross-peen hammer raised over a glowing bar on the anvil, sparks flying."""
    iron = hexc("#6f7680")
    wood, wood_dark, wood_light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    steel, steel_dark, steel_light = hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0")

    def draw(c):
        c.poly([(0.10, 0.40), (0.80, 0.40), (0.92, 0.30), (0.92, 0.48), (0.70, 0.56), (0.30, 0.56), (0.10, 0.50)], iron)
        c.poly([(0.10, 0.40), (0.80, 0.40), (0.92, 0.30), (0.20, 0.30)], shade(iron, 1.3))
        c.rect(0.38, 0.56, 0.62, 0.74, shade(iron, 0.8))
        c.poly([(0.24, 0.88), (0.32, 0.74), (0.68, 0.74), (0.76, 0.88)], shade(iron, 0.7))
        c.rect(0.22, 0.34, 0.54, 0.40, hexc("#e8822f"))  # hot bar
        c.rect(0.26, 0.35, 0.50, 0.38, hexc("#f6d04a"))
        for x, y, r in ((0.22, 0.22, 0.025), (0.14, 0.30, 0.02), (0.30, 0.16, 0.02), (0.18, 0.14, 0.015)):
            c.rect(x - r, y - r, x + r, y + r, hexc("#f6d04a"))  # sparks

        # Hammer in a local frame: u runs up the handle from the grip, v across it.
        (gx, gy), a, n = (0.60, 0.86), math.radians(-60), 0.58
        ca, sa = math.cos(a), math.sin(a)

        def T(pts, k=1.0):  # k scales head shapes about the handle's end
            return [(gx + uu * ca - vv * sa, gy + uu * sa + vv * ca) for uu, vv in ((n + (u - n) * k, v * k) for u, v in pts)]

        c.line(T([(0, 0), (n, 0)]), wood, 0.085)
        c.line(T([(0.04, -0.02), (n - 0.04, -0.02)]), wood_light, 0.02)
        c.poly(T([(-0.02, -0.05), (0.06, -0.05), (0.06, 0.05), (-0.02, 0.05)]), wood_dark)  # grip wrap
        k = 1.45
        c.poly(T([(n - 0.08, -0.16), (n + 0.08, -0.16), (n + 0.08, 0.02), (n + 0.05, 0.20), (n - 0.05, 0.20), (n - 0.08, 0.02)], k), steel)
        c.poly(T([(n + 0.02, -0.16), (n + 0.08, -0.16), (n + 0.08, 0.02), (n + 0.05, 0.20), (n + 0.01, 0.20)], k), steel_dark)
        c.poly(T([(n - 0.09, -0.19), (n + 0.09, -0.19), (n + 0.09, -0.14), (n - 0.09, -0.14)], k), steel_light)  # face
        c.line(T([(n - 0.06, -0.12), (n - 0.04, 0.16)], k), steel_light, 0.02)
    return draw


def icon_pot():
    pot = hexc("#4a4642")

    def draw(c):
        for x, h in ((0.34, 0.22), (0.50, 0.30), (0.66, 0.22)):
            c.poly([(x - 0.08, 0.92), (x, 0.92 - h), (x + 0.08, 0.92)], hexc("#e8822f"))
            c.poly([(x - 0.04, 0.92), (x, 0.92 - h * 0.55), (x + 0.04, 0.92)], hexc("#f6d04a"))
        c.ellipse(0.14, 0.30, 0.86, 0.80, pot)
        c.ellipse(0.18, 0.56, 0.82, 0.80, shade(pot, 0.7))
        c.ellipse(0.16, 0.24, 0.84, 0.40, shade(pot, 1.3))
        c.ellipse(0.22, 0.26, 0.78, 0.38, hexc("#d9a26a"))  # stew
        c.circle(0.10, 0.36, 0.05, pot)
        c.circle(0.90, 0.36, 0.05, pot)
        for x, y in ((0.38, 0.16), (0.56, 0.10)):
            c.circle(x, y, 0.04, (230, 230, 230, 160))
    return draw


def icon_sword():
    def draw(c):
        _sword(c, (0.18, 0.84), (0.86, 0.14))
    return draw


def icon_mace():
    def draw(c):
        c.line([(0.22, 0.86), (0.56, 0.42)], hexc("#7a5130"), 0.07)
        c.circle(0.22, 0.86, 0.05, hexc("#c9a13a"))
        for a in range(0, 360, 45):
            r = math.radians(a)
            c.poly([(0.64 + math.cos(r) * 0.13, 0.32 + math.sin(r) * 0.13), (0.64 + math.cos(r + 0.3) * 0.24, 0.32 + math.sin(r + 0.3) * 0.24), (0.64 + math.cos(r + 0.6) * 0.13, 0.32 + math.sin(r + 0.6) * 0.13)], hexc("#7d848e"))
        c.circle(0.64, 0.32, 0.16, hexc("#8d949e"))
        c.circle(0.60, 0.28, 0.05, hexc("#d5dae0"))
    return draw


def icon_shield():
    wood, rim = hexc("#6489b3"), hexc("#c9a13a")

    def draw(c):
        c.poly([(0.14, 0.14), (0.86, 0.14), (0.84, 0.52), (0.50, 0.92), (0.16, 0.52)], rim)
        c.poly([(0.20, 0.20), (0.80, 0.20), (0.78, 0.50), (0.50, 0.84), (0.22, 0.50)], wood)
        c.poly([(0.50, 0.20), (0.80, 0.20), (0.78, 0.50), (0.50, 0.84)], shade(wood, 0.78))
        c.line([(0.50, 0.24), (0.50, 0.78)], rim, 0.05)
        c.line([(0.26, 0.40), (0.74, 0.40)], rim, 0.05)
    return draw


def icon_heart():
    red = hexc("#c9566b")

    def draw(c):
        c.circle(0.34, 0.38, 0.20, red)
        c.circle(0.66, 0.38, 0.20, red)
        c.poly([(0.15, 0.44), (0.50, 0.88), (0.85, 0.44), (0.50, 0.40)], red)
        c.poly([(0.50, 0.40), (0.85, 0.44), (0.50, 0.88)], shade(red, 0.78))
        c.circle(0.30, 0.32, 0.06, shade(red, 1.5))
    return draw


def icon_chest():
    wood, band = hexc("#8a5a32"), hexc("#c9a13a")

    def draw(c):
        c.rect(0.12, 0.44, 0.88, 0.86, wood)
        c.rect(0.12, 0.70, 0.88, 0.86, shade(wood, 0.75))
        c.poly([(0.12, 0.44), (0.16, 0.24), (0.50, 0.16), (0.84, 0.24), (0.88, 0.44)], shade(wood, 1.15))
        for x in (0.24, 0.76):
            c.rect(x - 0.04, 0.20, x + 0.04, 0.86, band)
        c.rect(0.12, 0.42, 0.88, 0.48, band)
        c.rect(0.44, 0.44, 0.56, 0.60, shade(band, 1.2))
        c.rect(0.48, 0.50, 0.52, 0.56, (20, 14, 10, 255))
    return draw


def icon_crossed_swords():
    def draw(c):
        _sword(c, (0.16, 0.86), (0.86, 0.16))
        _sword(c, (0.84, 0.86), (0.14, 0.16))
    return draw


# ---- pets (32x32 critters, facing left)

def _eye(c, x, y, r=0.035):
    c.circle(x, y, r, (20, 14, 10, 255))
    c.circle(x - r * 0.3, y - r * 0.3, r * 0.35, (255, 255, 255, 255))


def pet_beaver():
    fur, dark = hexc("#8a5a32"), hexc("#4a3423")

    def draw(c):
        c.ellipse(0.52, 0.56, 0.96, 0.80, dark)  # paddle tail
        c.line([(0.60, 0.62), (0.90, 0.70)], shade(dark, 1.4), 0.02)
        c.ellipse(0.22, 0.38, 0.78, 0.88, fur)
        c.ellipse(0.30, 0.60, 0.70, 0.88, shade(fur, 1.25))
        c.circle(0.30, 0.38, 0.20, fur)
        c.circle(0.20, 0.22, 0.06, shade(fur, 0.75))
        c.circle(0.40, 0.20, 0.06, shade(fur, 0.75))
        c.ellipse(0.10, 0.40, 0.30, 0.54, shade(fur, 1.3))  # muzzle
        c.circle(0.12, 0.42, 0.035, dark)
        c.rect(0.16, 0.52, 0.24, 0.62, (245, 240, 225, 255))  # teeth
        _eye(c, 0.28, 0.34)
    return draw


def pet_mole():
    fur, pink = hexc("#4a4652"), hexc("#e79a9a")

    def draw(c):
        c.ellipse(0.16, 0.36, 0.88, 0.90, fur)
        c.ellipse(0.24, 0.40, 0.60, 0.60, shade(fur, 1.3))
        c.ellipse(0.04, 0.50, 0.24, 0.64, pink)  # big nose
        for x in (0.22, 0.30, 0.66, 0.74):
            c.ellipse(x, 0.80, x + 0.12, 0.92, pink)  # paws
        _eye(c, 0.30, 0.50, 0.025)
    return draw


def pet_otter():
    fur, cream = hexc("#7a5a3c"), hexc("#e8d6b4")

    def draw(c):
        c.line([(0.62, 0.80), (0.92, 0.60)], fur, 0.10)  # tail
        c.ellipse(0.20, 0.36, 0.72, 0.92, fur)
        c.ellipse(0.28, 0.46, 0.58, 0.88, cream)
        c.circle(0.36, 0.30, 0.20, fur)
        c.ellipse(0.22, 0.30, 0.50, 0.46, cream)
        c.circle(0.22, 0.14, 0.05, shade(fur, 0.8))
        c.circle(0.50, 0.14, 0.05, shade(fur, 0.8))
        c.circle(0.36, 0.34, 0.035, (30, 20, 14, 255))
        _eye(c, 0.28, 0.26)
        _eye(c, 0.44, 0.26)
        c.line([(0.20, 0.38), (0.06, 0.36)], shade(cream, 0.7), 0.012)
        c.line([(0.52, 0.38), (0.66, 0.36)], shade(cream, 0.7), 0.012)
        fish = hexc("#4f97bd")
        c.ellipse(0.30, 0.58, 0.62, 0.70, fish)  # holding a fish
        c.poly([(0.62, 0.64), (0.72, 0.56), (0.72, 0.72)], fish)
    return draw


def pet_salamander():
    skin, spot, flame = hexc("#e0663a"), hexc("#f6d04a"), hexc("#f6a33a")

    def draw(c):
        c.line([(0.60, 0.72), (0.86, 0.66), (0.90, 0.46)], skin, 0.09)  # tail
        c.poly([(0.86, 0.46), (0.82, 0.24), (0.92, 0.34), (0.96, 0.22), (0.98, 0.44)], flame)
        c.poly([(0.88, 0.42), (0.88, 0.32), (0.94, 0.38)], spot)
        c.ellipse(0.22, 0.52, 0.70, 0.80, skin)
        for x in (0.28, 0.58):
            c.line([(x, 0.74), (x - 0.06, 0.90)], shade(skin, 0.8), 0.05)
        c.ellipse(0.06, 0.42, 0.38, 0.66, skin)  # head
        for x, y in ((0.36, 0.60), (0.50, 0.64), (0.62, 0.60)):
            c.circle(x, y, 0.035, spot)
        _eye(c, 0.20, 0.50)
        c.line([(0.08, 0.58), (0.20, 0.60)], shade(skin, 0.55), 0.015)
    return draw


def pet_raccoon():
    fur, mask = hexc("#8d8a86"), hexc("#2a2725")

    def draw(c):
        for i in range(4):  # striped tail
            c.circle(0.72 + i * 0.05, 0.70 - i * 0.10, 0.09, mask if i % 2 else fur)
        c.ellipse(0.20, 0.40, 0.72, 0.92, fur)
        c.ellipse(0.30, 0.56, 0.62, 0.90, shade(fur, 1.3))
        c.circle(0.36, 0.34, 0.22, fur)
        c.poly([(0.16, 0.24), (0.20, 0.06), (0.30, 0.18)], fur)
        c.poly([(0.42, 0.18), (0.52, 0.06), (0.56, 0.24)], fur)
        c.ellipse(0.16, 0.26, 0.56, 0.40, mask)  # bandit mask
        c.ellipse(0.24, 0.38, 0.48, 0.52, shade(fur, 1.4))
        c.circle(0.36, 0.42, 0.03, mask)
        _eye(c, 0.26, 0.32)
        _eye(c, 0.46, 0.32)
    return draw


def pet_wolf():
    fur, cream = hexc("#9aa0a8"), hexc("#e8e2d6")

    def draw(c):
        c.poly([(0.66, 0.66), (0.94, 0.40), (0.88, 0.70)], shade(fur, 0.8))  # tail
        c.ellipse(0.26, 0.44, 0.78, 0.88, fur)
        c.ellipse(0.32, 0.62, 0.62, 0.88, cream)
        c.poly([(0.20, 0.30), (0.24, 0.04), (0.38, 0.22)], fur)  # ears
        c.poly([(0.44, 0.22), (0.56, 0.04), (0.60, 0.30)], fur)
        c.poly([(0.24, 0.20), (0.26, 0.10), (0.33, 0.20)], hexc("#e79a9a"))
        c.circle(0.40, 0.36, 0.20, fur)
        c.poly([(0.08, 0.44), (0.30, 0.34), (0.34, 0.54), (0.12, 0.54)], cream)  # snout
        c.circle(0.09, 0.46, 0.035, (20, 14, 10, 255))
        _eye(c, 0.34, 0.32)
        _eye(c, 0.50, 0.32)
    return draw


def pet_boar():
    fur, snout = hexc("#6b4a36"), hexc("#d99a8a")

    def draw(c):
        c.ellipse(0.24, 0.34, 0.92, 0.84, fur)
        for x in range(5):  # bristles
            c.poly([(0.40 + x * 0.09, 0.38), (0.44 + x * 0.09, 0.26), (0.48 + x * 0.09, 0.38)], shade(fur, 0.7))
        for x in (0.34, 0.50, 0.70, 0.82):
            c.rect(x, 0.78, x + 0.07, 0.92, shade(fur, 0.7))
        c.circle(0.28, 0.52, 0.20, fur)
        c.poly([(0.24, 0.36), (0.30, 0.22), (0.38, 0.36)], shade(fur, 0.8))
        c.ellipse(0.04, 0.50, 0.22, 0.68, snout)
        c.circle(0.09, 0.58, 0.02, (60, 30, 25, 255))
        c.circle(0.16, 0.58, 0.02, (60, 30, 25, 255))
        c.poly([(0.20, 0.66), (0.14, 0.52), (0.24, 0.62)], (245, 240, 225, 255))  # tusk
        _eye(c, 0.28, 0.46)
    return draw


def pet_tortoise():
    shell, skin = hexc("#5f8a3a"), hexc("#a8a070")

    def draw(c):
        for x in (0.24, 0.40, 0.62, 0.76):
            c.rect(x, 0.70, x + 0.10, 0.86, skin)
        c.ellipse(0.04, 0.48, 0.30, 0.70, skin)  # head
        _eye(c, 0.12, 0.56, 0.03)
        c.ellipse(0.18, 0.24, 0.92, 0.82, shade(shell, 0.75))
        c.ellipse(0.20, 0.22, 0.90, 0.76, shell)
        for x, y in ((0.40, 0.42), (0.58, 0.36), (0.74, 0.46), (0.50, 0.58), (0.68, 0.62)):
            c.circle(x, y, 0.07, shade(shell, 1.3))
            c.circle(x, y, 0.045, shell)
        c.rect(0.20, 0.70, 0.90, 0.74, shade(skin, 1.1))
    return draw


def pet_phoenix():
    body, wing, flame, beak = hexc("#e8542e"), hexc("#c23a22"), hexc("#f6d04a"), hexc("#f2a23a")

    def draw(c):
        for x, h in ((0.36, 0.20), (0.48, 0.28), (0.60, 0.20)):  # flame crest
            c.poly([(x - 0.07, 0.30), (x, 0.30 - h), (x + 0.07, 0.30)], flame)
        c.poly([(0.70, 0.62), (0.96, 0.50), (0.90, 0.72)], flame)  # tail
        c.circle(0.48, 0.58, 0.32, body)
        c.ellipse(0.52, 0.52, 0.80, 0.78, wing)
        c.ellipse(0.26, 0.62, 0.52, 0.86, shade(body, 1.35))
        c.poly([(0.16, 0.50), (0.02, 0.56), (0.18, 0.60)], beak)
        _eye(c, 0.30, 0.46, 0.04)
        c.line([(0.40, 0.90), (0.38, 0.98)], beak, 0.03)
        c.line([(0.56, 0.90), (0.58, 0.98)], beak, 0.03)
    return draw


def icon_paw():
    pad = hexc("#e7a2a8")

    def draw(c):
        c.ellipse(0.26, 0.48, 0.74, 0.88, pad)
        c.ellipse(0.30, 0.66, 0.70, 0.88, shade(pad, 0.85))
        for x, y in ((0.18, 0.40), (0.36, 0.22), (0.62, 0.22), (0.80, 0.40)):
            c.ellipse(x - 0.09, y - 0.11, x + 0.09, y + 0.11, pad)
            c.circle(x - 0.02, y - 0.04, 0.03, shade(pad, 1.4))
    return draw


def icon_book_check():
    cover, page, tick = hexc("#7a2f2a"), hexc("#efe3cc"), hexc("#79a85a")

    def draw(c):
        c.rect(0.14, 0.12, 0.82, 0.90, cover)
        c.rect(0.20, 0.14, 0.86, 0.86, page)
        c.rect(0.20, 0.80, 0.86, 0.86, shade(page, 0.8))
        c.rect(0.14, 0.12, 0.24, 0.90, shade(cover, 0.75))
        for y in (0.26, 0.36):
            c.line([(0.32, y), (0.76, y)], shade(page, 0.7), 0.03)
        c.line([(0.34, 0.58), (0.48, 0.72), (0.80, 0.40)], tick, 0.09)
    return draw


def icon_chart():
    paper, bars = hexc("#efe3cc"), [hexc("#d27a3c"), hexc("#79a85a"), hexc("#6489b3")]

    def draw(c):
        c.rect(0.10, 0.12, 0.90, 0.88, paper)
        c.rect(0.10, 0.80, 0.90, 0.88, shade(paper, 0.8))
        for i, (h, col) in enumerate(zip((0.30, 0.48, 0.62), bars)):
            x = 0.20 + i * 0.22
            c.rect(x, 0.78 - h, x + 0.14, 0.78, col)
            c.rect(x, 0.78 - h, x + 0.05, 0.78, shade(col, 1.3))
        c.line([(0.16, 0.78), (0.84, 0.78)], shade(paper, 0.5), 0.03)
    return draw


def icon_exchange():
    """Price board: a zig-zag price line over a gold coin."""
    board, line, gold = hexc("#2f3b45"), hexc("#79a85a"), hexc("#e2b23f")

    def draw(c):
        c.rect(0.08, 0.14, 0.92, 0.80, shade(board, 0.7))
        c.rect(0.12, 0.18, 0.88, 0.76, board)
        for y in (0.34, 0.52):
            c.line([(0.14, y), (0.86, y)], shade(board, 1.3), 0.02)
        c.line([(0.16, 0.66), (0.32, 0.48), (0.46, 0.58), (0.62, 0.32), (0.84, 0.24)], line, 0.06)
        c.circle(0.74, 0.76, 0.16, shade(gold, 0.75))
        c.circle(0.74, 0.76, 0.12, gold)
        c.circle(0.70, 0.72, 0.04, shade(gold, 1.35))
    return draw


# ---------------------------------------------------------------- shop (tools, know-how, workers)

METALS = {"bronze": "#c58a45", "iron": "#9aa0a8", "steel": "#c9d6e4", "duskite": "#8a68c0", "starsteel": "#7fe3e0"}


def tool_axe(metal):
    m = hexc(metal)
    return _axe_head(m, shade(m, 0.66), shade(m, 1.4))


def tool_pickaxe(metal):
    m = hexc(metal)
    return _pickaxe_head(m, shade(m, 0.66), shade(m, 1.4))


def tool_harpoon(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.14, 0.90), (0.70, 0.30)], hexc("#7a5130"), 0.06)
        c.line([(0.14, 0.90), (0.30, 0.72)], hexc("#d9c79a"), 0.07)  # grip wrap
        c.poly([(0.66, 0.26), (0.90, 0.08), (0.74, 0.34)], m)
        c.poly([(0.66, 0.26), (0.60, 0.20), (0.70, 0.24)], shade(m, 0.72))  # barbs
        c.poly([(0.74, 0.34), (0.80, 0.40), (0.76, 0.30)], shade(m, 0.72))
        c.line([(0.72, 0.24), (0.88, 0.10)], shade(m, 1.5), 0.02)
    return draw


def tool_hammer(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.20, 0.90), (0.58, 0.34)], hexc("#7a5130"), 0.07)
        c.poly([(0.36, 0.30), (0.62, 0.08), (0.86, 0.36), (0.60, 0.58)], shade(m, 0.72))
        c.poly([(0.36, 0.30), (0.62, 0.08), (0.78, 0.26), (0.52, 0.48)], m)
        c.line([(0.62, 0.10), (0.84, 0.36)], shade(m, 1.5), 0.025)
    return draw


def tool_pan(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.56, 0.46), (0.92, 0.16)], hexc("#5a3b1f"), 0.08)
        c.ellipse(0.06, 0.34, 0.66, 0.86, shade(m, 0.6))
        c.ellipse(0.08, 0.34, 0.64, 0.80, m)
        c.ellipse(0.14, 0.40, 0.58, 0.74, shade(m, 0.8))
        c.ellipse(0.20, 0.44, 0.34, 0.52, shade(m, 1.4))
    return draw


def icon_knowhow():
    """Scroll with a quill: repeatable know-how upgrade."""
    paper, ink = hexc("#e8d6ae"), hexc("#7a5130")

    def draw(c):
        c.rect(0.16, 0.20, 0.76, 0.80, paper)
        c.rect(0.16, 0.20, 0.76, 0.26, shade(paper, 0.8))
        c.ellipse(0.10, 0.12, 0.26, 0.30, shade(paper, 0.7))
        c.ellipse(0.66, 0.72, 0.82, 0.90, shade(paper, 0.7))
        for y in (0.38, 0.48, 0.58):
            c.line([(0.26, y), (0.64, y)], shade(paper, 0.6), 0.03)
        c.line([(0.54, 0.74), (0.92, 0.18)], hexc("#efe3cc"), 0.06)  # quill
        c.line([(0.54, 0.74), (0.60, 0.66)], ink, 0.04)
        c.poly([(0.30, 0.66), (0.40, 0.62), (0.36, 0.74)], hexc("#d9ad55"))  # wax seal
    return draw


def icon_thrift():
    """Ore lump with a green arrow curling back to it: a chance to keep a recipe's materials."""
    ore, arrow = hexc("#8a6a52"), hexc("#79c25a")

    def draw(c):
        c.poly([(0.20, 0.82), (0.16, 0.60), (0.32, 0.44), (0.58, 0.46), (0.72, 0.62), (0.66, 0.84)], ore)
        c.poly([(0.42, 0.46), (0.58, 0.46), (0.72, 0.62), (0.66, 0.84), (0.48, 0.84)], shade(ore, 0.75))
        c.circle(0.32, 0.60, 0.05, hexc("#d98a4a"))
        c.circle(0.52, 0.70, 0.04, hexc("#d98a4a"))
        c.line([(0.30, 0.30), (0.44, 0.14), (0.68, 0.12), (0.84, 0.26), (0.86, 0.46)], arrow, 0.07)
        c.poly([(0.74, 0.42), (0.96, 0.42), (0.85, 0.58)], arrow)  # arrow head, pointing back at the ore
    return draw


def icon_surplus():
    """Two bars stacked with a gold plus: a chance to make double output."""
    bar, plus = hexc("#c9d6e4"), hexc("#f0c94a")

    def draw(c):
        for dy in (0.0, -0.20):
            c.poly([(0.10, 0.84 + dy), (0.20, 0.66 + dy), (0.68, 0.66 + dy), (0.78, 0.84 + dy)], bar)
            c.poly([(0.20, 0.66 + dy), (0.68, 0.66 + dy), (0.64, 0.60 + dy), (0.24, 0.60 + dy)], shade(bar, 1.15))
            c.rect(0.10, 0.84 + dy, 0.78, 0.88 + dy, shade(bar, 0.6))
        c.rect(0.76, 0.08, 0.86, 0.40, plus)
        c.rect(0.65, 0.19, 0.97, 0.29, plus)
    return draw


def worker_head(cloth, hat):
    cloth, hat, skin = hexc(cloth), hexc(hat), hexc("#d9a878")

    def draw(c):
        c.poly([(0.16, 0.96), (0.24, 0.70), (0.76, 0.70), (0.84, 0.96)], cloth)  # shoulders
        c.poly([(0.50, 0.70), (0.76, 0.70), (0.84, 0.96), (0.50, 0.96)], shade(cloth, 0.75))
        c.circle(0.50, 0.50, 0.20, skin)
        c.poly([(0.28, 0.44), (0.32, 0.26), (0.50, 0.18), (0.68, 0.26), (0.72, 0.44)], hat)
        c.rect(0.22, 0.40, 0.78, 0.46, shade(hat, 0.75))  # brim
        c.circle(0.43, 0.54, 0.025, (20, 14, 10, 255))
        c.circle(0.57, 0.54, 0.025, (20, 14, 10, 255))
        c.line([(0.44, 0.63), (0.56, 0.63)], shade(skin, 0.7), 0.02)
        # "+" badge: an extra pair of hands
        c.rect(0.74, 0.06, 0.84, 0.36, hexc("#79a85a"))
        c.rect(0.64, 0.16, 0.94, 0.26, hexc("#79a85a"))
    return draw


def icon_foreman():
    """Foreman: a worker in a yellow hard hat with a clipboard (keeps the crew working while you're away)."""
    cloth, hat, skin = hexc("#4a5a6a"), hexc("#e0b030"), hexc("#d9a878")
    board, paper = hexc("#8a6a3a"), hexc("#efe3cc")

    def draw(c):
        c.poly([(0.12, 0.96), (0.20, 0.70), (0.72, 0.70), (0.80, 0.96)], cloth)  # shoulders
        c.poly([(0.46, 0.70), (0.72, 0.70), (0.80, 0.96), (0.46, 0.96)], shade(cloth, 0.75))
        c.circle(0.46, 0.50, 0.20, skin)
        # hard hat: dome, ridge and a wide brim
        c.poly([(0.24, 0.42), (0.28, 0.24), (0.46, 0.14), (0.64, 0.24), (0.68, 0.42)], hat)
        c.rect(0.44, 0.14, 0.48, 0.42, shade(hat, 1.2))
        c.rect(0.18, 0.40, 0.74, 0.46, shade(hat, 0.7))
        c.circle(0.39, 0.54, 0.025, (20, 14, 10, 255))
        c.circle(0.53, 0.54, 0.025, (20, 14, 10, 255))
        c.line([(0.40, 0.63), (0.52, 0.63)], shade(skin, 0.7), 0.02)
        # clipboard held up at the side
        c.rect(0.64, 0.52, 0.94, 0.94, board)
        c.rect(0.68, 0.58, 0.90, 0.90, paper)
        c.rect(0.74, 0.50, 0.84, 0.56, hexc("#b8b8b8"))
        for y in (0.66, 0.74, 0.82):
            c.line([(0.71, y), (0.87, y)], shade(paper, 0.6), 0.02)
    return draw


def icon_wiki():
    """Open book with a magnifying glass."""
    cover, page, glass = hexc("#34507a"), hexc("#efe3cc"), hexc("#9fd0e8")

    def draw(c):
        c.poly([(0.06, 0.24), (0.48, 0.30), (0.48, 0.86), (0.06, 0.80)], cover)
        c.poly([(0.52, 0.30), (0.94, 0.24), (0.94, 0.80), (0.52, 0.86)], cover)
        c.poly([(0.10, 0.22), (0.48, 0.28), (0.48, 0.80), (0.10, 0.74)], page)
        c.poly([(0.52, 0.28), (0.90, 0.22), (0.90, 0.74), (0.52, 0.80)], shade(page, 0.9))
        for y in (0.38, 0.48, 0.58):
            c.line([(0.16, y), (0.40, y + 0.03)], shade(page, 0.6), 0.025)
        c.line([(0.74, 0.62), (0.94, 0.88)], hexc("#7a5130"), 0.08)  # handle
        c.circle(0.64, 0.48, 0.17, hexc("#d9ad55"))
        c.circle(0.64, 0.48, 0.12, glass)
        c.circle(0.60, 0.44, 0.04, shade(glass, 1.4))
    return draw


def icon_palette():
    """Painter's palette with paint blobs and a brush (Appearance menu)."""
    wood = hexc("#b0824e")

    def draw(c):
        c.circle(0.46, 0.54, 0.38, shade(wood, 0.7))
        c.circle(0.46, 0.52, 0.36, wood)
        c.circle(0.60, 0.70, 0.08, (0, 0, 0, 0))  # thumb hole
        for x, y, col in ((0.26, 0.40, "#c2483f"), (0.42, 0.28, "#d9ad55"), (0.62, 0.34, "#4f97bd"), (0.30, 0.62, "#79a85a")):
            c.circle(x, y, 0.08, hexc(col))
            c.circle(x - 0.02, y - 0.02, 0.025, shade(hexc(col), 1.4))
        c.line([(0.70, 0.86), (0.94, 0.30)], hexc("#7a5130"), 0.06)  # brush
        c.line([(0.90, 0.40), (0.96, 0.22)], hexc("#efe3cc"), 0.07)
        c.circle(0.97, 0.18, 0.035, hexc("#9a72c4"))
    return draw


def icon_queue():
    """Action queue: a scroll list with numbered steps and an arrow."""
    paper = hexc("#e8d6ae")

    def draw(c):
        c.rect(0.14, 0.12, 0.70, 0.88, paper)
        c.rect(0.14, 0.12, 0.70, 0.18, shade(paper, 0.8))
        for i, y in enumerate((0.30, 0.48, 0.66)):
            c.circle(0.24, y, 0.05, hexc("#d9ad55") if i == 0 else shade(paper, 0.6))
            c.line([(0.34, y), (0.62, y)], shade(paper, 0.55), 0.04)
        c.poly([(0.74, 0.34), (0.92, 0.50), (0.74, 0.66)], hexc("#79a85a"))
        c.rect(0.66, 0.44, 0.76, 0.56, hexc("#79a85a"))
    return draw


def icon_trophy():
    gold = hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.06, 0.20, 0.34, 0.50, shade(gold, 0.7))  # handles
        c.ellipse(0.66, 0.20, 0.94, 0.50, shade(gold, 0.7))
        c.ellipse(0.12, 0.26, 0.28, 0.44, (0, 0, 0, 0))
        c.poly([(0.22, 0.12), (0.78, 0.12), (0.70, 0.50), (0.50, 0.62), (0.30, 0.50)], gold)
        c.poly([(0.50, 0.12), (0.78, 0.12), (0.70, 0.50), (0.50, 0.62)], shade(gold, 0.8))
        c.rect(0.44, 0.60, 0.56, 0.76, shade(gold, 0.75))
        c.rect(0.28, 0.76, 0.72, 0.90, hexc("#6b4426"))
        c.circle(0.40, 0.28, 0.05, shade(gold, 1.5))
    return draw


def icon_calendar():
    """Daily tasks: a calendar page with a check mark."""
    red, paper = hexc("#c2483f"), hexc("#efe3c8")

    def draw(c):
        c.rect(0.14, 0.18, 0.86, 0.90, paper)
        c.rect(0.14, 0.18, 0.86, 0.36, red)
        c.rect(0.14, 0.32, 0.86, 0.36, shade(red, 0.75))
        c.rect(0.28, 0.10, 0.36, 0.26, hexc("#6f6a64"))  # rings
        c.rect(0.64, 0.10, 0.72, 0.26, hexc("#6f6a64"))
        c.rect(0.14, 0.84, 0.86, 0.90, shade(paper, 0.8))
        c.line([(0.32, 0.62), (0.45, 0.75), (0.70, 0.46)], hexc("#4f8a35"), 0.09)
    return draw


def icon_food():
    """Food picker: a roast drumstick on a plate."""
    meat, bone, plate = hexc("#b0602e"), hexc("#efe3c8"), hexc("#8f8478")

    def draw(c):
        c.ellipse(0.06, 0.62, 0.94, 0.92, shade(plate, 0.7))
        c.ellipse(0.06, 0.58, 0.94, 0.86, plate)
        c.ellipse(0.16, 0.62, 0.84, 0.82, shade(plate, 1.25))
        c.line([(0.52, 0.48), (0.82, 0.20)], bone, 0.10)  # bone
        c.circle(0.84, 0.14, 0.07, bone)
        c.circle(0.90, 0.22, 0.07, bone)
        c.ellipse(0.14, 0.30, 0.64, 0.74, shade(meat, 0.7))
        c.ellipse(0.16, 0.28, 0.60, 0.68, meat)
        c.ellipse(0.24, 0.34, 0.42, 0.48, shade(meat, 1.45))  # glaze
    return draw


def icon_armour():
    """Gear picker: a steel breastplate with gold trim."""
    steel, gold = hexc("#a9b0ba"), hexc("#d9a83f")

    def draw(c):
        body = [(0.20, 0.16), (0.38, 0.12), (0.50, 0.22), (0.62, 0.12), (0.80, 0.16),
                (0.90, 0.40), (0.78, 0.46), (0.76, 0.88), (0.24, 0.88), (0.22, 0.46), (0.10, 0.40)]
        c.poly(body, shade(steel, 0.6))
        c.poly([(0.24, 0.20), (0.38, 0.17), (0.50, 0.27), (0.62, 0.17), (0.76, 0.20),
                (0.84, 0.38), (0.72, 0.42), (0.71, 0.84), (0.29, 0.84), (0.28, 0.42), (0.16, 0.38)], steel)
        c.rect(0.48, 0.30, 0.52, 0.84, shade(steel, 0.75))  # centre ridge
        c.poly([(0.30, 0.24), (0.44, 0.30), (0.40, 0.50), (0.30, 0.46)], shade(steel, 1.35))  # shine
        c.rect(0.29, 0.74, 0.71, 0.80, gold)  # belt
        c.rect(0.46, 0.72, 0.54, 0.82, shade(gold, 1.3))
        c.line([(0.38, 0.17), (0.50, 0.27), (0.62, 0.17)], gold, 0.05)  # collar
    return draw


def icon_graphs():
    """Stats graphs: bars with a rising line."""
    def draw(c):
        c.rect(0.12, 0.86, 0.90, 0.92, hexc("#a8977e"))  # axis
        c.rect(0.12, 0.14, 0.18, 0.92, hexc("#a8977e"))
        for x, h, col in ((0.24, 0.28, "#4f97bd"), (0.42, 0.44, "#79a85a"), (0.60, 0.36, "#d99a3f"), (0.76, 0.60, "#9a72c4")):
            c.rect(x, 0.86 - h, x + 0.12, 0.86, hexc(col))
        c.line([(0.22, 0.62), (0.44, 0.48), (0.62, 0.52), (0.86, 0.18)], hexc("#f3cd75"), 0.06)
        c.circle(0.86, 0.18, 0.05, hexc("#f3cd75"))
    return draw


def icon_gear():
    steel = hexc("#a9b0ba")

    def draw(c):
        import math as _m
        for k in range(8):
            a = k * _m.pi / 4
            x, y = 0.5 + _m.cos(a) * 0.34, 0.5 + _m.sin(a) * 0.34
            c.circle(x, y, 0.09, shade(steel, 0.8))
        c.circle(0.5, 0.5, 0.32, steel)
        c.circle(0.5, 0.5, 0.12, hexc("#26201b"))
        c.circle(0.42, 0.40, 0.05, shade(steel, 1.4))
    return draw


def icon_shop():
    """Market stall with an awning."""
    red, cream, wood = hexc("#a8413a"), hexc("#efe3cc"), hexc("#7a5130")

    def draw(c):
        c.rect(0.14, 0.40, 0.20, 0.90, wood)
        c.rect(0.80, 0.40, 0.86, 0.90, wood)
        c.rect(0.10, 0.62, 0.90, 0.72, shade(wood, 1.2))  # counter
        c.rect(0.10, 0.72, 0.90, 0.78, shade(wood, 0.8))
        for i in range(5):
            x0 = 0.08 + i * 0.168
            c.poly([(x0, 0.18), (x0 + 0.168, 0.18), (x0 + 0.168, 0.40), (x0 + 0.084, 0.46), (x0, 0.40)], red if i % 2 == 0 else cream)
        c.rect(0.08, 0.12, 0.92, 0.20, shade(red, 0.8))
        c.circle(0.34, 0.56, 0.07, hexc("#e2b23f"))  # goods
        c.circle(0.50, 0.57, 0.06, hexc("#d27a3c"))
        c.circle(0.64, 0.56, 0.07, hexc("#5f9a43"))
    return draw


# ---------------------------------------------------------------- thieving

def npc(cloth, skin="#e0b48e", hat=None, prop=None):
    """Townsperson facing the viewer: tunic, head, a hat style and a hand prop."""
    cloth, skin = hexc(cloth), hexc(skin)

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        c.rect(0.38, 0.78, 0.46, 0.92, hexc("#4a3423"))
        c.rect(0.54, 0.78, 0.62, 0.92, hexc("#4a3423"))
        c.poly([(0.28, 0.84), (0.34, 0.48), (0.66, 0.48), (0.72, 0.84)], cloth)
        c.poly([(0.50, 0.48), (0.66, 0.48), (0.72, 0.84), (0.50, 0.84)], shade(cloth, 0.75))
        c.circle(0.50, 0.34, 0.15, skin)
        c.circle(0.44, 0.36, 0.02, (20, 14, 10, 255))
        c.circle(0.56, 0.36, 0.02, (20, 14, 10, 255))
        if hat:
            hat(c)
        if prop:
            prop(c)
    return draw


def _straw_hat(c):
    c.ellipse(0.24, 0.20, 0.76, 0.30, hexc("#d9b65a"))
    c.poly([(0.36, 0.24), (0.40, 0.12), (0.60, 0.12), (0.64, 0.24)], hexc("#e6c873"))
    c.rect(0.38, 0.20, 0.62, 0.23, hexc("#a8413a"))


def _pitchfork(c):
    c.line([(0.80, 0.92), (0.80, 0.22)], hexc("#7a5130"), 0.04)
    for x in (0.74, 0.80, 0.86):
        c.line([(x, 0.26), (x, 0.10)], hexc("#a9b0ba"), 0.025)
    c.line([(0.74, 0.26), (0.86, 0.26)], hexc("#a9b0ba"), 0.03)


def _sou_wester(c):
    c.poly([(0.30, 0.28), (0.36, 0.14), (0.64, 0.14), (0.70, 0.28)], hexc("#e2b23f"))
    c.ellipse(0.26, 0.24, 0.74, 0.32, shade(hexc("#e2b23f"), 0.8))


def _rod(c):
    c.line([(0.74, 0.86), (0.94, 0.10)], hexc("#7a5130"), 0.03)
    c.line([(0.94, 0.10), (0.94, 0.40)], hexc("#d8d8d8"), 0.012)


def _helmet(c):
    steel = hexc("#a9b0ba")
    c.poly([(0.33, 0.33), (0.36, 0.16), (0.50, 0.10), (0.64, 0.16), (0.67, 0.33)], steel)
    c.poly([(0.50, 0.10), (0.64, 0.16), (0.67, 0.33), (0.56, 0.33)], shade(steel, 0.75))
    c.rect(0.48, 0.28, 0.52, 0.42, steel)


def _spear(c):
    c.line([(0.82, 0.92), (0.82, 0.12)], hexc("#7a5130"), 0.035)
    c.poly([(0.82, 0.02), (0.77, 0.14), (0.87, 0.14)], hexc("#c9ced6"))


def _turban(c):
    c.ellipse(0.32, 0.14, 0.68, 0.30, hexc("#d9ad55"))
    c.circle(0.50, 0.20, 0.03, hexc("#a8413a"))


def _coin_bag(c):
    c.circle(0.80, 0.70, 0.11, hexc("#8a6a3a"))
    c.rect(0.76, 0.56, 0.84, 0.60, hexc("#5a3b1f"))
    c.circle(0.80, 0.72, 0.035, hexc("#e2b23f"))


def _noble_hat(c):
    c.ellipse(0.28, 0.22, 0.72, 0.30, hexc("#2a2230"))
    c.rect(0.36, 0.08, 0.64, 0.25, hexc("#2a2230"))
    c.rect(0.36, 0.19, 0.64, 0.22, hexc("#d9ad55"))
    c.line([(0.60, 0.16), (0.78, 0.02)], hexc("#efe3cc"), 0.03)  # feather


def _knight_helm(c):
    steel = hexc("#c9ced6")
    c.ellipse(0.33, 0.14, 0.67, 0.46, steel)
    c.ellipse(0.50, 0.14, 0.67, 0.46, shade(steel, 0.78))
    c.rect(0.38, 0.32, 0.62, 0.35, (28, 22, 18, 255))  # visor slit
    c.poly([(0.48, 0.14), (0.56, 0.00), (0.62, 0.04), (0.54, 0.16)], hexc("#c2483f"))  # plume


def _knight_sword(c):
    _sword(c, (0.80, 0.80), (0.84, 0.30), blade="#c9ced6")


def _wizard_hat(c):
    c.ellipse(0.26, 0.22, 0.74, 0.30, hexc("#2f3a7a"))
    c.poly([(0.34, 0.26), (0.54, -0.02), (0.66, 0.26)], hexc("#3a4a9a"))
    c.circle(0.52, 0.16, 0.025, hexc("#f2d23c"))
    c.ellipse(0.40, 0.42, 0.60, 0.56, hexc("#e6e6ea"))  # beard


def _staff(c):
    c.line([(0.82, 0.92), (0.82, 0.18)], hexc("#5a3b1f"), 0.035)
    c.circle(0.82, 0.14, 0.06, hexc("#7fe3e0"))
    c.circle(0.80, 0.12, 0.02, hexc("#eafaff"))


def _chain_cap(c):
    c.ellipse(0.32, 0.14, 0.68, 0.28, hexc("#7a2f2a"))
    c.rect(0.34, 0.20, 0.66, 0.24, hexc("#e2b23f"))
    c.ellipse(0.40, 0.48, 0.60, 0.54, hexc("#e2b23f"))  # chain of office


def _key_ring(c):
    c.circle(0.80, 0.70, 0.06, hexc("#e2b23f"))
    c.circle(0.80, 0.70, 0.03, (0, 0, 0, 0))
    c.line([(0.84, 0.74), (0.90, 0.86)], hexc("#e2b23f"), 0.025)
    c.line([(0.88, 0.82), (0.92, 0.80)], hexc("#e2b23f"), 0.02)


def _cane(c):
    c.line([(0.80, 0.92), (0.78, 0.50)], hexc("#2a2230"), 0.03)
    c.circle(0.78, 0.49, 0.035, hexc("#e2b23f"))


def bread():
    crust = hexc("#c98a3d")

    def draw(c):
        c.ellipse(0.10, 0.36, 0.90, 0.82, shade(crust, 0.7))
        c.ellipse(0.10, 0.30, 0.90, 0.76, crust)
        c.ellipse(0.18, 0.34, 0.70, 0.56, shade(crust, 1.3))
        for x in (0.32, 0.50, 0.68):
            c.line([(x - 0.05, 0.62), (x + 0.05, 0.40)], shade(crust, 0.65), 0.03)
    return draw


def stew():
    """A wooden bowl of fish stew: chunks of fish and mushroom, steam rising."""
    wood, broth = hexc("#8a5a32"), hexc("#c9893f")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.08, 0.50), (0.92, 0.50), (0.78, 0.86), (0.22, 0.86)], wood)
        c.poly([(0.14, 0.64), (0.86, 0.64), (0.80, 0.80), (0.20, 0.80)], shade(wood, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.58, shade(wood, 1.2))
        c.ellipse(0.13, 0.44, 0.87, 0.56, broth)
        for x, y, r, col in ((0.32, 0.49, 0.05, "#f0dcc0"), (0.50, 0.47, 0.045, "#a06a4a"), (0.66, 0.50, 0.05, "#f0dcc0"),
                             (0.42, 0.52, 0.03, "#5f8f3f")):
            c.circle(x, y, r, hexc(col))
        for x in (0.36, 0.56):
            c.line([(x, 0.36), (x + 0.04, 0.26), (x, 0.16)], (236, 236, 236, 150), 0.03)
    return draw


def plated(items, plate="#e8e4dc", sparkle=None):
    """A plate seen from the side with food on it. items: draw functions called in order (each draws within the plate)."""
    plate = hexc(plate)

    def draw(c):
        c.ellipse(0.04, 0.80, 0.96, 0.96, (0, 0, 0, 70))
        c.ellipse(0.04, 0.66, 0.96, 0.90, shade(plate, 0.75))
        c.ellipse(0.06, 0.64, 0.94, 0.86, plate)
        c.ellipse(0.18, 0.68, 0.82, 0.82, shade(plate, 0.92))
        for f in items:
            f(c)
        if sparkle:
            sp = hexc(sparkle)
            for x, y in ((0.18, 0.20), (0.84, 0.16)):
                c.line([(x - 0.05, y), (x + 0.05, y)], sp, 0.02)
                c.line([(x, y - 0.05), (x, y + 0.05)], sp, 0.02)
    return draw


def _plate_fish(body, glaze, x0=0.14, x1=0.78, y=0.56):
    body, glaze = hexc(body), hexc(glaze)

    def draw(c):
        c.poly([(x1 - 0.04, y), (x1 + 0.12, y - 0.14), (x1 + 0.10, y + 0.08)], shade(body, 0.7))  # tail
        c.ellipse(x0, y - 0.16, x1, y + 0.14, body)
        c.ellipse(x0 + 0.06, y - 0.14, x1 - 0.06, y - 0.02, glaze)
        for x in (x0 + 0.18, x0 + 0.32, x0 + 0.46):
            c.line([(x, y - 0.12), (x - 0.05, y + 0.10)], (60, 34, 18, 255), 0.025)
        c.circle(x0 + 0.08, y - 0.03, 0.03, hexc("#f4efe6"))
    return draw


def _fruit_slice(x, y, r=0.07, skin="#f0a020", flesh="#ffd860"):
    def draw(c):
        c.circle(x, y, r, hexc(skin))
        c.circle(x, y, r * 0.7, hexc(flesh))
        c.circle(x, y, r * 0.2, shade(hexc(skin), 0.8))
    return draw


def _small_cap(x, y, cap="#3a5aa8", glow="#7fe3e0"):
    def draw(c):
        c.rect(x - 0.025, y, x + 0.025, y + 0.10, hexc("#c8d8f0"))
        c.ellipse(x - 0.08, y - 0.06, x + 0.08, y + 0.04, hexc(cap))
        c.circle(x - 0.03, y - 0.02, 0.015, hexc(glow))
        c.circle(x + 0.03, y - 0.03, 0.015, hexc(glow))
    return draw


def gem(color):
    g = hexc(color)

    def draw(c):
        c.poly([(0.28, 0.30), (0.72, 0.30), (0.88, 0.46), (0.50, 0.88), (0.12, 0.46)], shade(g, 0.7))
        c.poly([(0.28, 0.30), (0.72, 0.30), (0.88, 0.46), (0.12, 0.46)], g)
        c.poly([(0.36, 0.30), (0.64, 0.30), (0.58, 0.46), (0.42, 0.46)], shade(g, 1.5))
        c.poly([(0.12, 0.46), (0.42, 0.46), (0.50, 0.88)], shade(g, 0.85))
    return draw


def ring():
    gold = hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.16, 0.36, 0.84, 0.92, shade(gold, 0.65))
        c.ellipse(0.16, 0.34, 0.84, 0.88, gold)
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.poly([(0.38, 0.30), (0.50, 0.12), (0.62, 0.30), (0.50, 0.40)], hexc("#d0405a"))
        c.circle(0.46, 0.24, 0.03, hexc("#ffd6de"))
    return draw


def icon_mask():
    """Thieving: a domino mask over a heap of coins."""
    gold, gold_d, gold_l = hexc("#e2b23f"), hexc("#a8781e"), hexc("#fff0a8")
    mask = hexc("#2a2230")

    def draw(c):
        c.poly([(0.08, 0.92), (0.22, 0.70), (0.40, 0.60), (0.60, 0.60), (0.78, 0.70), (0.92, 0.92)], gold_d)
        c.poly([(0.12, 0.88), (0.24, 0.70), (0.40, 0.62), (0.60, 0.62), (0.76, 0.70), (0.88, 0.88)], gold)
        for x, y in ((0.30, 0.74), (0.50, 0.66), (0.66, 0.76), (0.42, 0.84), (0.60, 0.88), (0.22, 0.86), (0.78, 0.86)):
            c.ellipse(x - 0.07, y - 0.03, x + 0.07, y + 0.03, gold_d)
            c.ellipse(x - 0.06, y - 0.035, x + 0.05, y + 0.01, gold_l)
        y = -0.02
        c.poly([(0.06, 0.24 + y), (0.50, 0.30 + y), (0.94, 0.24 + y), (0.88, 0.46 + y), (0.62, 0.50 + y), (0.50, 0.42 + y), (0.38, 0.50 + y), (0.12, 0.46 + y)], mask)
        c.ellipse(0.20, 0.32 + y, 0.40, 0.42 + y, hexc("#efe3cc"))
        c.ellipse(0.60, 0.32 + y, 0.80, 0.42 + y, hexc("#efe3cc"))
        c.circle(0.32, 0.37 + y, 0.03, mask)
        c.circle(0.68, 0.37 + y, 0.03, mask)
    return draw


def pet_ferret():
    fur, light = hexc("#c9a477"), hexc("#efe3cc")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.94, (0, 0, 0, 70))
        c.line([(0.20, 0.70), (0.06, 0.52)], shade(fur, 0.7), 0.08)  # tail
        c.ellipse(0.14, 0.52, 0.74, 0.86, fur)  # long body
        c.ellipse(0.22, 0.66, 0.66, 0.86, light)
        c.circle(0.72, 0.48, 0.17, fur)  # head
        c.ellipse(0.60, 0.42, 0.84, 0.54, hexc("#4a3423"))  # bandit mask
        c.circle(0.66, 0.47, 0.025, light)
        c.circle(0.78, 0.47, 0.025, light)
        c.circle(0.88, 0.54, 0.03, hexc("#2a1a12"))  # nose
        c.circle(0.62, 0.32, 0.05, shade(fur, 0.8))  # ear
        c.circle(0.56, 0.80, 0.07, hexc("#e2b23f"))  # stolen coin
    return draw


def tool_gloves(metal):
    m = hexc(metal)
    leather = hexc("#6b4426")

    def draw(c):
        c.poly([(0.24, 0.90), (0.20, 0.44), (0.30, 0.18), (0.40, 0.40), (0.44, 0.12), (0.54, 0.40), (0.60, 0.16), (0.68, 0.44), (0.80, 0.36), (0.74, 0.66), (0.68, 0.90)], leather)
        c.rect(0.22, 0.78, 0.70, 0.90, m)  # metal cuff shows the tier
        c.rect(0.22, 0.78, 0.70, 0.81, shade(m, 1.4))
        for x in (0.34, 0.48, 0.60):
            c.circle(x, 0.58, 0.035, m)  # studs
    return draw



# ---------------------------------------------------------------- gear and higher monsters

GEAR_METALS = METALS


def gear_sword(metal):
    def draw(c):
        _sword(c, (0.20, 0.82), (0.84, 0.16), blade=metal)
    return draw


def _plate_palette(metal):
    m = hexc(metal)
    return m, shade(m, 1.45), shade(m, 0.78), shade(m, 0.58)


def gear_helmet(metal):
    """Great helm with a T visor, breathing holes, centre ridge, rivets, flared rim and a red plume."""
    m, hi, lo, dk = _plate_palette(metal)
    ink, red = (28, 22, 18, 255), hexc("#c2483f")

    def draw(c):
        c.poly([(0.46, 0.12), (0.56, -0.02), (0.86, 0.04), (0.92, 0.20), (0.70, 0.14), (0.54, 0.16)], red)  # plume
        c.poly([(0.56, 0.08), (0.86, 0.06), (0.90, 0.18), (0.70, 0.12)], shade(red, 0.75))
        c.ellipse(0.18, 0.10, 0.82, 0.62, m)  # dome
        c.rect(0.18, 0.36, 0.82, 0.86, m)
        c.ellipse(0.50, 0.10, 0.82, 0.62, lo)
        c.rect(0.50, 0.36, 0.82, 0.86, lo)
        c.poly([(0.18, 0.80), (0.82, 0.80), (0.76, 0.90), (0.24, 0.90)], dk)  # flared rim
        c.line([(0.50, 0.08), (0.50, 0.86)], hi, 0.04)  # ridge
        c.line([(0.52, 0.10), (0.52, 0.86)], dk, 0.015)
        c.rect(0.24, 0.42, 0.76, 0.50, ink)  # eye slit
        c.rect(0.46, 0.42, 0.54, 0.70, ink)  # breath slot
        for x in (0.30, 0.36):
            for y in (0.60, 0.68):
                c.rect(x, y, x + 0.03, y + 0.03, ink)  # breathing holes
        c.ellipse(0.26, 0.16, 0.40, 0.32, hi)  # shine
        for x, y in ((0.24, 0.56), (0.24, 0.74), (0.76, 0.56), (0.76, 0.74)):
            c.circle(x, y, 0.022, hi)  # rivets
    return draw


def gear_shield(metal, face=None, boss=None):
    m = hexc(metal)
    face = hexc(face) if face else shade(m, 0.85)
    boss = hexc(boss) if boss else shade(m, 1.3)

    def draw(c):
        c.poly([(0.16, 0.14), (0.84, 0.14), (0.82, 0.54), (0.50, 0.92), (0.18, 0.54)], m)
        c.poly([(0.22, 0.20), (0.78, 0.20), (0.76, 0.52), (0.50, 0.84), (0.24, 0.52)], face)
        c.poly([(0.50, 0.20), (0.78, 0.20), (0.76, 0.52), (0.50, 0.84)], shade(face, 0.8))
        c.circle(0.50, 0.44, 0.09, boss)
        c.circle(0.47, 0.41, 0.03, shade(boss, 1.4))
    return draw


def gear_platelegs(metal):
    """Hip plate with a belt and buckle, thigh plates, round knee cops, greaves and pointed feet."""
    m, hi, lo, dk = _plate_palette(metal)

    def draw(c):
        c.rect(0.22, 0.10, 0.78, 0.30, m)  # hip plate
        c.rect(0.50, 0.10, 0.78, 0.30, lo)
        c.rect(0.22, 0.10, 0.78, 0.16, hexc("#6b4426"))  # belt
        c.rect(0.46, 0.09, 0.54, 0.17, hexc("#d9a83f"))  # buckle
        for side in (0, 1):
            f = (lambda pts: pts) if side == 0 else (lambda pts: [(1 - x, y) for x, y in pts])
            col = m if side == 0 else lo
            c.poly(f([(0.24, 0.30), (0.46, 0.30), (0.45, 0.54), (0.27, 0.54)]), col)  # thigh
            c.poly(f([(0.28, 0.60), (0.44, 0.60), (0.43, 0.84), (0.29, 0.84)]), col)  # greave
            kx = 0.36 if side == 0 else 0.64
            c.circle(kx, 0.57, 0.075, dk)  # knee cop
            c.circle(kx, 0.56, 0.06, col)
            c.circle(kx - 0.02, 0.54, 0.025, hi)
            c.poly(f([(0.28, 0.84), (0.44, 0.84), (0.44, 0.92), (0.14, 0.92), (0.20, 0.86)]), dk if side else lo)  # foot
        c.line([(0.48, 0.30), (0.50, 0.40), (0.52, 0.30)], (28, 22, 18, 255), 0.02)  # crotch seam
        c.line([(0.31, 0.32), (0.31, 0.50)], hi, 0.025)
        c.line([(0.32, 0.64), (0.32, 0.80)], hi, 0.025)
    return draw


def gear_platebody(metal):
    """Cuirass: domed pauldrons, a dark neck opening, ridged chest and two fauld bands."""
    m, hi, lo, dk = _plate_palette(metal)

    def draw(c):
        c.ellipse(0.06, 0.14, 0.40, 0.46, m)  # pauldrons
        c.ellipse(0.60, 0.14, 0.94, 0.46, lo)
        c.ellipse(0.06, 0.32, 0.40, 0.48, dk)
        c.ellipse(0.60, 0.32, 0.94, 0.48, dk)
        c.ellipse(0.12, 0.18, 0.24, 0.28, hi)
        c.poly([(0.26, 0.18), (0.74, 0.18), (0.76, 0.64), (0.24, 0.64)], m)  # torso
        c.poly([(0.50, 0.18), (0.74, 0.18), (0.76, 0.64), (0.50, 0.64)], lo)
        c.poly([(0.38, 0.14), (0.62, 0.14), (0.58, 0.24), (0.42, 0.24)], (28, 22, 18, 255))  # neck
        c.line([(0.50, 0.26), (0.50, 0.62)], hi, 0.035)  # ridge
        c.poly([(0.30, 0.26), (0.42, 0.28), (0.40, 0.46), (0.30, 0.44)], hi)  # shine
        c.poly([(0.24, 0.64), (0.76, 0.64), (0.78, 0.76), (0.22, 0.76)], dk)  # fauld
        c.poly([(0.24, 0.64), (0.50, 0.64), (0.50, 0.76), (0.22, 0.76)], lo)
        c.poly([(0.22, 0.76), (0.78, 0.76), (0.80, 0.88), (0.20, 0.88)], lo)
        c.poly([(0.22, 0.76), (0.50, 0.76), (0.50, 0.88), (0.20, 0.88)], m)
        c.line([(0.26, 0.64), (0.74, 0.64)], dk, 0.025)
    return draw


def bone_helmet():
    ivory = hexc("#e6dcc4")

    def draw(c):
        c.ellipse(0.18, 0.18, 0.82, 0.82, ivory)  # skull dome
        c.rect(0.18, 0.50, 0.82, 0.80, ivory)
        c.ellipse(0.50, 0.18, 0.82, 0.82, shade(ivory, 0.82))
        c.rect(0.50, 0.50, 0.82, 0.80, shade(ivory, 0.82))
        c.ellipse(0.28, 0.46, 0.44, 0.62, (28, 22, 18, 255))  # eye sockets
        c.ellipse(0.56, 0.46, 0.72, 0.62, (28, 22, 18, 255))
        for x in (0.34, 0.44, 0.54, 0.64):  # teeth
            c.rect(x, 0.72, x + 0.06, 0.82, shade(ivory, 1.1))
        c.poly([(0.16, 0.30), (0.04, 0.10), (0.26, 0.24)], shade(ivory, 0.9))  # horns
        c.poly([(0.84, 0.30), (0.96, 0.10), (0.74, 0.24)], shade(ivory, 0.75))
    return draw


def troll_club():
    wood = hexc("#7a5130")

    def draw(c):
        c.line([(0.20, 0.86), (0.46, 0.50)], shade(wood, 0.85), 0.08)  # handle
        c.circle(0.20, 0.86, 0.05, hexc("#4a3423"))
        c.poly([(0.40, 0.56), (0.52, 0.30), (0.70, 0.12), (0.88, 0.24), (0.80, 0.44), (0.56, 0.62)], wood)
        c.poly([(0.70, 0.12), (0.88, 0.24), (0.80, 0.44), (0.62, 0.48)], shade(wood, 0.75))
        for x, y in ((0.58, 0.30), (0.72, 0.22), (0.66, 0.44), (0.80, 0.36)):  # spikes
            c.poly([(x - 0.04, y), (x, y - 0.08), (x + 0.04, y)], hexc("#c9ced6"))
        c.line([(0.40, 0.56), (0.56, 0.62)], hexc("#4a3423"), 0.03)  # strap
    return draw


def wyvern():
    scale, belly, wing = hexc("#4f8a6a"), hexc("#c9b26a"), hexc("#356150")

    def draw(c):
        c.ellipse(0.18, 0.88, 0.82, 0.96, (0, 0, 0, 70))
        c.poly([(0.50, 0.40), (0.06, 0.12), (0.14, 0.42), (0.04, 0.46), (0.30, 0.60)], wing)  # wings
        c.poly([(0.56, 0.40), (0.96, 0.10), (0.90, 0.40), (0.98, 0.46), (0.70, 0.60)], shade(wing, 0.8))
        c.line([(0.62, 0.78), (0.84, 0.84), (0.94, 0.74)], scale, 0.06)  # tail
        c.poly([(0.92, 0.70), (0.99, 0.74), (0.92, 0.79)], shade(scale, 0.7))
        c.ellipse(0.30, 0.46, 0.70, 0.86, scale)  # body
        c.ellipse(0.38, 0.56, 0.62, 0.84, belly)
        c.rect(0.36, 0.80, 0.44, 0.92, shade(scale, 0.7))
        c.rect(0.56, 0.80, 0.64, 0.92, shade(scale, 0.7))
        c.line([(0.48, 0.52), (0.40, 0.30)], scale, 0.10)  # neck
        c.ellipse(0.24, 0.16, 0.50, 0.34, scale)  # head
        c.poly([(0.26, 0.24), (0.10, 0.30), (0.28, 0.32)], shade(scale, 0.85))  # snout
        c.poly([(0.40, 0.18), (0.46, 0.06), (0.48, 0.20)], belly)  # horn
        c.circle(0.34, 0.22, 0.03, hexc("#f2d23c"))
        c.circle(0.34, 0.22, 0.012, (20, 14, 10, 255))
    return draw


def skeleton():
    bone, dark = hexc("#e6dcc4"), (28, 22, 18, 255)

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 70))
        c.line([(0.44, 0.62), (0.40, 0.92)], bone, 0.05)  # legs
        c.line([(0.56, 0.62), (0.60, 0.92)], shade(bone, 0.85), 0.05)
        c.ellipse(0.38, 0.56, 0.62, 0.66, shade(bone, 0.9))  # pelvis
        c.line([(0.50, 0.36), (0.50, 0.60)], bone, 0.05)  # spine
        for y in (0.40, 0.46, 0.52):  # ribs
            c.line([(0.38, y), (0.62, y)], bone, 0.035)
        c.line([(0.38, 0.38), (0.24, 0.62)], bone, 0.04)  # arms
        c.line([(0.62, 0.38), (0.74, 0.58)], shade(bone, 0.85), 0.04)
        _sword(c, (0.74, 0.62), (0.92, 0.24), blade="#8a8f96", guard="#5a4a3a")
        c.ellipse(0.36, 0.10, 0.64, 0.36, bone)  # skull
        c.ellipse(0.50, 0.10, 0.64, 0.36, shade(bone, 0.85))
        c.circle(0.44, 0.22, 0.04, dark)
        c.circle(0.56, 0.22, 0.04, dark)
        c.rect(0.44, 0.30, 0.56, 0.34, dark)
    return draw


def troll():
    skin, cloth = hexc("#7d8a6a"), hexc("#6a4a2e")

    def draw(c):
        c.ellipse(0.14, 0.88, 0.86, 0.97, (0, 0, 0, 70))
        c.rect(0.32, 0.76, 0.44, 0.92, shade(skin, 0.75))  # legs
        c.rect(0.56, 0.76, 0.68, 0.92, shade(skin, 0.75))
        c.ellipse(0.16, 0.30, 0.84, 0.84, skin)  # hulking body
        c.ellipse(0.50, 0.30, 0.84, 0.84, shade(skin, 0.82))
        c.rect(0.24, 0.62, 0.76, 0.78, cloth)  # loincloth
        c.line([(0.20, 0.44), (0.10, 0.74)], skin, 0.09)  # arms
        c.line([(0.80, 0.44), (0.88, 0.66)], shade(skin, 0.82), 0.09)
        c.line([(0.88, 0.70), (0.96, 0.30)], hexc("#5a3b1f"), 0.07)  # club
        c.circle(0.96, 0.26, 0.07, hexc("#6b4426"))
        c.circle(0.50, 0.24, 0.16, skin)  # small head
        c.ellipse(0.42, 0.26, 0.58, 0.36, shade(skin, 0.82))
        c.circle(0.45, 0.22, 0.025, (20, 14, 10, 255))
        c.circle(0.55, 0.22, 0.025, (20, 14, 10, 255))
        c.poly([(0.44, 0.33), (0.46, 0.38), (0.48, 0.33)], hexc("#f0ead8"))  # tusks
        c.poly([(0.52, 0.33), (0.54, 0.38), (0.56, 0.33)], hexc("#f0ead8"))
    return draw


def bandit():
    base = npc("#4a3a2e", skin="#d0a07a", hat=_hood, prop=_dagger)

    def draw(c):
        base(c)
        c.rect(0.38, 0.38, 0.62, 0.44, hexc("#2a2420"))  # face mask
    return draw


def _hood(c):
    hood = hexc("#3a302a")
    c.poly([(0.32, 0.36), (0.36, 0.18), (0.50, 0.12), (0.64, 0.18), (0.68, 0.36), (0.62, 0.26), (0.38, 0.26)], hood)


def _dagger(c):
    _sword(c, (0.72, 0.74), (0.86, 0.48), blade="#c9ced6", guard="#5a4a3a")


# ---------------------------------------------------------------- fish, late monsters and their gear

def fish(body, belly, fin, cooked=False, spots=None, stripes=None):
    """A fish lying left-to-right; cooked ones are browned with grill marks."""
    body, belly, fin = hexc(body), hexc(belly), hexc(fin)
    if cooked:
        body, belly, fin = shade(body, 0.72), shade(belly, 0.8), shade(fin, 0.7)

    def draw(c):
        c.poly([(0.74, 0.50), (0.94, 0.30), (0.90, 0.50), (0.94, 0.70)], fin)  # tail
        c.ellipse(0.10, 0.32, 0.80, 0.70, body)
        c.ellipse(0.16, 0.50, 0.76, 0.70, belly)
        c.poly([(0.36, 0.34), (0.48, 0.20), (0.60, 0.34)], fin)  # dorsal fin
        c.poly([(0.40, 0.58), (0.50, 0.74), (0.54, 0.60)], shade(fin, 0.85))
        if stripes:  # dark bars across the back (perch, mackerel)
            for x in (0.30, 0.42, 0.54, 0.66):
                c.line([(x, 0.36), (x + 0.03, 0.52)], hexc(stripes), 0.03)
        if spots:
            for x, y in ((0.40, 0.42), (0.52, 0.46), (0.62, 0.40), (0.30, 0.46)):
                c.circle(x, y, 0.025, hexc(spots))
        c.circle(0.22, 0.44, 0.04, hexc("#f4efe6"))
        c.circle(0.215, 0.44, 0.02, (20, 14, 10, 255))
        c.line([(0.14, 0.54), (0.20, 0.55)], shade(body, 0.55), 0.015)  # mouth
        if cooked:
            for x in (0.36, 0.48, 0.60):
                c.line([(x, 0.34), (x - 0.06, 0.66)], (60, 34, 18, 255), 0.025)
    return draw


def fish_spot(water, fishc, foam="#bfe2f0"):
    """Fishing spot with a fish leaping out (colour per catch)."""
    water, foam, fishc = hexc(water), hexc(foam), hexc(fishc)

    def draw(c):
        c.ellipse(0.04, 0.40, 0.96, 0.94, shade(water, 0.7))
        c.ellipse(0.06, 0.40, 0.94, 0.90, water)
        c.ellipse(0.20, 0.50, 0.80, 0.80, shade(water, 1.15))
        c.ellipse(0.30, 0.56, 0.70, 0.74, water)
        c.ellipse(0.40, 0.60, 0.60, 0.70, shade(water, 1.25))
        for x, y, r in [(0.26, 0.30, 0.04), (0.34, 0.20, 0.03), (0.72, 0.26, 0.035), (0.66, 0.14, 0.025)]:
            c.circle(x, y, r, foam)
        c.ellipse(0.38, 0.26, 0.66, 0.42, fishc)  # leaping fish
        c.poly([(0.64, 0.34), (0.76, 0.24), (0.74, 0.44)], shade(fishc, 0.8))
        c.circle(0.43, 0.32, 0.018, (20, 14, 10, 255))
    return draw


def golem_helm():
    stone, glow = hexc("#7d776e"), hexc("#f2a33c")

    def draw(c):
        c.rect(0.18, 0.18, 0.82, 0.84, stone)
        c.rect(0.50, 0.18, 0.82, 0.84, shade(stone, 0.8))
        c.rect(0.18, 0.18, 0.82, 0.28, shade(stone, 1.2))
        c.rect(0.28, 0.46, 0.44, 0.56, glow)  # glowing eyes
        c.rect(0.56, 0.46, 0.72, 0.56, glow)
        c.line([(0.30, 0.30), (0.40, 0.40), (0.36, 0.70)], shade(stone, 0.55), 0.025)  # cracks
        c.line([(0.70, 0.66), (0.62, 0.78)], shade(stone, 0.55), 0.025)
    return draw


def wraith_blade():
    def draw(c):
        _sword(c, (0.20, 0.82), (0.86, 0.14), blade="#8fd6c2", guard="#3a3046", grip="#2a2230")
        for x, y in ((0.60, 0.30), (0.70, 0.22), (0.50, 0.42)):
            c.circle(x + 0.06, y + 0.04, 0.025, hexc("#c8fff0", 180))  # wisps
    return draw


def frostplate():
    base = gear_platebody("#a9d8f0")

    def draw(c):
        base(c)
        for x, y in ((0.20, 0.22), (0.80, 0.22), (0.50, 0.60)):  # ice crystals
            c.poly([(x, y - 0.08), (x + 0.04, y), (x, y + 0.08), (x - 0.04, y)], hexc("#eafaff"))
    return draw


def drakefang():
    def draw(c):
        c.line([(0.18, 0.84), (0.34, 0.66)], hexc("#5a2a22"), 0.07)  # grip
        c.circle(0.18, 0.84, 0.05, hexc("#c9a13a"))
        c.line([(0.26, 0.60), (0.42, 0.76)], hexc("#c9a13a"), 0.06)  # guard
        c.poly([(0.32, 0.64), (0.40, 0.70), (0.88, 0.12), (0.70, 0.22)], hexc("#efe6d2"))  # curved fang blade
        c.poly([(0.40, 0.70), (0.88, 0.12), (0.62, 0.42)], hexc("#c9bca4"))
        c.line([(0.40, 0.62), (0.74, 0.24)], hexc("#d23b30"), 0.02)  # blood groove
    return draw


def stone_golem():
    stone, glow = hexc("#7d776e"), hexc("#f2a33c")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.rect(0.28, 0.72, 0.44, 0.92, shade(stone, 0.75))  # legs
        c.rect(0.56, 0.72, 0.72, 0.92, shade(stone, 0.75))
        c.rect(0.20, 0.34, 0.80, 0.76, stone)  # body block
        c.rect(0.50, 0.34, 0.80, 0.76, shade(stone, 0.82))
        c.rect(0.06, 0.38, 0.20, 0.74, shade(stone, 0.9))  # arms
        c.rect(0.80, 0.38, 0.94, 0.74, shade(stone, 0.7))
        c.rect(0.34, 0.12, 0.66, 0.36, stone)  # head
        c.rect(0.40, 0.20, 0.47, 0.26, glow)
        c.rect(0.53, 0.20, 0.60, 0.26, glow)
        c.circle(0.50, 0.52, 0.06, glow)  # core
        c.line([(0.30, 0.42), (0.40, 0.60)], shade(stone, 0.55), 0.02)
    return draw


def wraith():
    cloak, glow = hexc("#3a3046"), hexc("#8fd6c2")

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 50))
        c.poly([(0.30, 0.20), (0.70, 0.20), (0.80, 0.86), (0.66, 0.78), (0.56, 0.90), (0.44, 0.78), (0.32, 0.90), (0.20, 0.86)], cloak)
        c.poly([(0.50, 0.20), (0.70, 0.20), (0.80, 0.86), (0.66, 0.78), (0.56, 0.90), (0.50, 0.82)], shade(cloak, 0.75))
        c.ellipse(0.32, 0.10, 0.68, 0.44, cloak)  # hood
        c.ellipse(0.38, 0.18, 0.62, 0.42, (14, 10, 18, 255))
        c.circle(0.45, 0.30, 0.03, glow)
        c.circle(0.55, 0.30, 0.03, glow)
        c.line([(0.30, 0.44), (0.12, 0.60)], shade(cloak, 0.9), 0.06)  # reaching arms
        c.line([(0.70, 0.44), (0.88, 0.58)], shade(cloak, 0.7), 0.06)
        c.circle(0.11, 0.61, 0.035, hexc("#c8d0d4"))
        c.circle(0.89, 0.59, 0.035, hexc("#c8d0d4"))
    return draw


def reaper():
    """The Reaper (Characters): a hooded black robe, a skull in the hood, a scythe held upright."""
    robe, bone, wood, steel = hexc("#2a2430"), hexc("#e6dcc4"), hexc("#6a4a2e"), hexc("#b8c0c8")

    def draw(c):
        c.ellipse(0.20, 0.88, 0.80, 0.97, (0, 0, 0, 70))
        c.line([(0.78, 0.94), (0.70, 0.08)], wood, 0.045)  # scythe shaft, behind him
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.52, 0.16), (0.30, 0.26), (0.40, 0.16), (0.56, 0.08)], steel)  # blade
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.56, 0.14), (0.62, 0.09)], shade(steel, 1.3))
        c.poly([(0.34, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94), (0.40, 0.86), (0.24, 0.92)], robe)
        c.poly([(0.50, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94)], shade(robe, 0.7))
        c.ellipse(0.32, 0.14, 0.66, 0.50, robe)  # hood
        c.ellipse(0.50, 0.14, 0.66, 0.50, shade(robe, 0.75))
        c.ellipse(0.38, 0.22, 0.60, 0.46, (12, 9, 14, 255))
        c.ellipse(0.41, 0.25, 0.57, 0.43, bone)  # skull
        c.circle(0.455, 0.32, 0.025, (20, 14, 18, 255))
        c.circle(0.525, 0.32, 0.025, (20, 14, 18, 255))
        c.rect(0.46, 0.38, 0.52, 0.41, (20, 14, 18, 255))
        c.line([(0.58, 0.44), (0.72, 0.52)], shade(robe, 0.85), 0.07)  # sleeve to the shaft
        c.circle(0.73, 0.52, 0.035, bone)  # bony hand
        c.line([(0.40, 0.44), (0.30, 0.62)], robe, 0.07)
        c.circle(0.30, 0.63, 0.03, bone)
    return draw


def frost_giant():
    skin, beard, cloth = hexc("#8fb6d0"), hexc("#eef6fb"), hexc("#4a5f7a")

    def draw(c):
        c.ellipse(0.12, 0.88, 0.88, 0.97, (0, 0, 0, 70))
        c.rect(0.32, 0.74, 0.46, 0.92, cloth)
        c.rect(0.54, 0.74, 0.68, 0.92, shade(cloth, 0.8))
        c.poly([(0.20, 0.40), (0.80, 0.40), (0.74, 0.78), (0.26, 0.78)], skin)  # torso
        c.poly([(0.50, 0.40), (0.80, 0.40), (0.74, 0.78), (0.50, 0.78)], shade(skin, 0.82))
        c.rect(0.26, 0.64, 0.74, 0.76, cloth)  # belt kilt
        c.line([(0.22, 0.44), (0.10, 0.72)], skin, 0.09)
        c.line([(0.78, 0.44), (0.90, 0.70)], shade(skin, 0.82), 0.09)
        c.circle(0.50, 0.26, 0.15, skin)  # head
        c.poly([(0.38, 0.30), (0.62, 0.30), (0.56, 0.52), (0.50, 0.56), (0.44, 0.52)], beard)
        c.circle(0.45, 0.24, 0.022, (20, 14, 10, 255))
        c.circle(0.55, 0.24, 0.022, (20, 14, 10, 255))
        for x in (0.40, 0.50, 0.60):  # ice crown
            c.poly([(x - 0.04, 0.14), (x, 0.02), (x + 0.04, 0.14)], beard)
    return draw


def elder_drake():
    scale, belly, wing = hexc("#8a2f2a"), hexc("#d9a64a"), hexc("#5a1f1c")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.poly([(0.46, 0.40), (0.02, 0.06), (0.10, 0.40), (0.00, 0.46), (0.30, 0.62)], wing)
        c.poly([(0.58, 0.40), (0.98, 0.04), (0.92, 0.40), (1.00, 0.46), (0.72, 0.62)], shade(wing, 0.8))
        c.line([(0.66, 0.80), (0.88, 0.86), (0.98, 0.70)], scale, 0.07)
        c.ellipse(0.24, 0.44, 0.76, 0.88, scale)
        c.ellipse(0.34, 0.56, 0.66, 0.86, belly)
        c.rect(0.32, 0.80, 0.42, 0.93, shade(scale, 0.7))
        c.rect(0.58, 0.80, 0.68, 0.93, shade(scale, 0.7))
        c.line([(0.48, 0.50), (0.36, 0.26)], scale, 0.12)  # neck
        c.ellipse(0.16, 0.10, 0.48, 0.32, scale)  # head
        c.poly([(0.18, 0.20), (0.02, 0.26), (0.20, 0.30)], shade(scale, 0.85))  # snout
        for x in (0.30, 0.40):
            c.poly([(x, 0.14), (x + 0.06, 0.00), (x + 0.08, 0.14)], belly)  # horns
        c.circle(0.28, 0.18, 0.03, hexc("#f2d23c"))
        c.circle(0.28, 0.18, 0.012, (20, 14, 10, 255))
        c.poly([(0.04, 0.27), (0.10, 0.31), (0.06, 0.34)], hexc("#ff8a2a"))  # ember breath
    return draw


# ---------------------------------------------------------------- crafting

TOTEM_WOOD = {"normal": "#8a5a32", "oak": "#6e4a2a", "willow": "#7a7444", "maple": "#7a4a2a", "yew": "#5a3a28",
              "ironwood": "#4f5560", "elderwood": "#4a3a5a"}


TOTEM_TIERS = [1, 2, 3, 4, 5]
# Band trim per tier (I plain wood, II bronze, III silver, IV gold, V gold) and its sapphire eyes from IV.
TOTEM_TRIM = {2: "#b8783a", 3: "#c8ccd4", 4: "#e8b830", 5: "#f0c838"}


def totem_id(wood, bone, tier):
    return ("bone_totem_" if bone else "totem_") + wood + ("_%d" % tier if tier > 1 else "")


def totem(wood, bone=False, tier=1):
    """Carved pole with a face; feather totems wear feathers, bone totems a skull. Higher tiers get metal bands,
    tier pips down the front, sapphire eyes (IV+) and a glow (V)."""
    wood = hexc(wood)

    def draw(c):
        c.ellipse(0.26, 0.86, 0.74, 0.96, (0, 0, 0, 70))
        c.rect(0.34, 0.14, 0.66, 0.92, wood)
        c.rect(0.50, 0.14, 0.66, 0.92, shade(wood, 0.78))
        band = hexc(TOTEM_TRIM[tier]) if tier > 1 else shade(wood, 1.3)
        c.rect(0.30, 0.48, 0.70, 0.54, band)  # carved bands (metal from tier II)
        c.rect(0.30, 0.76, 0.70, 0.82, band)
        eye = hexc("#5aa0ff") if tier >= 4 else (28, 22, 18, 255)
        c.rect(0.39, 0.24, 0.45, 0.30, eye)  # face
        c.rect(0.55, 0.24, 0.61, 0.30, eye)
        c.rect(0.42, 0.36, 0.58, 0.40, (28, 22, 18, 255))
        if tier == 1:
            c.poly([(0.46, 0.58), (0.54, 0.58), (0.50, 0.70)], shade(wood, 1.45))  # carved arrow
        else:
            for i in range(min(tier - 1, 3)):  # tier pips: one per tier above I
                x = 0.50 - (min(tier - 1, 3) - 1) * 0.06 + i * 0.12
                c.rect(x - 0.035, 0.67, x + 0.035, 0.73, band)
        if tier == 5:
            c.rect(0.30, 0.18, 0.70, 0.22, band)  # gold crown band
            c.rect(0.30, 0.62, 0.70, 0.66, band)
            g = hexc("#ffe680")
            c.circle(0.24, 0.40, 0.025, g)  # sparkles
            c.circle(0.78, 0.30, 0.02, g)
            c.circle(0.76, 0.86, 0.02, g)
        if bone:
            ivory = hexc("#e6dcc4")
            c.ellipse(0.38, 0.02, 0.62, 0.20, ivory)  # skull cap
            c.circle(0.45, 0.11, 0.025, (28, 22, 18, 255))
            c.circle(0.55, 0.11, 0.025, (28, 22, 18, 255))
            c.line([(0.24, 0.60), (0.34, 0.66)], ivory, 0.04)
            c.line([(0.66, 0.66), (0.76, 0.60)], ivory, 0.04)
        else:
            fe = hexc("#efe8da")
            c.poly([(0.36, 0.16), (0.20, 0.00), (0.30, 0.18)], fe)  # feathers
            c.poly([(0.64, 0.16), (0.80, 0.00), (0.70, 0.18)], shade(fe, 0.85))
            c.poly([(0.46, 0.14), (0.50, -0.02), (0.54, 0.14)], hexc("#c2483f"))
    return draw


def amulet(metal, gem="#3f6fd0"):
    m, g = hexc(metal), hexc(gem)

    def draw(c):
        c.ellipse(0.18, 0.08, 0.82, 0.70, shade(m, 0.7))  # chain loop
        c.ellipse(0.24, 0.12, 0.76, 0.64, (0, 0, 0, 0))
        c.ellipse(0.24, 0.12, 0.76, 0.64, (0, 0, 0, 0))
        c.circle(0.50, 0.70, 0.20, m)  # pendant
        c.circle(0.50, 0.70, 0.20, m)
        c.circle(0.54, 0.74, 0.16, shade(m, 0.8))
        c.poly([(0.50, 0.58), (0.60, 0.70), (0.50, 0.82), (0.40, 0.70)], g)
        c.circle(0.47, 0.66, 0.025, shade(g, 1.6))
    return draw


# Gems (ContentDb.Gems): their colour, used for the gem, its rock, its ring and the amulets set with it.
GEMS = {"amethyst": "#9a5fd0", "sapphire": "#3f6fd0", "emerald": "#3fae6a", "ruby": "#d0405a", "diamond": "#dff2ff"}
# The gem each metal's amulet is set with (ContentDb.CraftingRecipes amulets).
AMULET_GEM = {"bronze": "amethyst", "iron": "amethyst", "steel": "sapphire", "duskite": "emerald", "starsteel": "ruby"}


def gem_ring(color="#3f6fd0"):
    gold, g = hexc("#e2b23f"), hexc(color)

    def draw(c):
        c.ellipse(0.16, 0.36, 0.84, 0.92, shade(gold, 0.65))
        c.ellipse(0.16, 0.34, 0.84, 0.88, gold)
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.poly([(0.36, 0.30), (0.50, 0.10), (0.64, 0.30), (0.50, 0.42)], g)
        c.circle(0.46, 0.22, 0.03, shade(g, 1.8))
    return draw


def icon_spool():
    """Crafting: a spool of thread with a carving knife across the front."""
    wood, wood_dark, wood_light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    steel, steel_dark, steel_light = hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0")
    thread, flange = hexc("#e6dcc4"), hexc("#8a5a32")

    def draw(c):
        x0, y0, x1, y1 = 0.14, 0.08, 0.66, 0.74
        w, h = x1 - x0, y1 - y0
        f = h * 0.13
        c.rect(x0 + w * 0.12, y0 + f, x1 - w * 0.12, y1 - f, thread)
        c.rect(x0 + w * 0.5, y0 + f, x1 - w * 0.12, y1 - f, shade(thread, 0.82))
        for k in range(1, 5):  # windings
            y = y0 + f + (h - 2 * f) * k / 5
            c.line([(x0 + w * 0.12, y - h * 0.03), (x1 - w * 0.12, y + h * 0.03)], shade(thread, 0.72), 0.018)
        for fy in (y0, y1 - f):  # flanges
            c.rect(x0, fy, x1, fy + f, flange)
            c.rect(x0 + w * 0.5, fy, x1, fy + f, shade(flange, 0.75))
        c.line([(0.48, 0.60), (0.60, 0.78), (0.80, 0.84), (0.92, 0.76)], thread, 0.03)  # loose end
        # Knife across the front: handle bottom-left, blade up to the right.
        a, b, tip = (0.14, 0.92), (0.38, 0.66), (0.90, 0.20)
        c.line([a, b], wood, 0.09)
        c.circle(a[0], a[1], 0.045, wood_dark)
        c.line([(0.17, 0.86), (0.35, 0.67)], wood_light, 0.02)
        c.rect(b[0] - 0.035, b[1] - 0.035, b[0] + 0.035, b[1] + 0.035, hexc("#c9a13a"))  # collar
        dx, dy = tip[0] - b[0], tip[1] - b[1]
        n = (dx * dx + dy * dy) ** 0.5
        px, py = -dy / n, dx / n
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, (b[0] - px * 0.04, b[1] - py * 0.04)], steel)
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, b], steel_dark)
        c.line([b, tip], steel_light, 0.015)
    return draw


def tool_knife(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.16, 0.86), (0.42, 0.58)], hexc("#7a5130"), 0.09)
        c.circle(0.16, 0.86, 0.045, hexc("#5a3b1f"))
        c.poly([(0.38, 0.56), (0.48, 0.66), (0.88, 0.14), (0.74, 0.18)], m)
        c.poly([(0.48, 0.66), (0.88, 0.14), (0.62, 0.48)], shade(m, 0.75))
        c.line([(0.42, 0.58), (0.80, 0.18)], shade(m, 1.5), 0.02)
    return draw


def pet_magpie():
    black, white, blue = hexc("#24262e"), hexc("#eef1f4"), hexc("#3a5aa8")

    def draw(c):
        c.poly([(0.62, 0.62), (0.96, 0.86), (0.90, 0.92), (0.58, 0.72)], blue)  # long tail
        c.ellipse(0.22, 0.38, 0.70, 0.80, black)
        c.ellipse(0.30, 0.56, 0.62, 0.80, white)  # belly
        c.ellipse(0.40, 0.44, 0.72, 0.64, blue)  # wing
        c.circle(0.32, 0.32, 0.15, black)  # head
        c.poly([(0.18, 0.32), (0.04, 0.36), (0.18, 0.38)], hexc("#3a3a3a"))  # beak
        c.line([(0.40, 0.80), (0.38, 0.92)], hexc("#3a3a3a"), 0.025)
        c.line([(0.50, 0.80), (0.52, 0.92)], hexc("#3a3a3a"), 0.025)
        c.circle(0.10, 0.44, 0.03, hexc("#e2b23f"))  # shiny thing
        _eye(c, 0.28, 0.30)
    return draw
# ---------------------------------------------------------------- ranged, magic and skill trees

STAFF_GEMS = {"normal": "#7fe3e0", "oak": "#79c85a", "willow": "#e0c04a", "maple": "#e8842e", "yew": "#d0524a",
              "ironwood": "#a9c3e0", "elderwood": "#c08af0"}


def _bow(c, wood, arrow=False, strung=True):
    w = hexc(wood)
    limb = [(0.20, 0.14), (0.46, 0.14), (0.70, 0.30), (0.84, 0.54), (0.84, 0.82)]
    if not strung:  # an unstrung stave: straighter limbs, no string
        limb = [(0.16, 0.10), (0.40, 0.22), (0.62, 0.40), (0.80, 0.62), (0.88, 0.86)]
    else:
        c.line([(0.20, 0.14), (0.84, 0.82)], hexc("#e6dcc4"), 0.03)  # string
    c.line(limb, shade(w, 0.7), 0.11)
    c.line(limb, w, 0.07)
    c.line([(0.62, 0.24), (0.76, 0.38)], shade(w, 1.5), 0.05)  # grip wrap
    c.circle(limb[0][0], limb[0][1], 0.04, shade(w, 1.4))
    c.circle(limb[-1][0], limb[-1][1], 0.04, shade(w, 1.4))
    if arrow:
        c.line([(0.30, 0.74), (0.74, 0.28)], hexc("#c9a678"), 0.035)
        c.poly([(0.84, 0.18), (0.66, 0.24), (0.78, 0.36)], hexc("#c9ced6"))
        c.poly([(0.22, 0.82), (0.24, 0.66), (0.38, 0.80)], hexc("#c2483f"))


def bow(wood, strung=True):
    def draw(c):
        _bow(c, wood, strung=strung)
    return draw


# Arrows (ContentDb.ArrowRecipes): tier -> (shaft wood, head colour or None for a sharpened wooden point, fletching).
ARROWS = {
    "wooden": ("normal", None, "#e8e4da"),
    "bronze": ("normal", METALS["bronze"], "#e8e4da"),
    "iron": ("oak", METALS["iron"], "#e8e4da"),
    "steel": ("willow", METALS["steel"], "#e8e4da"),
    "duskite": ("maple", METALS["duskite"], "#d8d0f0"),
    "starsteel": ("yew", METALS["starsteel"], "#c2483f"),
    "ironwood": ("ironwood", METALS["starsteel"], "#c2483f"),
    "elderwood": ("elderwood", METALS["starsteel"], "#e8c060"),
}


def arrows(tier):
    """A bundle of three arrows, points up and to the right."""
    wood, head, fletch = ARROWS[tier]
    w, f = hexc(TOTEM_WOOD[wood]), hexc(fletch)
    h = hexc(head) if head else shade(w, 1.35)

    def draw(c):
        for dx, dy in ((-0.10, 0.06), (0.0, 0.0), (0.08, 0.10)):
            x0, y0, x1, y1 = 0.18 + dx, 0.86 + dy - 0.06, 0.74 + dx, 0.30 + dy - 0.06
            c.line([(x0, y0), (x1, y1)], shade(w, 0.7), 0.065)
            c.line([(x0, y0), (x1, y1)], w, 0.035)
            # Head: a little kite at the tip.
            c.poly([(x1 + 0.10, y1 - 0.10), (x1 - 0.06, y1 - 0.02), (x1 - 0.02, y1 + 0.02), (x1 + 0.02, y1 + 0.06)], shade(h, 0.75))
            c.poly([(x1 + 0.10, y1 - 0.10), (x1 - 0.03, y1 - 0.01), (x1 + 0.01, y1 + 0.03)], h)
            # Fletching: two vanes at the tail.
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.02, y0 - 0.14), (x0 - 0.06, y0 - 0.04)], f)
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.14, y0 - 0.02), (x0 + 0.04, y0 + 0.06)], shade(f, 0.8))
    return draw


def icon_fletching():
    """Fletching: an arrow with red vanes crossed over a white quill feather."""
    wood, steel, white, red = hexc("#8a5a32"), hexc("#c9ced6"), hexc("#e8e4da"), hexc("#c2483f")

    def draw(c):
        # Quill: from its stem (bottom right) to its tip (top left), notched vanes either side of the spine.
        (x0, y0), (x1, y1), w = (0.82, 0.88), (0.16, 0.12), 0.13
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        px, py = -dy / n, dx / n

        def q(t, s):
            return (x0 + dx * t + px * w * s, y0 + dy * t + py * w * s)
        c.poly([q(0.18, 0), q(0.30, 1), q(0.75, 0.9), (x1, y1), q(0.75, -0.8), q(0.35, -1)], white)
        c.poly([q(0.18, 0), q(0.35, -1), q(0.75, -0.8), (x1, y1)], shade(white, 0.8))
        for t in (0.45, 0.62):
            c.line([q(t, 0), q(t + 0.06, 1.0)], shade(white, 0.65), 0.015)
        c.line([(x0, y0), (x1, y1)], shade(white, 0.55), 0.022)
        # Arrow: shaft, a steel kite head at the top right, two red vanes at the tail.
        c.line([(0.14, 0.86), (0.78, 0.22)], shade(wood, 0.7), 0.07)
        c.line([(0.14, 0.86), (0.78, 0.22)], wood, 0.04)
        u, k = 0.7071, 0.7071 * 0.08
        bx, by = 0.90 - u * 0.20, 0.10 + u * 0.20
        c.poly([(0.90, 0.10), (bx + k, by + k), (bx + u * 0.05, by - u * 0.05), (bx - k, by - k)], shade(steel, 0.75))
        c.poly([(0.90, 0.10), (bx + k, by + k), (bx + u * 0.05, by - u * 0.05)], steel)
        ax, ay = 0.10 + u * 0.03, 0.90 - u * 0.03
        ex, ey = 0.10 + u * 0.22, 0.90 - u * 0.22
        v, e = u * 0.09, u * 0.04
        c.poly([(ax, ay), (ex, ey), (ex - e + v * 0.4, ey + e + v * 0.4), (ax + v, ay + v)], red)
        c.poly([(ax, ay), (ex, ey), (ex - e - v * 0.4, ey + e - v * 0.4), (ax - v, ay - v)], shade(red, 0.78))
        c.line([(ax, ay), (ex, ey)], shade(red, 0.6), 0.02)
    return draw


def tool_whittler(metal):
    """Fletching's shop tool: a short whittling knife with a hooked blade, a feather tied to the grip."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.14, 0.88), (0.46, 0.56)], hexc("#6b4426"), 0.10)
        c.line([(0.16, 0.84), (0.44, 0.56)], hexc("#8a5a32"), 0.05)
        c.poly([(0.42, 0.52), (0.52, 0.62), (0.80, 0.30), (0.84, 0.16), (0.70, 0.26)], m)
        c.poly([(0.52, 0.62), (0.80, 0.30), (0.84, 0.16), (0.62, 0.48)], shade(m, 0.75))
        c.line([(0.46, 0.54), (0.74, 0.26)], shade(m, 1.5), 0.02)
        c.poly([(0.20, 0.80), (0.06, 0.62), (0.12, 0.58), (0.26, 0.74)], hexc("#e8e4da"))
    return draw


def pet_porcupine():
    body, quill, tip = hexc("#7a5a3a"), hexc("#c8b48a"), hexc("#3a2a1e")

    def draw(c):
        for i in range(9):  # quills fanning over the back
            a = math.radians(200 - i * 20)
            x0, y0 = 0.52 + math.cos(a) * 0.20, 0.58 - math.sin(a) * 0.20
            x1, y1 = 0.52 + math.cos(a) * 0.42, 0.58 - math.sin(a) * 0.40
            c.line([(x0, y0), (x1, y1)], quill, 0.035)
            c.circle(x1, y1, 0.02, tip)
        c.ellipse(0.24, 0.40, 0.82, 0.86, body)
        c.ellipse(0.12, 0.56, 0.40, 0.82, shade(body, 1.25))  # face
        c.circle(0.12, 0.70, 0.03, tip)  # nose
        _eye(c, 0.24, 0.64)
        for x in (0.34, 0.66):
            c.rect(x - 0.03, 0.84, x + 0.03, 0.92, shade(body, 0.7))
    return draw


def icon_bow():
    def draw(c):
        _bow(c, "#8a5a32", arrow=True)
    return draw


def _staff_item(c, wood, gem, sparks=False):
    w, g = hexc(wood), hexc(gem)
    c.line([(0.22, 0.92), (0.62, 0.34)], shade(w, 0.7), 0.10)
    c.line([(0.22, 0.92), (0.62, 0.34)], w, 0.06)
    c.line([(0.54, 0.40), (0.56, 0.22)], shade(w, 1.3), 0.05)  # prongs holding the gem
    c.line([(0.66, 0.42), (0.82, 0.36)], shade(w, 1.3), 0.05)
    c.circle(0.70, 0.24, 0.13, g)
    c.circle(0.73, 0.27, 0.09, shade(g, 0.75))
    c.circle(0.66, 0.20, 0.035, shade(g, 1.7))
    if sparks:
        for x, y, r in ((0.28, 0.22, 0.06), (0.90, 0.58, 0.05), (0.40, 0.56, 0.04)):
            c.poly([(x, y - r * 1.6), (x + r * 0.5, y), (x, y + r * 1.6), (x - r * 0.5, y)], hexc("#fff0c4"))
            c.poly([(x - r * 1.6, y), (x, y - r * 0.5), (x + r * 1.6, y), (x, y + r * 0.5)], hexc("#fff0c4"))


def staff(wood, gem):
    def draw(c):
        _staff_item(c, wood, gem)
    return draw


def blank_staff(wood):
    """A carved staff before Inscription: the same shaft and prongs, holding an empty socket instead of a gem."""
    def draw(c):
        w = hexc(wood)
        c.line([(0.22, 0.92), (0.62, 0.34)], shade(w, 0.7), 0.10)
        c.line([(0.22, 0.92), (0.62, 0.34)], w, 0.06)
        c.line([(0.54, 0.40), (0.56, 0.22)], shade(w, 1.3), 0.05)  # prongs around an empty socket
        c.line([(0.66, 0.42), (0.82, 0.36)], shade(w, 1.3), 0.05)
        c.circle(0.70, 0.24, 0.12, shade(w, 0.55))
        c.circle(0.70, 0.24, 0.07, shade(w, 0.35))
        for x, y in ((0.36, 0.72), (0.46, 0.58)):  # bare carving notches, waiting for glyphs
            c.circle(x, y, 0.025, shade(w, 1.45))
    return draw


def icon_staff():
    def draw(c):
        _staff_item(c, "#6b4426", "#8a8af0", sparks=True)
    return draw


def crude_bow(strung=True):
    """A bent green stick with a twine string: no grip wrap, rough knots. Unstrung: a straighter stick."""
    def draw(c):
        w = hexc("#9a7a4a")
        limb = [(0.22, 0.16), (0.44, 0.18), (0.66, 0.32), (0.80, 0.54), (0.82, 0.80)]
        if strung:
            c.line([(0.22, 0.16), (0.82, 0.80)], hexc("#b8a27a"), 0.03)  # twine
        else:
            limb = [(0.16, 0.12), (0.40, 0.24), (0.62, 0.42), (0.80, 0.64), (0.88, 0.86)]
        c.line(limb, shade(w, 0.65), 0.10)
        c.line(limb, w, 0.06)
        for x, y in ((0.40, 0.18), (0.72, 0.42)):  # knots
            c.circle(x, y, 0.035, shade(w, 0.7))
    return draw


def crude_staff():
    """A crooked stick with a grey river stone lashed on top."""
    def draw(c):
        w, g = hexc("#8a6a3e"), hexc("#9aa0a6")
        stick = [(0.22, 0.92), (0.38, 0.70), (0.44, 0.56), (0.58, 0.40)]
        c.line(stick, shade(w, 0.65), 0.10)
        c.line(stick, w, 0.06)
        c.circle(0.66, 0.28, 0.13, shade(g, 0.7))
        c.circle(0.66, 0.28, 0.10, g)
        c.circle(0.62, 0.24, 0.035, shade(g, 1.4))
        c.line([(0.54, 0.30), (0.74, 0.38)], hexc("#b8a27a"), 0.035)  # lashing
    return draw


def pet_falcon():
    body, wing, chest, beak = hexc("#8a6a4a"), hexc("#5a4630"), hexc("#efe2c8"), hexc("#e8b23a")

    def draw(c):
        c.poly([(0.66, 0.70), (0.96, 0.86), (0.72, 0.90)], wing)  # tail
        c.ellipse(0.26, 0.34, 0.76, 0.92, body)
        c.ellipse(0.50, 0.42, 0.82, 0.84, wing)
        c.ellipse(0.28, 0.52, 0.54, 0.90, chest)
        for y in (0.62, 0.72, 0.82):
            c.line([(0.34, y), (0.46, y)], shade(body, 0.8), 0.025)
        c.circle(0.40, 0.30, 0.19, body)
        c.poly([(0.22, 0.28), (0.08, 0.36), (0.20, 0.42), (0.26, 0.38)], beak)
        c.poly([(0.30, 0.22), (0.44, 0.20), (0.40, 0.26)], shade(body, 0.6))  # brow
        _eye(c, 0.34, 0.29, 0.04)
        c.line([(0.42, 0.92), (0.40, 0.99)], beak, 0.03)
        c.line([(0.58, 0.92), (0.60, 0.99)], beak, 0.03)
    return draw


def pet_owl():
    body, belly, wing, beak = hexc("#6a5a9a"), hexc("#cfc4ea"), hexc("#4a3f74"), hexc("#e8b23a")

    def draw(c):
        c.poly([(0.24, 0.26), (0.26, 0.04), (0.42, 0.18)], body)  # ear tufts
        c.poly([(0.58, 0.18), (0.74, 0.04), (0.76, 0.26)], body)
        c.ellipse(0.18, 0.14, 0.82, 0.94, body)
        c.ellipse(0.32, 0.50, 0.68, 0.92, belly)
        c.ellipse(0.10, 0.44, 0.30, 0.84, wing)
        c.ellipse(0.70, 0.44, 0.90, 0.84, wing)
        c.circle(0.37, 0.36, 0.13, hexc("#f4efe0"))
        c.circle(0.63, 0.36, 0.13, hexc("#f4efe0"))
        c.circle(0.37, 0.36, 0.06, (20, 14, 10, 255))
        c.circle(0.63, 0.36, 0.06, (20, 14, 10, 255))
        c.circle(0.35, 0.34, 0.02, (255, 255, 255, 255))
        c.circle(0.61, 0.34, 0.02, (255, 255, 255, 255))
        c.poly([(0.45, 0.44), (0.55, 0.44), (0.50, 0.56)], beak)
        c.poly([(0.50, 0.00), (0.53, 0.07), (0.60, 0.08), (0.54, 0.12), (0.50, 0.10)], hexc("#f3cd75"))  # spark
    return draw


def _star(c, cx, cy, r_out, r_in, n, col, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180.0 / n)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    c.poly(pts, col)


def talent_accuracy():
    def draw(c):
        c.circle(0.50, 0.50, 0.42, hexc("#c2483f"))
        c.circle(0.50, 0.50, 0.31, hexc("#f4efe0"))
        c.circle(0.50, 0.50, 0.20, hexc("#c2483f"))
        c.circle(0.50, 0.50, 0.09, hexc("#f3cd75"))
    return draw


def talent_maxhit():
    def draw(c):
        _star(c, 0.50, 0.50, 0.46, 0.24, 8, hexc("#e8842e"))
        _star(c, 0.50, 0.50, 0.30, 0.15, 8, hexc("#f3cd75"), rot=-67)
        c.circle(0.50, 0.50, 0.10, hexc("#fff0c4"))
    return draw


def talent_evasion():
    steel = hexc("#6489b3")

    def draw(c):
        c.poly([(0.14, 0.12), (0.86, 0.12), (0.84, 0.52), (0.50, 0.94), (0.16, 0.52)], hexc("#c9d6e4"))
        c.poly([(0.21, 0.19), (0.79, 0.19), (0.77, 0.50), (0.50, 0.85), (0.23, 0.50)], steel)
        c.poly([(0.50, 0.19), (0.79, 0.19), (0.77, 0.50), (0.50, 0.85)], shade(steel, 0.78))
        c.line([(0.34, 0.50), (0.46, 0.62), (0.68, 0.34)], hexc("#f4efe0"), 0.07)  # tick: a hit turned away
    return draw


def talent_speed():
    def draw(c):
        c.poly([(0.58, 0.04), (0.20, 0.56), (0.44, 0.56), (0.36, 0.96), (0.80, 0.40), (0.54, 0.40)], hexc("#f3cd75"))
        c.poly([(0.58, 0.04), (0.42, 0.26), (0.54, 0.40), (0.80, 0.40), (0.54, 0.40)], hexc("#fff0c4"))
    return draw


def talent_crit():
    def draw(c):
        c.circle(0.50, 0.50, 0.40, hexc("#8a2a2a"))
        c.circle(0.50, 0.50, 0.30, hexc("#c2483f"))
        _star(c, 0.50, 0.50, 0.48, 0.10, 4, hexc("#fff0c4"))
        _star(c, 0.50, 0.50, 0.26, 0.08, 4, hexc("#f3cd75"), rot=-45)
    return draw


def talent_lifesteal():
    red = hexc("#c2483f")

    def draw(c):
        c.poly([(0.50, 0.04), (0.78, 0.56), (0.22, 0.56)], red)
        c.circle(0.50, 0.62, 0.29, red)
        c.ellipse(0.52, 0.44, 0.78, 0.90, shade(red, 0.75))
        c.circle(0.40, 0.56, 0.07, hexc("#ffd9d4"))
    return draw


def talent_regen():
    green = hexc("#79a85a")

    def draw(c):
        c.circle(0.34, 0.38, 0.20, green)
        c.circle(0.66, 0.38, 0.20, green)
        c.poly([(0.15, 0.44), (0.50, 0.88), (0.85, 0.44), (0.50, 0.40)], green)
        c.poly([(0.50, 0.40), (0.85, 0.44), (0.50, 0.88)], shade(green, 0.78))
        c.rect(0.44, 0.30, 0.56, 0.66, hexc("#f4efe0"))
        c.rect(0.32, 0.42, 0.68, 0.54, hexc("#f4efe0"))
    return draw


def talent_loot():
    sack = hexc("#8a5a32")

    def draw(c):
        c.poly([(0.36, 0.30), (0.30, 0.10), (0.50, 0.18), (0.70, 0.10), (0.64, 0.30)], shade(sack, 1.2))
        c.ellipse(0.16, 0.28, 0.84, 0.94, sack)
        c.ellipse(0.50, 0.34, 0.84, 0.94, shade(sack, 0.78))
        c.rect(0.34, 0.26, 0.66, 0.33, hexc("#e6dcc4"))
        c.circle(0.50, 0.62, 0.15, hexc("#e2b23f"))
        c.circle(0.50, 0.62, 0.09, hexc("#f3cd75"))
    return draw


def talent_xp():
    def draw(c):
        _star(c, 0.50, 0.54, 0.46, 0.20, 5, hexc("#d9ad55"))
        _star(c, 0.50, 0.54, 0.28, 0.12, 5, hexc("#f3cd75"))
    return draw


# ---------------------------------------------------------------- inscription

# Bark: outer colour, inner (curled) colour, mark colour, and an optional glow for the magic barks.
# Raw bark strips: birch (low tier), basic (any tree, crafted into Inscription Bark), silver (high tier).
BARKS = {"birch": ("#ece6da", "#d8a86a", "#2a2622", None), "basic": ("#6e4a2a", "#c99a5c", "#4a3020", None),
         "silver": ("#c8d0dc", "#9fb4d8", "#8a96a8", "#f2f8ff")}


def bark_sheet():
    """Inscription Bark: basic bark flattened and trimmed into a neat sheet, tied with twine, ready to write on."""
    face, edge, line, twine = hexc("#d9b77e"), hexc("#8a5a32"), hexc("#b08a56"), hexc("#c23a3a")

    def draw(c):
        c.poly([(0.18, 0.30), (0.78, 0.22), (0.84, 0.74), (0.24, 0.82)], shade(edge, 0.8))  # back sheet
        c.poly([(0.14, 0.26), (0.74, 0.18), (0.80, 0.70), (0.20, 0.78)], edge)
        c.poly([(0.18, 0.29), (0.71, 0.22), (0.76, 0.66), (0.23, 0.74)], face)
        for k in range(3):  # bark grain
            y = 0.36 + k * 0.12
            c.line([(0.24, y + 0.03), (0.68, y - 0.03)], line, 0.025)
        c.line([(0.46, 0.20), (0.52, 0.76)], twine, 0.05)  # twine around the sheets
        c.rect(0.46, 0.44, 0.52, 0.50, shade(twine, 0.7))
    return draw


def bark(outer, inner, mark, glow=None):
    """A strip of bark peeled off the tree, curling up at the right end."""
    o, i, m = hexc(outer), hexc(inner), hexc(mark)

    def draw(c):
        c.poly([(0.10, 0.70), (0.62, 0.30), (0.74, 0.46), (0.22, 0.86)], o)
        c.poly([(0.16, 0.82), (0.70, 0.42), (0.74, 0.46), (0.22, 0.86)], shade(o, 0.75))  # underside
        c.circle(0.72, 0.34, 0.15, shade(i, 0.8))  # the curl, inner side out
        c.circle(0.72, 0.34, 0.10, i)
        c.circle(0.74, 0.32, 0.05, shade(i, 0.75))
        for x0, y0 in ((0.24, 0.66), (0.38, 0.56), (0.50, 0.46)):
            c.line([(x0, y0), (x0 + 0.07, y0 + 0.05)], m, 0.03)  # streaks across the strip
        if glow:
            for x, y in ((0.30, 0.60), (0.56, 0.42)):
                c.rect(x - 0.02, y - 0.02, x + 0.02, y + 0.02, hexc(glow))
    return draw


# Glyph element colours (ContentDb.InscriptionRecipes).
GLYPHS = {"air": "#8fb4d8", "water": "#4f97d8", "earth": "#7aa04a", "fire": "#ee6a2a",
          "dust": "#6a5a7a", "mud": "#7a5a3a", "storm": "#f2d23c", "smoke": "#8a8a96", "steam": "#d8e8f0",
          "magma": "#e0482a", "void": "#9a5ad8", "soul": "#f06a9a"}


def glyph(element):
    """A square bark tablet with the element's sign glowing on it."""
    g = hexc(GLYPHS[element])
    tab = hexc("#c9a46a")

    def draw(c):
        c.rect(0.16, 0.18, 0.84, 0.86, shade(tab, 0.7))
        c.rect(0.16, 0.14, 0.80, 0.82, tab)
        c.rect(0.22, 0.20, 0.74, 0.76, shade(tab, 1.12))
        w = 0.05
        if element == "air":  # three wind lines
            for y, x1 in ((0.36, 0.66), (0.48, 0.60), (0.60, 0.66)):
                c.line([(0.30, y), (x1, y)], g, w)
        elif element == "water":  # droplet
            c.poly([(0.48, 0.24), (0.64, 0.52), (0.32, 0.52)], g)
            c.circle(0.48, 0.56, 0.16, g)
        elif element == "earth":  # triangle with a bar (alchemy sign)
            c.poly([(0.30, 0.30), (0.66, 0.30), (0.48, 0.66)], g)
            c.poly([(0.38, 0.36), (0.58, 0.36), (0.48, 0.54)], shade(tab, 1.12))
            c.line([(0.28, 0.42), (0.68, 0.42)], g, w)
        elif element == "fire":  # flame
            c.poly([(0.48, 0.22), (0.66, 0.56), (0.56, 0.70), (0.40, 0.70), (0.30, 0.56)], g)
            c.poly([(0.48, 0.42), (0.56, 0.60), (0.40, 0.60)], hexc("#ffd36a"))
        elif element == "storm":  # lightning bolt
            c.poly([(0.54, 0.22), (0.34, 0.50), (0.48, 0.50), (0.40, 0.74), (0.64, 0.42), (0.50, 0.42), (0.60, 0.22)], g)
        elif element == "dust":  # a swirl of specks
            for x, y, r in ((0.34, 0.60, 0.07), (0.48, 0.48, 0.08), (0.60, 0.36, 0.06), (0.62, 0.62, 0.05), (0.38, 0.36, 0.05), (0.50, 0.68, 0.04)):
                c.circle(x, y, r, g)
        elif element == "mud":  # a puddle with a bubble
            c.poly([(0.28, 0.58), (0.40, 0.50), (0.58, 0.50), (0.70, 0.60), (0.56, 0.70), (0.36, 0.70)], g)
            c.circle(0.50, 0.40, 0.08, g)
            c.circle(0.52, 0.38, 0.03, shade(tab, 1.12))
        elif element == "smoke":  # two rising puffs
            c.circle(0.42, 0.62, 0.12, g)
            c.circle(0.56, 0.44, 0.10, shade(g, 1.15))
            c.circle(0.46, 0.30, 0.07, shade(g, 1.25))
        elif element == "steam":  # wavy rising lines over a drop
            for x in (0.36, 0.48, 0.60):
                c.line([(x, 0.62), (x + 0.04, 0.48), (x, 0.36), (x + 0.04, 0.24)], g, w)
            c.circle(0.48, 0.68, 0.07, hexc("#4f97d8"))
        elif element == "magma":  # a cracked rock glowing from inside
            c.circle(0.48, 0.50, 0.20, hexc("#4a2a22"))
            c.line([(0.36, 0.40), (0.48, 0.52), (0.44, 0.64)], g, w)
            c.line([(0.48, 0.52), (0.62, 0.46)], g, w)
            c.circle(0.48, 0.52, 0.04, hexc("#ffd36a"))
        elif element == "void":  # ring around a dark core
            c.circle(0.48, 0.48, 0.18, g)
            c.circle(0.48, 0.48, 0.10, hexc("#1c1428"))
        else:  # soul: a flame-like wisp with an eye
            c.circle(0.48, 0.54, 0.16, g)
            c.poly([(0.36, 0.48), (0.48, 0.22), (0.60, 0.48)], g)
            c.circle(0.48, 0.54, 0.06, hexc("#fff0f6"))
    return draw


def icon_inkwell():
    """Inscription: parchment with a red rune, an inkwell beside it and a quill standing in the ink."""
    face, glass, ink = hexc("#e8d3a4"), hexc("#3a4a6a"), hexc("#25305a")
    rune, feather, vane = hexc("#c2483f"), hexc("#efe8da"), hexc("#c9c0ae")

    def draw(c):
        # Parchment, slightly skewed, with a curled bottom-right corner.
        c.poly([(0.06, 0.12), (0.62, 0.10), (0.64, 0.86), (0.08, 0.88)], shade(face, 0.7))
        c.poly([(0.08, 0.14), (0.60, 0.12), (0.62, 0.84), (0.10, 0.86)], face)
        c.poly([(0.52, 0.85), (0.62, 0.84), (0.61, 0.74)], shade(face, 0.85))
        cx, cy, sx, sy = 0.34, 0.48, 0.157, 0.228
        c.line([(cx, cy + sy), (cx, cy - sy)], rune, 0.045)  # forked rune
        c.line([(cx - sx, cy - sy), (cx, cy), (cx + sx, cy - sy)], rune, 0.045)
        # Inkwell.
        x0, y0, x1, y1 = 0.56, 0.58, 0.94, 0.94
        w, sh = x1 - x0, y0 + (y1 - y0) * 0.35
        c.poly([(x0, y1), (x0 + w * 0.06, sh), (x1 - w * 0.06, sh), (x1, y1)], glass)
        c.poly([(x0 + w * 0.5, sh), (x1 - w * 0.06, sh), (x1, y1), (x0 + w * 0.5, y1)], shade(glass, 0.72))
        c.line([(x0 + w * 0.18, y0 + (y1 - y0) * 0.5), (x0 + w * 0.16, y1 - 0.04)], shade(glass, 1.6), 0.025)
        c.rect(x0 + w * 0.26, y0, x1 - w * 0.26, sh + 0.01, shade(glass, 1.25))  # neck
        c.ellipse(x0 + w * 0.26, y0 - 0.02, x1 - w * 0.26, y0 + 0.05, ink)
        # Quill standing in the ink.
        nib, top = (0.70, 0.58), (0.98, 0.04)
        c.poly([top, (0.74, 0.12), (0.72, 0.54), (0.77, 0.57), (0.86, 0.28)], feather)
        c.poly([top, (0.86, 0.28), (0.77, 0.57), (0.78, 0.18)], vane)
        c.line([top, nib], shade(vane, 0.7), 0.02)
    return draw


def tool_stylus(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.20, 0.84), (0.66, 0.30)], hexc("#7a5130"), 0.08)  # wooden shaft
        c.line([(0.22, 0.78), (0.60, 0.33)], shade(hexc("#7a5130"), 1.3), 0.02)
        c.rect(0.60, 0.22, 0.72, 0.36, m)  # metal ferrule
        c.poly([(0.66, 0.24), (0.86, 0.08), (0.72, 0.32)], m)  # nib
        c.line([(0.70, 0.24), (0.84, 0.10)], shade(m, 1.5), 0.02)
    return draw


def pet_octopus():
    body, dark = hexc("#7a5ad0"), hexc("#4f3a8a")

    def draw(c):
        for i in range(5):  # tentacles curling out
            x = 0.22 + i * 0.14
            c.line([(x, 0.60), (x - 0.04 + (i % 2) * 0.08, 0.84), (x + 0.04, 0.92)], shade(body, 0.85), 0.07)
        c.ellipse(0.20, 0.16, 0.80, 0.70, body)
        c.ellipse(0.26, 0.20, 0.56, 0.40, shade(body, 1.3))  # shine
        for x in (0.26, 0.44, 0.62):
            c.circle(x + 0.04, 0.56, 0.025, dark)  # spots
        _eye(c, 0.40, 0.42, 0.05)
        _eye(c, 0.60, 0.42, 0.05)
        c.line([(0.86, 0.20), (0.92, 0.44)], hexc("#2a2622"), 0.03)  # a quill held up
        c.poly([(0.84, 0.06), (0.80, 0.22), (0.90, 0.22)], hexc("#efe8da"))
    return draw


# ---------------------------------------------------------------- foraging

FLAX_STEM, FLAX_FLOWER = "#7aa04a", "#7f9fe8"


def flax():
    """A bundle of cut flax stalks tied with a twist, blue flowers at the top."""
    stem, flower = hexc(FLAX_STEM), hexc(FLAX_FLOWER)

    def draw(c):
        for i, dx in enumerate((-0.12, -0.05, 0.02, 0.09, 0.15)):
            top = (0.50 + dx * 1.6, 0.14 + (i % 2) * 0.05)
            c.line([(0.46 + dx * 0.4, 0.90), (0.48 + dx * 0.5, 0.58), top], shade(stem, 0.8 + (i % 3) * 0.15), 0.04)
            c.circle(top[0], top[1], 0.05, flower)
            c.circle(top[0] - 0.015, top[1] - 0.015, 0.02, shade(flower, 1.35))
        c.rect(0.36, 0.60, 0.60, 0.67, hexc("#c9a678"))  # tie
        c.line([(0.36, 0.62), (0.60, 0.62)], shade(hexc("#c9a678"), 1.3), 0.02)
    return draw


def bowstring():
    """A coiled flax cord with looped ends."""
    cord = hexc("#e6dcc4")

    def draw(c):
        c.line([(0.20, 0.54), (0.30, 0.30), (0.50, 0.22), (0.72, 0.30), (0.82, 0.54), (0.72, 0.78), (0.50, 0.86), (0.28, 0.78), (0.22, 0.60)], cord, 0.05)
        c.line([(0.28, 0.54), (0.36, 0.36), (0.50, 0.30), (0.66, 0.36), (0.74, 0.54), (0.66, 0.72), (0.50, 0.78), (0.34, 0.72)], shade(cord, 0.82), 0.04)
        c.circle(0.22, 0.62, 0.07, shade(cord, 0.75))  # end loops
        c.circle(0.22, 0.62, 0.035, (0, 0, 0, 0))
        c.line([(0.22, 0.68), (0.14, 0.86)], cord, 0.04)
        c.circle(0.14, 0.88, 0.05, shade(cord, 0.75))
        c.line([(0.40, 0.26), (0.46, 0.24)], shade(cord, 1.25), 0.02)
    return draw


def berries():
    """A little heap of dark red and purple berries with a leaf."""
    leaf = hexc("#5f9a43")

    def draw(c):
        c.poly([(0.52, 0.30), (0.84, 0.16), (0.70, 0.40)], leaf)
        c.line([(0.54, 0.32), (0.80, 0.18)], shade(leaf, 0.7), 0.02)
        for x, y, col in ((0.30, 0.66, "#8a2f5a"), (0.50, 0.70, "#c2384a"), (0.70, 0.66, "#8a2f5a"), (0.40, 0.50, "#c2384a"),
                          (0.60, 0.50, "#6a3a8a"), (0.50, 0.36, "#8a2f5a")):
            col = hexc(col)
            c.circle(x, y, 0.11, shade(col, 0.65))
            c.circle(x - 0.01, y - 0.01, 0.095, col)
            c.circle(x - 0.04, y - 0.04, 0.025, shade(col, 1.8))
    return draw


def mushroom(cap="#9a5a32", stalk="#ece2c8", glow=None):
    """A plump forest mushroom with a cream stalk. glow: a soft halo and bright spots (Glowcap)."""
    cap, stalk = hexc(cap), hexc(stalk)

    def draw(c):
        c.ellipse(0.22, 0.82, 0.78, 0.94, (0, 0, 0, 60))
        if glow:
            g = hexc(glow)
            c.ellipse(0.04, 0.08, 0.96, 0.66, (g[0], g[1], g[2], 70))
        c.poly([(0.38, 0.88), (0.40, 0.52), (0.60, 0.52), (0.64, 0.88)], stalk)
        c.poly([(0.54, 0.52), (0.60, 0.52), (0.64, 0.88), (0.56, 0.88)], shade(stalk, 0.8))
        c.ellipse(0.12, 0.22, 0.88, 0.62, shade(cap, 0.7))
        c.ellipse(0.12, 0.18, 0.88, 0.56, cap)
        c.ellipse(0.22, 0.24, 0.54, 0.38, shade(cap, 1.35))
        c.rect(0.16, 0.50, 0.84, 0.56, shade(cap, 0.6))
        for x, y in ((0.62, 0.30), (0.72, 0.40), (0.40, 0.44)):
            c.circle(x, y, 0.03, hexc(glow) if glow else shade(cap, 1.6))
    return draw


def sunfruit():
    """A round golden-orange fruit with a sunburst blush and a leaf."""
    skin = hexc("#f0a030")

    def draw(c):
        c.ellipse(0.20, 0.84, 0.80, 0.94, (0, 0, 0, 60))
        c.circle(0.50, 0.56, 0.32, shade(skin, 0.7))
        c.circle(0.48, 0.54, 0.30, skin)
        c.circle(0.56, 0.62, 0.16, hexc("#e0602a"))  # warm blush
        c.circle(0.38, 0.42, 0.08, hexc("#ffe07a"))  # shine
        c.circle(0.36, 0.40, 0.03, hexc("#fff6d0"))
        c.line([(0.50, 0.26), (0.52, 0.14)], hexc("#6b4426"), 0.04)
        c.poly([(0.52, 0.18), (0.80, 0.08), (0.66, 0.26)], hexc("#5f9a43"))
    return draw


def starbloom():
    """A five-petalled pale flower with a glowing gold heart and sparkles."""
    petal, heart = hexc("#e8e4ff"), hexc("#f2d23c")

    def draw(c):
        c.line([(0.50, 0.90), (0.48, 0.60)], hexc("#5f9a43"), 0.05)
        c.poly([(0.48, 0.80), (0.30, 0.70), (0.46, 0.72)], hexc("#5f9a43"))
        _star(c, 0.50, 0.42, 0.40, 0.18, 5, hexc("#a8a0e0"))
        _star(c, 0.50, 0.40, 0.36, 0.16, 5, petal)
        c.circle(0.50, 0.40, 0.11, shade(heart, 0.8))
        c.circle(0.49, 0.39, 0.08, heart)
        c.circle(0.47, 0.37, 0.03, hexc("#fff6d0"))
        for x, y, r in ((0.14, 0.18, 0.04), (0.86, 0.26, 0.035), (0.82, 0.74, 0.03)):
            c.poly([(x, y - r * 1.8), (x + r * 0.5, y), (x, y + r * 1.8), (x - r * 0.5, y)], hexc("#fff0c4"))
            c.poly([(x - r * 1.8, y), (x, y - r * 0.5), (x + r * 1.8, y), (x, y + r * 0.5)], hexc("#fff0c4"))
    return draw


def tea(liquid, vessel="cup", body="#e8e0d0", garnish=None, glow=None):
    """A Stature tea: a cup on a saucer, a clay mug, or a corked vial; steam curls above. garnish: a leaf or
    petal on the rim; glow: sparkles for the rare brews."""
    liquid, body = hexc(liquid), hexc(body)
    steam = (236, 236, 244, 200)

    def draw(c):
        if vessel == "vial":
            c.ellipse(0.24, 0.84, 0.76, 0.96, (0, 0, 0, 60))
            c.rect(0.42, 0.10, 0.58, 0.22, hexc("#9a6a3a"))  # cork
            c.rect(0.40, 0.20, 0.60, 0.34, shade(body, 0.85))  # neck
            c.ellipse(0.22, 0.30, 0.78, 0.92, shade(body, 0.75))
            c.ellipse(0.25, 0.42, 0.75, 0.90, liquid)
            c.ellipse(0.30, 0.46, 0.60, 0.62, shade(liquid, 1.35))
            c.rect(0.33, 0.36, 0.38, 0.70, (255, 255, 255, 150))  # glass glint
        else:
            mug = vessel == "mug"
            if not mug:
                c.ellipse(0.08, 0.78, 0.92, 0.94, shade(body, 0.7))  # saucer
                c.ellipse(0.12, 0.76, 0.88, 0.88, body)
            x0, x1, top, bot = (0.20, 0.72, 0.38, 0.88) if mug else (0.20, 0.76, 0.46, 0.82)
            # handle on the right
            c.ellipse(x1 - 0.06, top + 0.08, x1 + 0.16, bot - 0.10, shade(body, 0.7))
            c.d.ellipse(c._box(x1 - 0.02, top + 0.14, x1 + 0.09, bot - 0.16), fill=(0, 0, 0, 0))
            if mug:
                c.rect(x0, top, x1, bot, shade(body, 0.85))
                c.rect(x0, top, x0 + 0.12, bot, shade(body, 1.15))
                c.rect(x0, top + 0.18, x1, top + 0.22, shade(body, 0.65))  # clay band
            else:
                c.poly([(x0, top), (x1, top), (x1 - 0.06, bot), (x0 + 0.06, bot)], body)
                c.poly([(x0, top), (x0 + 0.12, top), (x0 + 0.16, bot), (x0 + 0.06, bot)], shade(body, 1.15))
            c.ellipse(x0, top - 0.09, x1, top + 0.08, shade(body, 0.6))  # rim
            c.ellipse(x0 + 0.04, top - 0.06, x1 - 0.04, top + 0.06, liquid)
            c.ellipse(x0 + 0.10, top - 0.04, x0 + 0.26, top + 0.00, shade(liquid, 1.4))
            if garnish:
                g = hexc(garnish)
                c.poly([(x1 - 0.14, top - 0.02), (x1 - 0.02, top - 0.14), (x1 + 0.02, top - 0.04)], g)
                c.line([(x1 - 0.12, top - 0.03), (x1 - 0.02, top - 0.11)], shade(g, 0.7), 0.02)
            for sx in (0.36, 0.54):  # steam
                c.line([(sx, top - 0.10), (sx - 0.04, top - 0.18), (sx + 0.02, top - 0.26), (sx - 0.02, top - 0.34)], steam, 0.035)
        if glow:
            gl = hexc(glow)
            for x, y, r in ((0.14, 0.22, 0.04), (0.86, 0.18, 0.035), (0.88, 0.62, 0.03)):
                c.poly([(x, y - r * 1.8), (x + r * 0.5, y), (x, y + r * 1.8), (x - r * 0.5, y)], gl)
                c.poly([(x - r * 1.8, y), (x, y - r * 0.5), (x + r * 1.8, y), (x, y + r * 0.5)], gl)
    return draw


# Tea items (ContentDb.Teas): brewed by Cooking as brew_<id>.
TEAS = ["nettle_tea", "berry_tea", "mushroom_brew", "sunfruit_tea", "glowcap_brew", "starbloom_tonic"]


def cliff_nests():
    """A rocky ledge with two big twig nests and feathers caught on the stone."""
    rock, twig = hexc("#6d6762"), hexc("#8a6237")

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.96, (0, 0, 0, 70))
        c.poly([(0.04, 0.92), (0.10, 0.40), (0.30, 0.20), (0.62, 0.14), (0.86, 0.30), (0.96, 0.92)], rock)
        c.poly([(0.04, 0.92), (0.40, 0.80), (0.96, 0.86), (0.96, 0.92)], shade(rock, 0.65))
        c.poly([(0.10, 0.40), (0.30, 0.20), (0.62, 0.14), (0.50, 0.28), (0.24, 0.40)], shade(rock, 1.25))
        c.poly([(0.40, 0.46), (0.96, 0.40), (0.96, 0.50), (0.44, 0.54)], shade(rock, 0.75))  # upper ledge
        c.poly([(0.06, 0.72), (0.46, 0.68), (0.44, 0.76), (0.06, 0.80)], shade(rock, 0.75))  # lower ledge
        for x, y, s in ((0.68, 0.40, 1.15), (0.24, 0.68, 0.8)):
            c.ellipse(x - 0.17 * s, y - 0.06 * s, x + 0.17 * s, y + 0.08 * s, shade(twig, 0.7))
            c.ellipse(x - 0.16 * s, y - 0.08 * s, x + 0.16 * s, y + 0.04 * s, twig)
            c.ellipse(x - 0.10 * s, y - 0.06 * s, x + 0.10 * s, y, shade(twig, 0.5))
            c.ellipse(x - 0.06 * s, y - 0.10 * s, x + 0.02 * s, y - 0.01 * s, hexc("#bfe0e8"))
            c.ellipse(x + 0.01 * s, y - 0.09 * s, x + 0.08 * s, y - 0.01 * s, shade(hexc("#bfe0e8"), 0.85))
        c.poly([(0.80, 0.62), (0.90, 0.54), (0.88, 0.60)], hexc("#efe8da"))  # a feather caught on the rock
    return draw


def saplings(bark="#c8d0dc", leaf="#a8c8e0", sparkle="#f2f8ff"):
    """A thicket of thin young trees: pale silver trunks, small crowns, a sparkle."""
    bark, leaf = hexc(bark), hexc(leaf)

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.96, (0, 0, 0, 70))
        c.ellipse(0.08, 0.84, 0.92, 0.94, hexc("#4a3a2a"))
        for i, (x, h) in enumerate(((0.22, 0.50), (0.40, 0.64), (0.58, 0.56), (0.76, 0.46))):
            top = 0.88 - h
            c.line([(x, 0.90), (x + 0.02, top + 0.10)], shade(bark, 0.7), 0.06)
            c.line([(x, 0.90), (x + 0.02, top + 0.10)], bark, 0.035)
            c.line([(x - 0.01, 0.78), (x + 0.01, 0.76)], hexc("#2a2622"), 0.015)  # bark marks
            c.circle(x + 0.02, top + 0.06, 0.12, shade(leaf, 0.7))
            c.circle(x + 0.01, top + 0.04, 0.10, leaf if i % 2 == 0 else shade(leaf, 1.1))
        for x, y in ((0.30, 0.24), (0.68, 0.30)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc(sparkle))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc(sparkle))
    return draw


def weeds():
    """Foraging junk: a limp, yellowing clump of weeds with clods of dirt on the roots."""
    stem, dry = hexc("#7a8a4a"), hexc("#a89a4a")

    def draw(c):
        c.ellipse(0.24, 0.74, 0.76, 0.90, hexc("#5a4030"))  # dirt clod
        c.circle(0.34, 0.80, 0.06, hexc("#6a4c38"))
        c.circle(0.62, 0.82, 0.05, hexc("#4a3426"))
        for x, top, lean, col in ((0.34, 0.34, -0.16, stem), (0.44, 0.22, -0.04, dry), (0.52, 0.28, 0.10, stem),
                                  (0.60, 0.40, 0.20, dry), (0.40, 0.46, -0.24, shade(stem, 0.8))):
            c.line([(0.50, 0.78), (x, 0.56), (x + lean, top)], col, 0.04)
            c.poly([(x + lean * 0.5, (0.56 + top) / 2), (x + lean * 0.5 + 0.08, (0.56 + top) / 2 + 0.04), (x + lean * 0.5, (0.56 + top) / 2 + 0.06)], shade(col, 0.85))
        for x, y in ((0.30, 0.86), (0.48, 0.88), (0.66, 0.86)):
            c.line([(x, y), (x - 0.04, y + 0.06)], hexc("#c9b48a"), 0.015)  # roots
    return draw


def _tuft(c, x, h, stem, flower=None, lean=0.0):
    """One stalk of a plant: a slanted line from the ground, an optional flower head."""
    top = (x + lean, 0.86 - h)
    c.line([(x, 0.88), (x + lean * 0.4, 0.86 - h * 0.5), top], stem, 0.035)
    if flower:
        c.circle(top[0], top[1], 0.045, flower)
        c.circle(top[0] - 0.012, top[1] - 0.012, 0.018, shade(flower, 1.4))


def flax_plants(rows=1, flowers=FLAX_FLOWER, stem=FLAX_STEM, soil="#5a4030", glow=None):
    """Flax: tall thin stalks with blue flowers. rows=2 is a field (a second, darker row behind). glow: a halo (Starbloom)."""
    stem = hexc(stem)

    def draw(c):
        c.ellipse(0.06, 0.82, 0.94, 0.96, (0, 0, 0, 70))
        if glow:
            g = hexc(glow)
            c.ellipse(0.02, 0.10, 0.98, 0.80, (g[0], g[1], g[2], 60))
        c.ellipse(0.10, 0.82, 0.90, 0.94, hexc(soil))  # soil
        for r in range(rows - 1, -1, -1):
            back = r == 1
            for i in range(7 if back else 6):
                x = 0.16 + i * (0.12 if back else 0.13) + (0.05 if back else 0)
                h = (0.48 if back else 0.58) + ((i * 37) % 5) * 0.04
                _tuft(c, x, h, shade(stem, 0.75 if back else 0.9 + (i % 2) * 0.2),
                      shade(hexc(flowers), 0.8 if back else 1.0), lean=((i % 3) - 1) * 0.04)
    return draw


def bush(berry, leaf="#4a7d34", feathers=False, flowers=None):
    """A round shrub. berry: fruit dots; feathers: a little nest and feathers caught in a hedge."""
    leaf = hexc(leaf)

    def draw(c):
        c.ellipse(0.06, 0.80, 0.94, 0.96, (0, 0, 0, 70))
        for x, y, r, f in ((0.30, 0.62, 0.24, 0.75), (0.70, 0.62, 0.24, 0.75), (0.50, 0.46, 0.30, 0.9), (0.30, 0.50, 0.20, 1.0),
                           (0.66, 0.44, 0.20, 1.05)):
            c.circle(x, y, r, shade(leaf, f))
        c.ellipse(0.12, 0.66, 0.88, 0.88, shade(leaf, 0.65))
        for x, y in ((0.36, 0.34), (0.58, 0.30), (0.26, 0.52), (0.74, 0.50)):
            c.circle(x, y, 0.04, shade(leaf, 1.35))  # highlights
        if berry:
            b = hexc(berry)
            for x, y in ((0.30, 0.48), (0.46, 0.60), (0.62, 0.40), (0.72, 0.62), (0.40, 0.36), (0.54, 0.72), (0.22, 0.66)):
                c.circle(x, y, 0.045, shade(b, 0.7))
                c.circle(x - 0.01, y - 0.01, 0.035, b)
        if feathers:
            nest = hexc("#8a6237")
            c.ellipse(0.38, 0.30, 0.66, 0.44, shade(nest, 0.7))
            c.ellipse(0.40, 0.28, 0.64, 0.38, nest)
            c.ellipse(0.46, 0.26, 0.52, 0.32, hexc("#bfe0e8"))
            for x, y, a in ((0.22, 0.58, 1), (0.76, 0.56, -1)):
                c.poly([(x, y), (x + 0.10 * a, y - 0.12), (x + 0.12 * a, y - 0.08)], hexc("#efe8da"))
                c.line([(x, y + 0.02), (x + 0.11 * a, y - 0.10)], hexc("#9c8f78"), 0.015)
    return draw


def mushroom_ring(cap="#9a5a32", moss="#4f7a3a", glow=None):
    """A ring of mushrooms on a mossy patch. glow: bright spots and a soft halo (Glowcap Hollow)."""
    moss, cap, stalk = hexc(moss), hexc(cap), hexc("#ece2c8")

    def draw(c):
        c.ellipse(0.04, 0.62, 0.96, 0.96, shade(moss, 0.7))
        c.ellipse(0.06, 0.62, 0.94, 0.92, moss)
        c.ellipse(0.24, 0.68, 0.76, 0.84, shade(moss, 1.2))
        if glow:
            g = hexc(glow)
            c.ellipse(0.04, 0.34, 0.96, 0.90, (g[0], g[1], g[2], 60))
        for x, y, s in ((0.20, 0.70, 0.8), (0.80, 0.72, 0.85), (0.36, 0.60, 0.7), (0.64, 0.60, 0.75), (0.50, 0.80, 1.15),
                        (0.28, 0.84, 0.9), (0.72, 0.86, 0.9)):
            w, h = 0.11 * s, 0.14 * s
            c.rect(x - w * 0.35, y - h, x + w * 0.35, y, stalk)
            c.ellipse(x - w, y - h * 1.7, x + w, y - h * 0.7, shade(cap, 0.75))
            c.ellipse(x - w, y - h * 1.8, x + w, y - h * 0.9, cap)
            c.circle(x - w * 0.4, y - h * 1.5, 0.018, hexc(glow) if glow else shade(cap, 1.6))
    return draw


def icon_forage():
    """Foraging: a woven basket with a leaf, berries and a flax flower."""
    wicker = hexc("#b0824a")

    def draw(c):
        c.line([(0.20, 0.50), (0.30, 0.18), (0.50, 0.10), (0.70, 0.18), (0.80, 0.50)], shade(wicker, 0.7), 0.05)  # handle
        c.poly([(0.30, 0.44), (0.40, 0.26), (0.56, 0.32)], hexc("#5f9a43"))  # leaf
        c.circle(0.56, 0.40, 0.07, hexc("#c2384a"))
        c.circle(0.68, 0.42, 0.06, hexc("#8a2f5a"))
        c.circle(0.44, 0.42, 0.05, hexc(FLAX_FLOWER))
        c.poly([(0.10, 0.46), (0.90, 0.46), (0.78, 0.90), (0.22, 0.90)], wicker)
        c.poly([(0.10, 0.46), (0.90, 0.46), (0.88, 0.54), (0.12, 0.54)], shade(wicker, 1.25))
        for k in range(3):
            y = 0.62 + k * 0.09
            c.line([(0.16 + k * 0.02, y), (0.84 - k * 0.02, y)], shade(wicker, 0.7), 0.02)
        for x in (0.34, 0.50, 0.66):
            c.line([(x, 0.56), (x, 0.88)], shade(wicker, 0.8), 0.015)
    return draw


def tool_sickle(metal):
    """A crescent blade on a short wooden grip (the Foraging shop tools)."""
    m = hexc(metal)

    def arc(cx, cy, r, a0, a1, n=10):
        return [(cx + math.cos(math.radians(a0 + (a1 - a0) * k / n)) * r, cy + math.sin(math.radians(a0 + (a1 - a0) * k / n)) * r)
                for k in range(n + 1)]

    def draw(c):
        c.line([(0.14, 0.90), (0.36, 0.64)], hexc("#7a5130"), 0.10)  # grip
        c.line([(0.16, 0.86), (0.34, 0.66)], shade(hexc("#7a5130"), 1.3), 0.02)
        c.circle(0.36, 0.64, 0.05, shade(m, 0.7))  # ferrule
        outer = arc(0.56, 0.44, 0.34, 140, 380)
        inner = arc(0.62, 0.40, 0.22, 380, 160)
        c.poly(outer + inner, shade(m, 0.7))
        c.poly(arc(0.56, 0.44, 0.31, 145, 375) + arc(0.62, 0.40, 0.24, 375, 160), m)
        c.line(arc(0.60, 0.41, 0.25, 200, 330, 6), shade(m, 1.5), 0.02)  # edge glint
    return draw


def pet_hedgehog():
    spines, face = hexc("#6a5038"), hexc("#e0c49a")

    def draw(c):
        c.ellipse(0.24, 0.40, 0.94, 0.90, shade(spines, 0.7))
        for k in range(9):  # spikes
            a = math.radians(200 + k * 17)
            x, y = 0.60 + math.cos(a) * 0.36, 0.66 + math.sin(a) * 0.30
            c.poly([(x, y), (0.60 + math.cos(a - 0.15) * 0.26, 0.66 + math.sin(a - 0.15) * 0.22),
                    (0.60 + math.cos(a + 0.15) * 0.26, 0.66 + math.sin(a + 0.15) * 0.22)], spines)
        c.ellipse(0.30, 0.44, 0.90, 0.88, spines)
        for x, y in ((0.50, 0.54), (0.66, 0.50), (0.78, 0.62), (0.58, 0.68)):
            c.circle(x, y, 0.02, shade(spines, 1.6))
        c.ellipse(0.08, 0.52, 0.44, 0.86, face)  # face
        c.poly([(0.10, 0.70), (0.02, 0.74), (0.12, 0.78)], face)  # snout
        c.circle(0.03, 0.74, 0.025, (30, 20, 14, 255))
        c.circle(0.30, 0.54, 0.05, shade(face, 0.8))  # ear
        _eye(c, 0.22, 0.66, 0.03)
        c.circle(0.56, 0.36, 0.07, hexc("#c2384a"))  # a berry stuck on its spines
        c.circle(0.54, 0.34, 0.02, hexc("#f2a0a8"))
        for x in (0.30, 0.42, 0.70, 0.80):
            c.ellipse(x, 0.84, x + 0.08, 0.92, shade(face, 0.7))
    return draw


# ---------------------------------------------------------------- quests (The Lantern in the Reeds)

def _lantern(c, x0, y0, x1, y1, metal, flame, glass=None, glyphs=None, gems=None):
    """A hanging lantern in the box x0..x1, y0..y1: ring, cap, glass with a flame, base."""
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    c.ellipse(cx - w * 0.14, y0, cx + w * 0.14, y0 + h * 0.14, (0, 0, 0, 0))
    c.line([(cx - w * 0.12, y0 + h * 0.12), (cx, y0), (cx + w * 0.12, y0 + h * 0.12)], metal, w * 0.07)
    c.poly([(x0 + w * 0.18, y0 + h * 0.26), (cx, y0 + h * 0.10), (x1 - w * 0.18, y0 + h * 0.26)], metal)  # cap
    glass = glass or shade(flame, 0.55)
    c.rect(x0 + w * 0.22, y0 + h * 0.26, x1 - w * 0.22, y0 + h * 0.82, glass)
    c.ellipse(cx - w * 0.16, y0 + h * 0.36, cx + w * 0.16, y0 + h * 0.76, shade(flame, 0.85))
    c.ellipse(cx - w * 0.08, y0 + h * 0.46, cx + w * 0.08, y0 + h * 0.72, flame)
    c.circle(cx, y0 + h * 0.62, w * 0.04, shade(flame, 1.6))
    for x in (x0 + w * 0.22, x1 - w * 0.26):  # bars
        c.rect(x, y0 + h * 0.26, x + w * 0.05, y0 + h * 0.82, metal)
    if glyphs:
        for gx, gy in ((0.32, 0.36), (0.66, 0.44), (0.34, 0.66)):
            c.rect(x0 + w * gx, y0 + h * gy, x0 + w * (gx + 0.06), y0 + h * (gy + 0.05), glyphs)
    if gems:
        c.circle(x0 + w * 0.22, y0 + h * 0.54, w * 0.07, gems)
        c.circle(x1 - w * 0.22, y0 + h * 0.54, w * 0.07, gems)
    c.rect(x0 + w * 0.16, y0 + h * 0.82, x1 - w * 0.16, y0 + h * 0.94, shade(metal, 0.8))


def icon_quest():
    """Questing: a rolled quest scroll with a red wax seal and a ribbon."""
    paper, seal = hexc("#e9d6a8"), hexc("#b8382e")

    def draw(c):
        c.rect(0.18, 0.20, 0.82, 0.80, paper)
        c.rect(0.50, 0.20, 0.82, 0.80, shade(paper, 0.9))
        c.ellipse(0.10, 0.14, 0.26, 0.30, shade(paper, 0.8))  # rolled ends
        c.ellipse(0.74, 0.70, 0.90, 0.86, shade(paper, 0.8))
        for y in (0.32, 0.42, 0.52):
            c.line([(0.28, y), (0.70, y)], hexc("#8a7050"), 0.025)
        c.line([(0.52, 0.66), (0.44, 0.92)], hexc("#c8a040"), 0.05)  # ribbon
        c.line([(0.60, 0.66), (0.66, 0.92)], hexc("#c8a040"), 0.05)
        c.circle(0.56, 0.64, 0.11, seal)
        c.circle(0.56, 0.64, 0.06, shade(seal, 1.35))
    return draw


def pet_wisp():
    """Wisp the Marsh-light: a small green flame with eyes, trailing sparks."""
    glow = hexc("#9fe870")

    def draw(c):
        c.ellipse(0.30, 0.86, 0.70, 0.94, (0, 0, 0, 50))
        c.poly([(0.50, 0.10), (0.70, 0.44), (0.74, 0.62), (0.62, 0.80), (0.38, 0.80), (0.26, 0.62), (0.30, 0.44)], shade(glow, 0.7))
        c.poly([(0.50, 0.22), (0.64, 0.48), (0.66, 0.62), (0.58, 0.74), (0.42, 0.74), (0.34, 0.62), (0.36, 0.48)], glow)
        c.ellipse(0.40, 0.52, 0.60, 0.72, shade(glow, 1.5))
        _eye(c, 0.44, 0.58, 0.03)
        _eye(c, 0.56, 0.58, 0.03)
        for x, y in ((0.18, 0.34), (0.82, 0.28), (0.86, 0.60), (0.14, 0.66)):
            c.circle(x, y, 0.025, shade(glow, 1.3))
    return draw


def lamplighter_lantern():
    def draw(c):
        c.line([(0.50, 0.02), (0.50, 0.14)], hexc("#3a3a42"), 0.05)
        _lantern(c, 0.18, 0.10, 0.82, 0.96, hexc("#4a4f5a"), hexc("#9fe870"), glyphs=hexc("#e8fff0"))
    return draw


def ferry_landing():
    """Fishing spot by a wooden jetty with a mooring post."""
    base = fish_spot("#2f7a8a", "#4fb0c8")
    wood = hexc("#7a5130")

    def draw(c):
        base(c)
        c.rect(0.02, 0.62, 0.40, 0.74, wood)  # jetty planks
        c.rect(0.02, 0.70, 0.40, 0.74, shade(wood, 0.7))
        for x in (0.10, 0.22, 0.34):
            c.line([(x, 0.62), (x, 0.74)], shade(wood, 0.6), 0.015)
        c.rect(0.32, 0.46, 0.40, 0.90, shade(wood, 0.85))  # post
        c.line([(0.40, 0.52), (0.56, 0.60)], hexc("#c8b080"), 0.02)  # rope
    return draw


def reeds_wade():
    """Quest node: tall reeds standing in dark marsh water, a green light bobbing among them."""
    water, reed = hexc("#2a3a3a"), hexc("#7a8a4a")

    def draw(c):
        c.ellipse(0.04, 0.62, 0.96, 0.96, water)
        c.ellipse(0.16, 0.70, 0.84, 0.88, shade(water, 1.2))
        for k, x in enumerate((0.14, 0.24, 0.36, 0.62, 0.74, 0.86)):
            top = 0.10 + (k % 3) * 0.08
            c.line([(x, 0.84), (x + 0.02, top)], reed if k % 2 else shade(reed, 0.8), 0.035)
            c.ellipse(x - 0.02, top, x + 0.05, top + 0.16, hexc("#6a4a2a"))
        c.circle(0.50, 0.40, 0.07, hexc("#9fe870"))
        c.circle(0.50, 0.40, 0.03, shade(hexc("#9fe870"), 1.6))
    return draw


def lantern_glyphs():
    """Quest node: Tobin's cold lantern with glyphs glowing on the glass."""
    def draw(c):
        _lantern(c, 0.16, 0.06, 0.84, 0.96, hexc("#6a5a48"), hexc("#d8c89a"), glass=hexc("#3a4a4a"), glyphs=hexc("#7fe3e0"))
    return draw


def lantern_warded():
    """Quest node: the warded lantern, burning blue with a sapphire either side."""
    def draw(c):
        _lantern(c, 0.16, 0.06, 0.84, 0.96, hexc("#6a5a48"), hexc("#6aa8f0"), gems=hexc("#3a6ad8"))
    return draw


def drowned_lighthouse():
    """Quest node: a lighthouse half under the water, a green lamp in its top."""
    stone, water = hexc("#8a8478"), hexc("#2f4a5a")

    def draw(c):
        c.poly([(0.36, 0.86), (0.42, 0.22), (0.58, 0.22), (0.64, 0.86)], stone)
        c.poly([(0.50, 0.22), (0.58, 0.22), (0.64, 0.86), (0.50, 0.86)], shade(stone, 0.8))
        c.rect(0.39, 0.44, 0.61, 0.50, hexc("#a8413a"))
        c.rect(0.40, 0.12, 0.60, 0.22, hexc("#3a3a42"))
        c.rect(0.44, 0.14, 0.56, 0.21, hexc("#9fe870"))
        c.poly([(0.38, 0.12), (0.50, 0.04), (0.62, 0.12)], hexc("#3a3a42"))
        c.rect(0.47, 0.58, 0.53, 0.66, (20, 14, 10, 255))  # window
        c.ellipse(0.04, 0.70, 0.96, 0.98, water)
        c.ellipse(0.20, 0.76, 0.80, 0.90, shade(water, 1.25))
    return draw


def drowned_lamplighter():
    """Quest boss: a gaunt drowned figure in a dripping coat, holding a lantern full of green lights on a hooked pole."""
    coat, skin, glow = hexc("#2f4a48"), hexc("#a8c4b0"), hexc("#9fe870")

    def draw(c):
        c.ellipse(0.18, 0.88, 0.82, 0.97, (0, 0, 0, 60))
        c.poly([(0.30, 0.34), (0.58, 0.34), (0.66, 0.90), (0.22, 0.90)], coat)
        c.poly([(0.44, 0.34), (0.58, 0.34), (0.66, 0.90), (0.44, 0.90)], shade(coat, 0.75))
        for x in (0.26, 0.38, 0.52, 0.62):  # dripping hem
            c.rect(x, 0.88, x + 0.03, 0.95, shade(coat, 0.6))
        c.circle(0.44, 0.24, 0.11, skin)
        c.poly([(0.30, 0.20), (0.44, 0.06), (0.58, 0.20)], shade(coat, 0.9))  # hat
        c.rect(0.28, 0.18, 0.60, 0.22, shade(coat, 0.6))
        c.circle(0.40, 0.25, 0.022, glow)
        c.circle(0.48, 0.25, 0.022, glow)
        c.line([(0.34, 0.30), (0.40, 0.33)], hexc("#5a7a6a"), 0.02)  # weed
        c.line([(0.62, 0.92), (0.76, 0.08)], hexc("#5a4030"), 0.04)  # pole
        c.line([(0.76, 0.08), (0.86, 0.10), (0.86, 0.18)], hexc("#3a3a42"), 0.025)
        c.line([(0.56, 0.46), (0.68, 0.44)], skin, 0.05)  # arm to the pole
        _lantern(c, 0.74, 0.16, 0.98, 0.46, hexc("#3a3a42"), glow, glyphs=hexc("#e8fff0"))
    return draw


def quest_lantern_reeds():
    """Quest icon: a lantern hanging among reeds."""
    reed = hexc("#7a8a4a")

    def draw(c):
        for k, x in enumerate((0.10, 0.20, 0.80, 0.90)):
            c.line([(x, 0.96), (x + 0.02, 0.14 + (k % 2) * 0.10)], reed, 0.04)
            c.ellipse(x - 0.02, 0.14 + (k % 2) * 0.10, x + 0.05, 0.30 + (k % 2) * 0.10, hexc("#6a4a2a"))
        _lantern(c, 0.24, 0.04, 0.76, 0.92, hexc("#6a5a48"), hexc("#9fe870"))
    return draw


# ---------------------------------------------------------------- quests (The Hen Thief)

def _footprints(c, pts, mud):
    for x, y in pts:
        c.ellipse(x, y, x + 0.07, y + 0.10, mud)
        c.circle(x + 0.035, y - 0.02, 0.018, mud)


def quest_hen_thief():
    """Quest icon: a hen looking back at a trail of small muddy footprints."""
    hen = chicken()

    def draw(c):
        _footprints(c, [(0.62, 0.84), (0.76, 0.72), (0.66, 0.58), (0.82, 0.46)], hexc("#6b4a2a"))
        hen(c)
    return draw


def follow_feathers():
    """Quest node: a hedge gap with a trail of feathers leading through it."""
    leaf, body = hexc("#3f6b3a"), hexc("#efe8da")

    def draw(c):
        c.ellipse(0.00, 0.20, 0.42, 0.80, leaf)
        c.ellipse(0.58, 0.20, 1.00, 0.80, leaf)
        c.ellipse(0.04, 0.26, 0.34, 0.60, shade(leaf, 1.25))
        c.ellipse(0.64, 0.26, 0.94, 0.60, shade(leaf, 1.25))
        c.ellipse(0.02, 0.78, 0.98, 0.98, hexc("#6b5a3c"))  # path
        for x, y, a in ((0.16, 0.86, 0.10), (0.40, 0.80, -0.08), (0.62, 0.72, 0.08), (0.50, 0.52, -0.06)):
            c.poly([(x, y), (x + 0.10, y - 0.06 + a), (x + 0.14, y - 0.02 + a), (x + 0.04, y + 0.03)], body)
            c.line([(x, y + 0.01), (x + 0.14, y - 0.03 + a)], hexc("#9c8f78"), 0.015)
    return draw


def hen_coop():
    """Quest node: a wooden hen coop with straw, a dish of shrimp bait in front."""
    wood, roof, straw = hexc("#8a5a32"), hexc("#a8413a"), hexc("#e0c060")

    def draw(c):
        c.ellipse(0.06, 0.86, 0.94, 0.97, (0, 0, 0, 60))
        c.rect(0.16, 0.38, 0.84, 0.88, wood)
        c.rect(0.50, 0.38, 0.84, 0.88, shade(wood, 0.8))
        for y in (0.50, 0.62, 0.74):
            c.line([(0.16, y), (0.84, y)], shade(wood, 0.6), 0.015)
        c.poly([(0.08, 0.40), (0.50, 0.10), (0.92, 0.40)], roof)
        c.poly([(0.50, 0.10), (0.92, 0.40), (0.50, 0.40)], shade(roof, 0.8))
        c.rect(0.38, 0.58, 0.58, 0.88, (30, 20, 12, 255))  # door
        c.ellipse(0.36, 0.80, 0.62, 0.90, straw)
        c.ellipse(0.66, 0.84, 0.96, 0.94, hexc("#8a8a90"))  # dish
        for x in (0.72, 0.80, 0.88):
            c.circle(x, 0.86, 0.03, hexc("#f08a6a"))  # shrimp
    return draw


def henhouse():
    """Odda's henhouse: the coop with straw spilling out and feathers in it."""
    wood, roof, straw = hexc("#8a5a32"), hexc("#d8a040"), hexc("#e0c060")

    def draw(c):
        c.ellipse(0.06, 0.86, 0.94, 0.97, (0, 0, 0, 60))
        c.rect(0.16, 0.38, 0.84, 0.88, wood)
        c.rect(0.50, 0.38, 0.84, 0.88, shade(wood, 0.8))
        c.poly([(0.08, 0.40), (0.50, 0.10), (0.92, 0.40)], roof)
        c.poly([(0.50, 0.10), (0.92, 0.40), (0.50, 0.40)], shade(roof, 0.8))
        c.rect(0.38, 0.58, 0.58, 0.88, (30, 20, 12, 255))
        c.ellipse(0.04, 0.80, 0.70, 0.94, straw)
        c.circle(0.48, 0.70, 0.07, hexc("#efe9de"))  # a hen in the doorway
        c.poly([(0.45, 0.62), (0.48, 0.60), (0.51, 0.62)], hexc("#d23b30"))
        for x, y in ((0.10, 0.84), (0.24, 0.82), (0.58, 0.86)):
            c.line([(x, y), (x + 0.08, y - 0.04)], hexc("#efe8da"), 0.03)
    return draw


def grubb():
    """Quest boss: a knee-high goblin with a sack of stolen hens over his shoulder."""
    skin, cloth, sack = hexc("#7aae48"), hexc("#6a4a2a"), hexc("#c8a878")

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 70))
        c.ellipse(0.50, 0.24, 0.96, 0.74, sack)  # sack behind
        c.ellipse(0.62, 0.30, 0.90, 0.62, shade(sack, 1.12))
        c.line([(0.66, 0.24), (0.58, 0.18)], hexc("#efe8da"), 0.04)  # feather poking out
        c.rect(0.36, 0.82, 0.44, 0.92, shade(skin, 0.7))
        c.rect(0.52, 0.82, 0.60, 0.92, shade(skin, 0.7))
        c.poly([(0.28, 0.86), (0.34, 0.60), (0.62, 0.60), (0.68, 0.86)], cloth)
        c.poly([(0.20, 0.38), (0.06, 0.28), (0.24, 0.48)], skin)  # ears
        c.poly([(0.70, 0.38), (0.84, 0.28), (0.66, 0.48)], skin)
        c.circle(0.46, 0.46, 0.20, skin)  # head
        c.circle(0.39, 0.44, 0.05, hexc("#f2d23c"))
        c.circle(0.54, 0.44, 0.05, hexc("#f2d23c"))
        c.circle(0.40, 0.45, 0.022, (20, 14, 10, 255))
        c.circle(0.53, 0.45, 0.022, (20, 14, 10, 255))
        c.line([(0.38, 0.56), (0.54, 0.56)], shade(skin, 0.45), 0.02)
        c.poly([(0.44, 0.56), (0.46, 0.60), (0.48, 0.56)], hexc("#f0ead8"))  # the lucky tooth
        c.line([(0.62, 0.66), (0.70, 0.40)], skin, 0.05)  # arm holding the sack
    return draw


def grubbs_tooth():
    """Grubb's Lucky Tooth: one tooth on a leather cord."""
    cord, tooth = hexc("#7a5130"), hexc("#f0ead8")

    def draw(c):
        c.line([(0.20, 0.12), (0.30, 0.42), (0.50, 0.56), (0.70, 0.42), (0.80, 0.12)], cord, 0.04)
        c.poly([(0.40, 0.54), (0.60, 0.54), (0.56, 0.78), (0.50, 0.92), (0.44, 0.78)], tooth)
        c.poly([(0.50, 0.54), (0.60, 0.54), (0.56, 0.78), (0.50, 0.92)], shade(tooth, 0.82))
        c.circle(0.50, 0.54, 0.04, shade(cord, 0.8))
    return draw


def portrait(skin, hair, cloth, scarf=None, cap=None, hat=None, glow=None, beard=False):
    """Quest NPC portrait: head and shoulders facing the viewer."""
    skin, hair, cloth = hexc(skin), hexc(hair), hexc(cloth)

    def draw(c):
        c.poly([(0.10, 1.00), (0.18, 0.72), (0.82, 0.72), (0.90, 1.00)], cloth)
        c.poly([(0.50, 0.72), (0.82, 0.72), (0.90, 1.00), (0.50, 1.00)], shade(cloth, 0.8))
        c.rect(0.42, 0.60, 0.58, 0.74, shade(skin, 0.85))  # neck
        if scarf:
            c.ellipse(0.20, 0.14, 0.80, 0.70, hexc(scarf))  # headscarf behind the face
        else:
            c.ellipse(0.24, 0.14, 0.76, 0.58, hair)
        c.ellipse(0.30, 0.22, 0.70, 0.66, skin)
        c.ellipse(0.50, 0.22, 0.70, 0.66, shade(skin, 0.9))
        if scarf:
            c.poly([(0.28, 0.32), (0.34, 0.16), (0.66, 0.16), (0.72, 0.32)], hexc(scarf))
            c.rect(0.30, 0.26, 0.70, 0.30, shade(hexc(scarf), 0.75))
        else:
            c.poly([(0.28, 0.36), (0.34, 0.18), (0.66, 0.18), (0.72, 0.36)], hair)
        if cap:
            c.poly([(0.26, 0.26), (0.32, 0.10), (0.68, 0.10), (0.74, 0.26)], hexc(cap))
            c.rect(0.22, 0.24, 0.62, 0.30, shade(hexc(cap), 0.75))
        if hat:
            c.rect(0.18, 0.18, 0.82, 0.24, hexc(hat))
            c.poly([(0.30, 0.20), (0.36, 0.02), (0.64, 0.02), (0.70, 0.20)], hexc(hat))
        eye = hexc(glow) if glow else (20, 14, 10, 255)
        c.circle(0.42, 0.42, 0.03, eye)
        c.circle(0.58, 0.42, 0.03, eye)
        c.line([(0.44, 0.54), (0.56, 0.54)], shade(skin, 0.6), 0.02)
        if beard:
            c.poly([(0.34, 0.52), (0.66, 0.52), (0.60, 0.68), (0.50, 0.72), (0.40, 0.68)], hair)
    return draw


# ---------------------------------------------------------------- style armour: Ranged leather, Magic robes

# Leather tiers (ContentDb.LeatherTiers): hide colour, stitching/trim colour
LEATHER = {"leather": ("#9a6a3c", "#e6dcc4"), "hardleather": ("#5a3520", "#a8b0b8"), "trollhide": ("#6a7a52", "#3a3226"),
           "wyvernhide": ("#3f7a62", "#c9b26a"), "drakehide": ("#9a3a2a", "#f0c04a")}
HIDES = {"hide_leather": "leather", "hide_hard": "hardleather", "hide_troll": "trollhide", "hide_wyvern": "wyvernhide", "hide_drake": "drakehide"}
# Robe tiers (ContentDb.RobeTiers): cloth colour, the tier's glyph for the trim
ROBES = {"apprentice": ("#5a6aa8", "air"), "adept": ("#a83a3a", "fire"), "mystic": ("#3a4a8a", "storm"),
         "arcane": ("#4a2a5a", "magma"), "void": ("#22182e", "void")}


def hide(col, trim):
    """A stretched-out pelt: four legs and a scruffy edge."""
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.poly([(0.20, 0.20), (0.36, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76),
                (0.50, 0.86), (0.34, 0.76), (0.14, 0.82), (0.22, 0.62), (0.26, 0.40)], h)
        c.poly([(0.50, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76), (0.50, 0.86)], shade(h, 0.8))
        c.ellipse(0.34, 0.36, 0.66, 0.70, shade(h, 1.15))
        c.line([(0.50, 0.30), (0.50, 0.80)], shade(h, 0.65), 0.025)  # spine
        for x, y in ((0.40, 0.44), (0.58, 0.56), (0.44, 0.64)):
            c.circle(x, y, 0.025, shade(t, 0.9))  # markings
    return draw


def leather_coif(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.ellipse(0.20, 0.16, 0.80, 0.76, h)  # hood
        c.rect(0.20, 0.46, 0.80, 0.86, h)
        c.ellipse(0.50, 0.16, 0.80, 0.76, shade(h, 0.8))
        c.rect(0.50, 0.46, 0.80, 0.86, shade(h, 0.8))
        c.ellipse(0.32, 0.38, 0.68, 0.80, (28, 22, 18, 255))  # face opening
        c.ellipse(0.36, 0.42, 0.64, 0.78, hexc("#e0b08a"))
        c.ellipse(0.50, 0.42, 0.64, 0.78, hexc("#c89470"))
        c.line([(0.32, 0.30), (0.50, 0.22), (0.68, 0.30)], t, 0.03)  # stitched seam
        c.ellipse(0.28, 0.22, 0.40, 0.32, shade(h, 1.35))
    return draw


def leather_body(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.poly([(0.14, 0.24), (0.32, 0.16), (0.68, 0.16), (0.86, 0.24), (0.80, 0.48), (0.72, 0.44),
                (0.70, 0.88), (0.30, 0.88), (0.28, 0.44), (0.20, 0.48)], h)
        c.poly([(0.50, 0.16), (0.68, 0.16), (0.86, 0.24), (0.80, 0.48), (0.72, 0.44), (0.70, 0.88), (0.50, 0.88)], shade(h, 0.8))
        c.poly([(0.40, 0.16), (0.50, 0.30), (0.60, 0.16)], (28, 22, 18, 255))  # neck
        for y in (0.40, 0.52, 0.64, 0.76):
            c.line([(0.44, y), (0.56, y + 0.03)], t, 0.02)  # laces
        c.rect(0.30, 0.66, 0.70, 0.72, shade(h, 0.6))  # belt
        c.rect(0.46, 0.65, 0.54, 0.73, t)
        c.ellipse(0.32, 0.26, 0.42, 0.36, shade(h, 1.3))
    return draw


def leather_chaps(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.rect(0.24, 0.14, 0.76, 0.26, shade(h, 0.7))  # belt
        c.rect(0.46, 0.15, 0.54, 0.25, t)
        c.poly([(0.24, 0.24), (0.48, 0.24), (0.46, 0.90), (0.24, 0.90)], h)
        c.poly([(0.52, 0.24), (0.76, 0.24), (0.76, 0.90), (0.54, 0.90)], shade(h, 0.8))
        for x in (0.27, 0.73):
            c.line([(x, 0.32), (x, 0.84)], t, 0.02)  # side stitching
        c.ellipse(0.30, 0.34, 0.40, 0.46, shade(h, 1.3))
    return draw


def robe_hat(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.ellipse(0.08, 0.70, 0.92, 0.88, shade(cl, 0.7))  # brim
        c.ellipse(0.08, 0.66, 0.92, 0.82, cl)
        c.poly([(0.30, 0.74), (0.44, 0.30), (0.64, 0.10), (0.58, 0.34), (0.70, 0.74)], cl)  # cone, tip bent over
        c.poly([(0.50, 0.74), (0.54, 0.30), (0.64, 0.10), (0.58, 0.34), (0.70, 0.74)], shade(cl, 0.78))
        c.rect(0.31, 0.62, 0.69, 0.68, g)  # band in the glyph's colour
        c.circle(0.50, 0.50, 0.05, shade(g, 1.2))
    return draw


def robe_top(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.poly([(0.10, 0.30), (0.32, 0.14), (0.68, 0.14), (0.90, 0.30), (0.86, 0.60), (0.74, 0.56),
                (0.76, 0.90), (0.24, 0.90), (0.26, 0.56), (0.14, 0.60)], cl)
        c.poly([(0.50, 0.14), (0.68, 0.14), (0.90, 0.30), (0.86, 0.60), (0.74, 0.56), (0.76, 0.90), (0.50, 0.90)], shade(cl, 0.78))
        c.poly([(0.38, 0.14), (0.50, 0.34), (0.62, 0.14)], (28, 22, 18, 255))  # neck
        c.line([(0.38, 0.16), (0.50, 0.36), (0.62, 0.16)], g, 0.03)  # collar trim
        c.line([(0.50, 0.36), (0.50, 0.88)], g, 0.03)
        c.line([(0.12, 0.58), (0.26, 0.54)], g, 0.03)  # cuffs
        c.line([(0.74, 0.54), (0.88, 0.58)], g, 0.03)
        c.circle(0.38, 0.62, 0.045, shade(g, 1.2))  # rune mark
    return draw


def robe_bottom(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.rect(0.28, 0.14, 0.72, 0.24, shade(cl, 0.7))  # waist sash
        c.rect(0.28, 0.17, 0.72, 0.21, g)
        c.poly([(0.28, 0.22), (0.72, 0.22), (0.84, 0.88), (0.16, 0.88)], cl)  # skirt
        c.poly([(0.50, 0.22), (0.72, 0.22), (0.84, 0.88), (0.50, 0.88)], shade(cl, 0.78))
        c.line([(0.18, 0.84), (0.82, 0.84)], g, 0.04)  # hem
        for x in (0.36, 0.64):
            c.line([(x, 0.30), (x - 0.03 if x < 0.5 else x + 0.03, 0.80)], shade(cl, 0.62), 0.02)  # folds
    return draw


def thread():
    """A wooden spool wound with pale flax thread, a loose end hanging off."""
    wood, cord = hexc("#8a6237"), hexc("#e6dcc4")

    def draw(c):
        c.rect(0.26, 0.16, 0.74, 0.26, wood)  # top and bottom flanges
        c.rect(0.26, 0.74, 0.74, 0.84, shade(wood, 0.8))
        c.rect(0.32, 0.26, 0.68, 0.74, cord)
        c.rect(0.50, 0.26, 0.68, 0.74, shade(cord, 0.82))
        for y in (0.34, 0.44, 0.54, 0.64):
            c.line([(0.32, y), (0.68, y + 0.04)], shade(cord, 0.7), 0.015)
        c.line([(0.68, 0.60), (0.80, 0.72), (0.76, 0.90)], cord, 0.025)
    return draw


def cotton():
    """Three fluffy white bolls on a brown husk."""
    husk, fluff = hexc("#7a5130"), hexc("#f4f0e8")

    def draw(c):
        c.line([(0.50, 0.90), (0.50, 0.62)], hexc("#5f7a3a"), 0.05)
        c.poly([(0.30, 0.66), (0.50, 0.56), (0.70, 0.66), (0.50, 0.76)], husk)
        for x, y, r in ((0.34, 0.46, 0.17), (0.66, 0.46, 0.17), (0.50, 0.34, 0.19)):
            c.circle(x, y, r, shade(fluff, 0.85))
            c.circle(x - 0.02, y - 0.02, r - 0.03, fluff)
    return draw


def cloth():
    """A folded bolt of woven cotton cloth."""
    cl = hexc("#e8dcc0")

    def draw(c):
        c.poly([(0.14, 0.40), (0.62, 0.24), (0.86, 0.36), (0.38, 0.54)], shade(cl, 1.1))  # top fold
        c.poly([(0.14, 0.40), (0.38, 0.54), (0.38, 0.80), (0.14, 0.66)], shade(cl, 0.9))
        c.poly([(0.38, 0.54), (0.86, 0.36), (0.86, 0.62), (0.38, 0.80)], shade(cl, 0.75))
        for y in (0.60, 0.68):
            c.line([(0.40, y), (0.84, y - 0.16)], shade(cl, 0.6), 0.015)  # layers
        c.line([(0.30, 0.38), (0.70, 0.26)], hexc("#c9a678"), 0.02)  # weave
    return draw


# ---------------------------------------------------------------- sailing

def _hull(c, x0, x1, top, depth, col, trim):
    """A boat's hull seen from the side: raised bow on the left, a trim stripe under the rail."""
    c.poly([(x0 - 0.04, top - 0.05), (x1, top), (x1 - 0.07, top + depth), (x0 + 0.06, top + depth)], shade(col, 0.7))
    c.poly([(x0 - 0.03, top - 0.04), (x1 - 0.01, top + 0.005), (x1 - 0.07, top + depth - 0.02), (x0 + 0.06, top + depth - 0.02)], col)
    c.line([(x0 - 0.02, top - 0.02), (x1 - 0.02, top + 0.02)], trim, 0.03)


def _mast(c, x, top, h):
    c.line([(x, top), (x, top - h)], hexc("#5a3b1f"), 0.03)


def _lateen(c, x, top, h, w, cloth):
    """A triangular sail behind the mast, filled by the wind."""
    c.poly([(x + 0.02, top - h), (x + 0.02, top - 0.04), (x + w, top - 0.05)], cloth)
    c.poly([(x + 0.02, top - h), (x + 0.02, top - 0.04), (x + w * 0.35, top - 0.06)], shade(cloth, 0.82))


def _square(c, x, top, h, w, cloth):
    """A square sail on a yard, bellied forward."""
    y0, y1 = top - h, top - h * 0.25
    c.line([(x - w / 2 - 0.02, y0), (x + w / 2 + 0.02, y0)], hexc("#5a3b1f"), 0.025)
    c.poly([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2 + 0.03, (y0 + y1) / 2), (x + w / 2, y1), (x - w / 2, y1),
            (x - w / 2 + 0.03, (y0 + y1) / 2)], cloth)
    c.line([(x - w / 2 + 0.03, (y0 + y1) / 2), (x + w / 2 + 0.03, (y0 + y1) / 2)], shade(cloth, 0.82), 0.02)


def _water(c, water):
    w = hexc(water)
    c.ellipse(0.02, 0.70, 0.98, 0.98, shade(w, 0.7))
    c.ellipse(0.04, 0.70, 0.96, 0.95, w)
    for x, y in ((0.14, 0.80), (0.70, 0.86), (0.40, 0.90), (0.84, 0.78)):
        c.line([(x, y), (x + 0.08, y)], shade(w, 1.35), 0.02)


def boat(kind, hull="#7a5130", cloth="#efe8da", water="#2f6f9a", extra=None):
    """Sailing node (on water) or boat item (water=None).
    kind: ferry, fishing, merchant (other people's boats), skiff (yours), ship (a captain's).
    extra: island, reeds, rocks, storm: what's around it."""
    hull, cloth, trim = hexc(hull), hexc(cloth), hexc("#c9a13a")

    def draw(c):
        if extra == "storm":  # dark clouds and a lightning flash at the edge of the map
            c.ellipse(0.04, 0.04, 0.50, 0.22, hexc("#4a4a5a"))
            c.ellipse(0.40, 0.02, 0.96, 0.20, hexc("#3e3e4c"))
            c.poly([(0.80, 0.18), (0.74, 0.32), (0.80, 0.32), (0.74, 0.46)], hexc("#f3e27a"))
        if extra == "island":
            c.ellipse(0.62, 0.56, 0.98, 0.78, hexc("#d9c38a"))
            c.line([(0.80, 0.62), (0.84, 0.36)], hexc("#7a5130"), 0.03)
            for dx, dy in ((-0.10, 0.02), (0.08, 0.00), (0.00, -0.04)):
                c.poly([(0.84, 0.36), (0.84 + dx, 0.38 + dy), (0.84 + dx * 0.6, 0.42 + dy)], hexc("#4f8a3a"))
        if water:
            _water(c, water)
        if extra == "reeds":
            for x in (0.08, 0.12, 0.88, 0.92):
                c.line([(x, 0.86), (x + 0.02, 0.62)], hexc("#7a9a4a"), 0.02)
                c.ellipse(x - 0.005, 0.60, x + 0.035, 0.68, hexc("#7a5130"))
        if extra == "rocks":
            c.ellipse(0.74, 0.70, 0.96, 0.86, hexc("#6a6560"))
            c.ellipse(0.78, 0.70, 0.90, 0.78, hexc("#8a8580"))
        y = 0.76 if water else 0.70
        if kind == "ferry":  # a wide flat boat with a little cabin and a flag
            _hull(c, 0.16, 0.86, y, 0.12, hull, trim)
            c.rect(0.38, y - 0.18, 0.66, y - 0.01, hexc("#b8945a"))
            c.rect(0.36, y - 0.22, 0.68, y - 0.17, hexc("#8a3a2a"))
            c.rect(0.44, y - 0.13, 0.50, y - 0.07, hexc("#bfe0e8"))
            c.rect(0.55, y - 0.13, 0.61, y - 0.07, hexc("#bfe0e8"))
            c.line([(0.52, y - 0.22), (0.52, y - 0.36)], hexc("#5a3b1f"), 0.02)
            c.poly([(0.53, y - 0.36), (0.66, y - 0.33), (0.53, y - 0.30)], hexc("#c2384a"))
        elif kind == "fishing":  # one mast, a small sail and a net over the side
            _hull(c, 0.20, 0.82, y, 0.12, hull, trim)
            _mast(c, 0.46, y, 0.46)
            _lateen(c, 0.46, y, 0.44, 0.28, cloth)
            c.line([(0.24, y - 0.02), (0.16, y + 0.10)], hexc("#c9b88a"), 0.015)
            for k in range(3):
                c.line([(0.18 + k * 0.03, y + 0.02), (0.16 + k * 0.03, y + 0.10)], hexc("#c9b88a"), 0.01)
        elif kind == "merchant":  # two masts, square sails, crates on deck
            _hull(c, 0.10, 0.90, y, 0.14, hull, trim)
            for mx, h in ((0.33, 0.52), (0.67, 0.46)):
                _mast(c, mx, y, h)
                _square(c, mx, y, h - 0.02, 0.20, cloth)
            for cx in (0.20, 0.76):
                c.rect(cx, y - 0.08, cx + 0.07, y - 0.01, hexc("#a8784a"))
        elif kind == "skiff":  # your own: small, one triangular sail
            _hull(c, 0.26, 0.76, y, 0.10, hull, trim)
            _mast(c, 0.46, y, 0.44)
            _lateen(c, 0.46, y, 0.42, 0.26, cloth)
            c.poly([(0.47, y - 0.44), (0.58, y - 0.42), (0.47, y - 0.39)], hexc("#3f8fa8"))  # your pennant
        else:  # ship: three masts, a captain's flag
            _hull(c, 0.06, 0.94, y, 0.16, hull, trim)
            for k in range(4):
                c.circle(0.24 + k * 0.15, y + 0.05, 0.018, shade(hull, 0.5))  # ports
            for mx, h, w in ((0.22, 0.46, 0.14), (0.50, 0.60, 0.18), (0.78, 0.44, 0.14)):
                _mast(c, mx, y, h)
                _square(c, mx, y - 0.02, h - 0.06, w, cloth)
            c.poly([(0.51, y - 0.58), (0.64, y - 0.55), (0.51, y - 0.52)], hexc("#3f8fa8"))
    return draw


def workplace(kind):
    """Rank workplaces (ContentDb.Workplaces): what a practitioner claims to work for themselves."""
    wood, dark, light = hexc("#a8784a"), hexc("#6b4426"), hexc("#c9a06a")
    iron, ironl, bronze = hexc("#5a5e66"), hexc("#8a9098"), hexc("#b0763a")
    canvas, red = hexc("#e8dcc0"), hexc("#a83a2a")

    def draw(c):
        if kind == "logging_camp":  # a canvas tent, a log pile and an axe in a stump
            c.poly([(0.08, 0.72), (0.34, 0.24), (0.60, 0.72)], canvas)
            c.poly([(0.34, 0.24), (0.60, 0.72), (0.44, 0.72)], shade(canvas, 0.8))
            c.poly([(0.28, 0.72), (0.34, 0.50), (0.40, 0.72)], dark)
            for i, (x, y) in enumerate(((0.62, 0.80), (0.78, 0.80), (0.70, 0.68))):
                c.circle(x, y, 0.08, wood)
                c.circle(x, y, 0.045, light)
            c.rect(0.10, 0.78, 0.26, 0.90, wood)
            c.line([(0.18, 0.78), (0.24, 0.58)], dark, 0.04)
            c.poly([(0.22, 0.58), (0.32, 0.56), (0.30, 0.66)], ironl)
        elif kind == "mine_cart":  # an iron cart full of ore on rails
            c.line([(0.04, 0.88), (0.96, 0.88)], dark, 0.04)
            for x in (0.12, 0.32, 0.52, 0.72, 0.90):
                c.rect(x - 0.03, 0.86, x + 0.03, 0.92, wood)
            for x, y in ((0.30, 0.38), (0.46, 0.34), (0.62, 0.38), (0.40, 0.42), (0.56, 0.42)):
                c.circle(x, y, 0.08, hexc("#7a6a5a"))
                c.circle(x - 0.02, y - 0.02, 0.025, hexc("#c08a5a"))
            c.poly([(0.14, 0.42), (0.86, 0.42), (0.78, 0.76), (0.22, 0.76)], iron)
            c.rect(0.14, 0.42, 0.86, 0.48, ironl)
            for x in (0.32, 0.68):
                c.circle(x, 0.80, 0.08, hexc("#2e3036"))
                c.circle(x, 0.80, 0.03, ironl)
        elif kind == "rowboat":  # a small boat with two oars
            c.line([(0.10, 0.40), (0.42, 0.62)], wood, 0.035)
            c.line([(0.90, 0.40), (0.58, 0.62)], wood, 0.035)
            c.poly([(0.08, 0.58), (0.92, 0.58), (0.80, 0.78), (0.20, 0.78)], wood)
            c.rect(0.08, 0.56, 0.92, 0.61, hexc("#c9a13a"))
            c.rect(0.40, 0.60, 0.60, 0.64, dark)
            c.ellipse(0.04, 0.34, 0.16, 0.44, light)
            c.ellipse(0.84, 0.34, 0.96, 0.44, light)
        elif kind == "foragers_basket":  # a wicker basket with herbs and berries
            for x, col in ((0.30, "#4f8a3a"), (0.46, "#6aa84a"), (0.62, "#4f8a3a")):
                c.ellipse(x - 0.08, 0.24, x + 0.08, 0.50, hexc(col))
            for x, y in ((0.38, 0.44), (0.56, 0.42), (0.68, 0.46)):
                c.circle(x, y, 0.05, hexc("#b8324a"))
            c.line([(0.20, 0.50), (0.30, 0.16), (0.70, 0.16), (0.80, 0.50)], dark, 0.04)
            c.poly([(0.14, 0.48), (0.86, 0.48), (0.76, 0.88), (0.24, 0.88)], light)
            for y in (0.58, 0.68, 0.78):
                c.line([(0.18, y), (0.82, y)], wood, 0.02)
            for x in (0.32, 0.50, 0.68):
                c.line([(x, 0.50), (x, 0.86)], wood, 0.02)
        elif kind == "lockpicks":  # a leather roll with picks and a tension wrench
            c.rect(0.12, 0.54, 0.88, 0.84, hexc("#7a4a2a"))
            c.rect(0.12, 0.54, 0.88, 0.60, hexc("#9a6a3a"))
            for i, x in enumerate((0.28, 0.42, 0.56, 0.70)):
                c.line([(x, 0.58), (x + 0.02, 0.16 + i * 0.03)], bronze, 0.03)
                c.line([(x + 0.02, 0.16 + i * 0.03), (x + 0.07, 0.14 + i * 0.03)], bronze, 0.025)
                c.rect(x - 0.03, 0.62, x + 0.03, 0.78, dark)
            c.line([(0.18, 0.70), (0.84, 0.70)], hexc("#c9a13a"), 0.02)
        elif kind == "bellows":  # a pair of forge bellows
            c.poly([(0.20, 0.30), (0.72, 0.40), (0.72, 0.62), (0.20, 0.72)], hexc("#7a4a2a"))
            for k in range(3):
                x = 0.32 + k * 0.12
                c.line([(x, 0.30 + k * 0.03), (x, 0.70 - k * 0.03)], hexc("#5a3420"), 0.02)
            c.poly([(0.16, 0.26), (0.70, 0.36), (0.70, 0.40), (0.16, 0.32)], wood)
            c.poly([(0.16, 0.68), (0.70, 0.60), (0.70, 0.64), (0.16, 0.74)], wood)
            c.poly([(0.70, 0.44), (0.94, 0.48), (0.94, 0.54), (0.70, 0.58)], bronze)
            c.rect(0.04, 0.24, 0.20, 0.30, dark)
            c.rect(0.04, 0.70, 0.20, 0.76, dark)
        elif kind == "iron_stove":  # a squat iron stove with a fire and a chimney
            c.rect(0.66, 0.08, 0.78, 0.34, iron)
            c.rect(0.16, 0.30, 0.84, 0.82, iron)
            c.rect(0.12, 0.28, 0.88, 0.36, ironl)
            c.rect(0.26, 0.48, 0.74, 0.74, hexc("#2e3036"))
            c.ellipse(0.32, 0.56, 0.68, 0.76, hexc("#e0702a"))
            c.ellipse(0.40, 0.62, 0.60, 0.76, hexc("#f3c84a"))
            for x in (0.20, 0.80):
                c.rect(x - 0.03, 0.82, x + 0.03, 0.92, hexc("#2e3036"))
        elif kind == "tool_chest":  # a bronze-bound chest with tools on top
            c.line([(0.20, 0.30), (0.52, 0.18)], dark, 0.04)
            c.rect(0.48, 0.12, 0.60, 0.22, ironl)
            c.line([(0.60, 0.32), (0.84, 0.16)], wood, 0.04)
            c.rect(0.10, 0.34, 0.90, 0.84, wood)
            c.rect(0.10, 0.34, 0.90, 0.48, light)
            for x in (0.18, 0.82):
                c.rect(x - 0.03, 0.34, x + 0.03, 0.84, bronze)
            c.rect(0.10, 0.46, 0.90, 0.50, bronze)
            c.rect(0.44, 0.48, 0.56, 0.60, hexc("#c9a13a"))
        elif kind == "fletchers_bench":  # a low bench, a bundle of shafts, a pot of feathers and a finished arrow
            c.rect(0.08, 0.50, 0.92, 0.60, wood)
            c.rect(0.08, 0.50, 0.92, 0.53, light)
            for x in (0.14, 0.86):
                c.rect(x - 0.03, 0.60, x + 0.03, 0.90, dark)
            for k in range(5):
                c.line([(0.16 + k * 0.03, 0.48), (0.24 + k * 0.03, 0.14)], light, 0.025)
            c.rect(0.15, 0.36, 0.35, 0.40, red)
            c.rect(0.58, 0.32, 0.80, 0.50, iron)
            for x, col in ((0.62, canvas), (0.69, red), (0.76, canvas)):
                c.poly([(x, 0.34), (x - 0.04, 0.12), (x + 0.04, 0.14)], col)
            c.line([(0.30, 0.46), (0.86, 0.44)], dark, 0.025)
            c.poly([(0.92, 0.44), (0.84, 0.40), (0.84, 0.48)], ironl)
        elif kind == "scribes_desk":  # a slanted desk with a scroll, ink and a quill
            c.poly([(0.10, 0.36), (0.90, 0.28), (0.90, 0.40), (0.10, 0.48)], wood)
            c.poly([(0.22, 0.34), (0.62, 0.30), (0.62, 0.40), (0.22, 0.44)], canvas)
            for k in range(3):
                c.line([(0.26, 0.37 + k * 0.025), (0.58, 0.33 + k * 0.025)], hexc("#7a6a5a"), 0.01)
            c.rect(0.14, 0.46, 0.86, 0.54, dark)
            for x in (0.18, 0.82):
                c.rect(x - 0.03, 0.54, x + 0.03, 0.90, dark)
            c.ellipse(0.70, 0.18, 0.82, 0.30, hexc("#2a2a3a"))
            c.line([(0.76, 0.22), (0.92, 0.04)], hexc("#efe8da"), 0.03)
    return draw


def icon_wheel():
    """Sailing: a ship's wheel."""
    wood, dark = hexc("#a8784a"), hexc("#6b4426")

    def draw(c):
        for k in range(8):  # spokes with handles past the rim
            a = math.radians(k * 45)
            c.line([(0.50, 0.50), (0.50 + math.cos(a) * 0.46, 0.50 + math.sin(a) * 0.46)], dark, 0.06)
            c.circle(0.50 + math.cos(a) * 0.44, 0.50 + math.sin(a) * 0.44, 0.05, wood)
        c.circle(0.50, 0.50, 0.32, dark)
        c.circle(0.50, 0.50, 0.26, (0, 0, 0, 0))
        c.circle(0.50, 0.50, 0.30, wood)
        c.circle(0.50, 0.50, 0.24, (0, 0, 0, 0))
        for k in range(8):
            a = math.radians(k * 45)
            c.line([(0.50, 0.50), (0.50 + math.cos(a) * 0.26, 0.50 + math.sin(a) * 0.26)], wood, 0.04)
        c.circle(0.50, 0.50, 0.08, hexc("#c9a13a"))
        c.circle(0.48, 0.48, 0.03, shade(hexc("#c9a13a"), 1.4))
    return draw


def pet_gull():
    body, wing, beak, leg = hexc("#f2f0ea"), hexc("#9aa4ae"), hexc("#f2c23a"), hexc("#e8904a")

    def draw(c):
        c.poly([(0.66, 0.60), (0.98, 0.70), (0.70, 0.76)], shade(wing, 0.6))  # wing tips
        c.ellipse(0.22, 0.40, 0.80, 0.84, body)
        c.ellipse(0.42, 0.44, 0.86, 0.72, wing)
        c.line([(0.48, 0.58), (0.80, 0.62)], shade(wing, 0.75), 0.02)
        c.circle(0.32, 0.34, 0.17, body)
        c.poly([(0.18, 0.34), (0.02, 0.38), (0.18, 0.41)], beak)
        c.circle(0.07, 0.385, 0.015, hexc("#d0443a"))  # the red spot
        _eye(c, 0.27, 0.31, 0.035)
        c.line([(0.42, 0.84), (0.40, 0.97)], leg, 0.035)
        c.line([(0.58, 0.84), (0.60, 0.97)], leg, 0.035)
    return draw


def tool_compass(metal):
    """A brass-cased compass in the tier's metal (the Sailing shop tools)."""
    m = hexc(metal)

    def draw(c):
        c.circle(0.50, 0.14, 0.08, shade(m, 0.7))  # loop
        c.circle(0.50, 0.14, 0.04, (0, 0, 0, 0))
        c.circle(0.50, 0.56, 0.40, shade(m, 0.7))
        c.circle(0.50, 0.55, 0.37, m)
        c.circle(0.50, 0.56, 0.29, hexc("#efe3cc"))
        for k in range(4):
            a = math.radians(k * 90)
            c.line([(0.50 + math.cos(a) * 0.22, 0.56 + math.sin(a) * 0.22), (0.50 + math.cos(a) * 0.27, 0.56 + math.sin(a) * 0.27)], hexc("#6b5a44"), 0.02)
        c.poly([(0.50, 0.32), (0.55, 0.56), (0.45, 0.56)], hexc("#d0443a"))  # needle
        c.poly([(0.50, 0.80), (0.55, 0.56), (0.45, 0.56)], hexc("#3a3a44"))
        c.circle(0.50, 0.56, 0.03, shade(m, 1.4))
        c.line([(0.24, 0.40), (0.32, 0.30)], shade(m, 1.5), 0.025)  # glint
    return draw



def outfit(col, trim, hat="cap"):
    """A skilling outfit (one item for head, body and legs): a tunic with trousers under it and the trade's hat on top."""
    h, t = hexc(col), hexc(trim)
    dark = (28, 22, 18, 255)

    def draw(c):
        # trousers peeking out under the tunic
        c.rect(0.32, 0.74, 0.48, 0.94, shade(t, 0.55))
        c.rect(0.52, 0.74, 0.68, 0.94, shade(t, 0.45))
        # tunic
        c.poly([(0.16, 0.42), (0.32, 0.34), (0.68, 0.34), (0.84, 0.42), (0.78, 0.60), (0.70, 0.56),
                (0.70, 0.80), (0.30, 0.80), (0.30, 0.56), (0.22, 0.60)], h)
        c.poly([(0.50, 0.34), (0.68, 0.34), (0.84, 0.42), (0.78, 0.60), (0.70, 0.56), (0.70, 0.80), (0.50, 0.80)], shade(h, 0.8))
        c.poly([(0.42, 0.34), (0.50, 0.44), (0.58, 0.34)], dark)  # neck
        c.rect(0.30, 0.66, 0.70, 0.71, shade(t, 0.8))  # belt
        c.rect(0.46, 0.65, 0.54, 0.72, t)
        c.ellipse(0.34, 0.40, 0.42, 0.48, shade(h, 1.3))
        # hat
        if hat == "toque":
            c.rect(0.36, 0.20, 0.64, 0.30, hexc("#f2efe6"))
            c.ellipse(0.30, 0.04, 0.70, 0.26, hexc("#f2efe6"))
            c.ellipse(0.50, 0.06, 0.70, 0.24, hexc("#d8d4c8"))
        elif hat == "hood":
            c.ellipse(0.32, 0.06, 0.68, 0.34, shade(h, 0.7))
            c.ellipse(0.40, 0.14, 0.60, 0.32, dark)
        elif hat == "tricorn":
            c.poly([(0.22, 0.26), (0.36, 0.10), (0.64, 0.10), (0.78, 0.26), (0.50, 0.20)], shade(t, 0.5))
            c.line([(0.24, 0.25), (0.50, 0.19), (0.76, 0.25)], t, 0.03)
        else:  # a cap with a brim
            c.ellipse(0.34, 0.08, 0.66, 0.30, shade(t, 0.9))
            c.rect(0.34, 0.19, 0.66, 0.27, shade(t, 0.9))
            c.rect(0.30, 0.25, 0.74, 0.30, shade(t, 0.6))
            c.ellipse(0.40, 0.11, 0.50, 0.18, shade(t, 1.3))
    return draw


# Skilling outfits (ContentDb.SkillingOutfits): tunic colour, trim, hat.
OUTFITS = {
    "woodcutting": ("#a83a32", "#6a5a3a", "cap"), "mining": ("#8a6a4a", "#e0c04a", "cap"),
    "fishing": ("#e0b84a", "#3f6a8a", "cap"), "foraging": ("#6a8a3a", "#c97aa0", "cap"),
    "thieving": ("#3a3448", "#9a72c4", "hood"), "sailing": ("#e8e4dc", "#2f5a8a", "tricorn"),
    "smithing": ("#5a4a3e", "#d0663c", "cap"), "cooking": ("#ece8dc", "#d99a3f", "toque"),
    "crafting": ("#5fb0a0", "#8a6a4a", "cap"), "fletching": ("#5a7a4a", "#b89a5a", "hood"),
    "inscription": ("#6f86d6", "#e6dcc4", "hood"), "farming": ("#4a6a9a", "#e0c070", "cap"),
}

def skill_gloves(col, trim, emblem):
    """Level 99 skill gloves (ContentDb.SkillGloves): a glove in the trade's colour, a gold cuff and the trade's emblem."""
    h, t = hexc(col), hexc(trim)
    gold, gold_lt = hexc("#e0b040"), hexc("#fff0a0")
    outline = (28, 22, 18, 255)

    def draw(c):
        hand = [(0.24, 0.80), (0.20, 0.44), (0.30, 0.16), (0.40, 0.38), (0.44, 0.10), (0.54, 0.38),
                (0.60, 0.14), (0.68, 0.42), (0.82, 0.34), (0.76, 0.64), (0.70, 0.80)]
        c.poly([(x + 0.02, y + 0.02) for x, y in hand], outline)
        c.poly(hand, h)
        c.poly([(0.50, 0.40), (0.54, 0.38), (0.60, 0.14), (0.68, 0.42), (0.82, 0.34), (0.76, 0.64), (0.70, 0.80), (0.50, 0.80)], shade(h, 0.82))
        c.rect(0.20, 0.76, 0.74, 0.94, gold)  # the gold cuff marks level 99
        c.rect(0.20, 0.76, 0.74, 0.79, gold_lt)
        c.rect(0.20, 0.91, 0.74, 0.94, shade(gold, 0.7))
        c.circle(0.47, 0.585, 0.12, shade(t, 0.55))  # emblem disc
        c.circle(0.47, 0.57, 0.10, t)
        e = shade(t, 0.35)
        if emblem == "leaf":
            c.ellipse(0.40, 0.53, 0.54, 0.61, e)
        elif emblem == "gem":
            c.poly([(0.47, 0.49), (0.53, 0.56), (0.47, 0.64), (0.41, 0.56)], e)
        elif emblem == "fish":
            c.ellipse(0.40, 0.54, 0.51, 0.60, e)
            c.poly([(0.50, 0.57), (0.55, 0.53), (0.55, 0.61)], e)
        elif emblem == "flower":
            for dx, dy in ((0, -0.04), (0.04, 0), (0, 0.04), (-0.04, 0)):
                c.circle(0.47 + dx, 0.57 + dy, 0.025, e)
        elif emblem == "mask":
            c.rect(0.40, 0.54, 0.54, 0.60, e)
        elif emblem == "anchor":
            c.rect(0.46, 0.50, 0.48, 0.63, e)
            c.rect(0.42, 0.61, 0.52, 0.63, e)
        elif emblem == "hammer":
            c.rect(0.41, 0.51, 0.53, 0.55, e)
            c.rect(0.46, 0.55, 0.48, 0.64, e)
        elif emblem == "flame":
            c.poly([(0.47, 0.49), (0.53, 0.60), (0.47, 0.64), (0.41, 0.60)], e)
        elif emblem == "star":
            c.poly([(0.47, 0.49), (0.49, 0.55), (0.54, 0.56), (0.50, 0.59), (0.51, 0.64), (0.47, 0.61),
                    (0.43, 0.64), (0.44, 0.59), (0.40, 0.56), (0.45, 0.55)], e)
        elif emblem == "sprout":
            c.line([(0.47, 0.64), (0.47, 0.54)], e, 0.025)
            c.ellipse(0.40, 0.50, 0.47, 0.56, e)
            c.ellipse(0.47, 0.49, 0.54, 0.55, e)
        elif emblem == "feather":
            c.line([(0.42, 0.63), (0.52, 0.50)], e, 0.03)
        else:  # quill: a nib
            c.poly([(0.43, 0.50), (0.51, 0.50), (0.47, 0.64)], e)
    return draw




# ---------------------------------------------------------------- farming
def soil_bed(c, soil="#5a3c26"):
    s = hexc(soil)
    c.ellipse(0.04, 0.70, 0.96, 0.98, (0, 0, 0, 70))
    c.poly([(0.08, 0.70), (0.92, 0.70), (0.96, 0.90), (0.04, 0.90)], shade(s, 0.7))
    c.poly([(0.10, 0.64), (0.90, 0.64), (0.94, 0.84), (0.06, 0.84)], s)
    for y in (0.70, 0.77):  # furrows
        c.line([(0.12, y), (0.88, y)], shade(s, 0.75), 0.025)
    c.rect(0.06, 0.84, 0.94, 0.90, hexc("#7a5a36"))  # timber edge
    c.line([(0.06, 0.85), (0.94, 0.85)], hexc("#a07a48"), 0.015)

def plot_empty():
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.circle(x, 0.72, 0.025, hexc("#3a2616"))
    return draw

def plot_sprout():
    leaf = hexc("#7cc04a")
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.line([(x, 0.74), (x, 0.60)], shade(leaf, 0.8), 0.03)
            c.poly([(x, 0.62), (x - 0.10, 0.54), (x - 0.02, 0.66)], leaf)
            c.poly([(x, 0.60), (x + 0.10, 0.52), (x + 0.02, 0.64)], shade(leaf, 1.15))
    return draw

def plot_growing():
    leaf = hexc("#5f9a43")
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.line([(x, 0.74), (x, 0.42)], shade(leaf, 0.7), 0.035)
            for dy, s in ((0.0, 1), (0.10, -1), (0.20, 1)):
                c.poly([(x, 0.50 + dy), (x + 0.13 * s, 0.40 + dy), (x + 0.03 * s, 0.56 + dy)], shade(leaf, 1.0 + dy))
    return draw

def plot_ripe(crop):
    """A bed with three ripe heads of the crop drawn by crop_head."""
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            crop(c, x)
    return draw

def head_pumpkin(c, x):
    p = hexc("#e07a26")
    c.line([(x, 0.70), (x + 0.06, 0.48)], hexc("#4a7d34"), 0.03)
    c.ellipse(x - 0.13, 0.56, x + 0.13, 0.78, shade(p, 0.7))
    c.ellipse(x - 0.12, 0.55, x + 0.12, 0.75, p)
    c.line([(x, 0.56), (x, 0.74)], shade(p, 0.75), 0.02)
    c.circle(x - 0.05, 0.60, 0.025, shade(p, 1.4))
    c.rect(x - 0.015, 0.50, x + 0.015, 0.56, hexc("#6b4426"))

def head_wheat(c, x):
    g = hexc("#e0b24a")
    c.line([(x, 0.76), (x, 0.26)], shade(g, 0.75), 0.03)
    for i in range(5):
        y = 0.24 + i * 0.05
        c.ellipse(x - 0.06, y, x, y + 0.06, g)
        c.ellipse(x, y + 0.02, x + 0.06, y + 0.08, shade(g, 1.2))

def head_cabbage(c, x):
    g = hexc("#8cc05a")
    c.circle(x, 0.66, 0.13, shade(g, 0.65))
    c.circle(x, 0.64, 0.11, g)
    c.circle(x - 0.03, 0.61, 0.05, shade(g, 1.35))
    c.line([(x, 0.58), (x, 0.72)], shade(g, 0.75), 0.015)

def head_ember(c, x):
    c.line([(x, 0.76), (x, 0.40)], hexc("#3f6e2c"), 0.03)
    for dx, y in ((-0.06, 0.48), (0.06, 0.56)):
        c.poly([(x + dx - 0.035, y), (x + dx + 0.035, y), (x + dx, y + 0.16)], hexc("#d83a26"))
        c.circle(x + dx, y, 0.03, hexc("#ff9a3a"))
        c.rect(x + dx - 0.012, y - 0.05, x + dx + 0.012, y, hexc("#4a7d34"))

def head_starwheat(c, x):
    g = hexc("#f6e08a")
    c.line([(x, 0.76), (x, 0.22)], shade(g, 0.7), 0.03)
    for i in range(6):
        y = 0.20 + i * 0.05
        c.ellipse(x - 0.06, y, x, y + 0.06, g)
        c.ellipse(x, y + 0.02, x + 0.06, y + 0.08, shade(g, 1.3))
    c.poly([(x + 0.1, 0.12), (x + 0.12, 0.18), (x + 0.1, 0.24), (x + 0.08, 0.18)], hexc("#ffffff"))

def potato():
    s = hexc("#c49a5a")
    def draw(c):
        c.ellipse(0.16, 0.80, 0.84, 0.92, (0, 0, 0, 60))
        c.ellipse(0.14, 0.32, 0.86, 0.84, shade(s, 0.72))
        c.ellipse(0.14, 0.28, 0.84, 0.78, s)
        c.ellipse(0.26, 0.34, 0.54, 0.48, shade(s, 1.3))
        for x, y in ((0.40, 0.60), (0.64, 0.46), (0.68, 0.66)):
            c.circle(x, y, 0.025, shade(s, 0.55))
    return draw

def onion():
    s = hexc("#c8743a")
    def draw(c):
        c.ellipse(0.20, 0.82, 0.80, 0.94, (0, 0, 0, 60))
        c.poly([(0.44, 0.24), (0.50, 0.06), (0.56, 0.24)], hexc("#7cb04a"))
        c.circle(0.50, 0.56, 0.32, shade(s, 0.7))
        c.circle(0.49, 0.54, 0.30, s)
        c.poly([(0.40, 0.30), (0.50, 0.20), (0.60, 0.30)], s)
        for dx in (-0.14, 0.0, 0.14):
            c.line([(0.50 + dx * 0.3, 0.26), (0.50 + dx, 0.56), (0.50 + dx * 0.3, 0.84)], shade(s, 1.25), 0.015)
        c.line([(0.42, 0.86), (0.40, 0.94)], hexc("#e6dcc4"), 0.015)
        c.line([(0.56, 0.86), (0.60, 0.94)], hexc("#e6dcc4"), 0.015)
    return draw

def cabbage():
    g = hexc("#8cc05a")
    def draw(c):
        c.ellipse(0.14, 0.82, 0.86, 0.94, (0, 0, 0, 60))
        c.circle(0.50, 0.54, 0.36, shade(g, 0.6))
        c.circle(0.50, 0.52, 0.33, g)
        c.ellipse(0.26, 0.22, 0.74, 0.62, shade(g, 1.25))
        c.ellipse(0.34, 0.30, 0.62, 0.50, shade(g, 1.5))
        c.line([(0.50, 0.40), (0.50, 0.82)], shade(g, 0.7), 0.025)
        c.line([(0.50, 0.60), (0.30, 0.48)], shade(g, 0.7), 0.02)
        c.line([(0.50, 0.66), (0.72, 0.52)], shade(g, 0.7), 0.02)
    return draw

def wheat():
    g = hexc("#e0b24a")
    def draw(c):
        for i, dx in enumerate((-0.14, -0.05, 0.05, 0.14)):
            top = (0.50 + dx * 1.8, 0.14 + (i % 2) * 0.04)
            c.line([(0.50 + dx * 0.4, 0.92), top], shade(g, 0.7), 0.03)
            for k in range(4):
                y = top[1] + k * 0.06
                c.ellipse(top[0] - 0.05, y, top[0] + 0.01, y + 0.06, g)
                c.ellipse(top[0] - 0.01, y + 0.02, top[0] + 0.05, y + 0.08, shade(g, 1.2))
        c.rect(0.38, 0.64, 0.62, 0.71, hexc("#8a6237"))
    return draw

def pumpkin():
    p = hexc("#e07a26")
    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.ellipse(0.10, 0.30, 0.90, 0.88, shade(p, 0.65))
        c.ellipse(0.10, 0.28, 0.90, 0.84, p)
        c.ellipse(0.30, 0.28, 0.70, 0.84, shade(p, 1.12))
        c.line([(0.30, 0.32), (0.28, 0.80)], shade(p, 0.72), 0.02)
        c.line([(0.70, 0.32), (0.72, 0.80)], shade(p, 0.72), 0.02)
        c.ellipse(0.38, 0.34, 0.50, 0.46, shade(p, 1.45))
        c.rect(0.46, 0.14, 0.56, 0.32, hexc("#6b4426"))
        c.poly([(0.56, 0.20), (0.80, 0.10), (0.70, 0.26)], hexc("#4a7d34"))
    return draw

def moonmelon():
    s = hexc("#6a8ad0")
    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.ellipse(0.10, 0.24, 0.90, 0.88, shade(s, 0.65))
        c.ellipse(0.10, 0.22, 0.90, 0.84, s)
        for x in (0.30, 0.50, 0.70):
            c.line([(x, 0.26), (x + 0.02, 0.82)], shade(s, 1.35), 0.03)
        c.ellipse(0.24, 0.30, 0.40, 0.42, hexc("#eef2ff"))
        c.circle(0.68, 0.36, 0.025, hexc("#fff6c8"))
    return draw

def emberpepper():
    r = hexc("#d83a26")
    def draw(c):
        c.ellipse(0.20, 0.84, 0.80, 0.94, (0, 0, 0, 60))
        c.poly([(0.30, 0.28), (0.66, 0.28), (0.74, 0.46), (0.40, 0.90), (0.30, 0.60)], shade(r, 0.7))
        c.poly([(0.32, 0.28), (0.64, 0.28), (0.70, 0.44), (0.42, 0.84), (0.32, 0.58)], r)
        c.poly([(0.40, 0.32), (0.52, 0.32), (0.42, 0.62)], hexc("#ff9a3a"))
        c.rect(0.44, 0.16, 0.52, 0.28, hexc("#4a7d34"))
        c.poly([(0.30, 0.28), (0.66, 0.28), (0.48, 0.22)], hexc("#5f9a43"))
    return draw

def starwheat():
    base = wheat()
    def draw(c):
        base(c)
        for x, y in ((0.20, 0.16), (0.82, 0.24), (0.66, 0.06)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc("#fff6c8"))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc("#fff6c8"))
    return draw

def icon_watering_can():
    m = hexc("#6f8a9a")
    def draw(c):
        c.line([(0.70, 0.52), (0.92, 0.26)], shade(m, 0.8), 0.06)  # spout
        c.ellipse(0.86, 0.18, 0.98, 0.30, shade(m, 1.2))
        c.rect(0.16, 0.38, 0.72, 0.86, shade(m, 0.7))
        c.rect(0.16, 0.36, 0.68, 0.82, m)
        c.rect(0.22, 0.42, 0.32, 0.76, shade(m, 1.35))
        c.line([(0.24, 0.36), (0.30, 0.16), (0.56, 0.16), (0.62, 0.36)], shade(m, 0.6), 0.05)
        for x, y in ((0.94, 0.40), (0.98, 0.50), (0.90, 0.52)):
            c.circle(x, y, 0.025, hexc("#8fd0f0"))
    return draw


def head_potato(c, x):
    leaf = hexc("#5f9a43")
    c.line([(x, 0.74), (x, 0.50)], shade(leaf, 0.7), 0.03)
    for dx, y in ((-0.08, 0.50), (0.08, 0.46), (0.0, 0.40)):
        c.ellipse(x + dx - 0.06, y - 0.04, x + dx + 0.06, y + 0.04, leaf)
    for dx in (-0.08, 0.07):
        c.ellipse(x + dx - 0.05, 0.66, x + dx + 0.05, 0.74, hexc("#c49a5a"))


def head_onion(c, x):
    c.ellipse(x - 0.08, 0.60, x + 0.08, 0.74, hexc("#c8743a"))
    c.ellipse(x - 0.05, 0.61, x + 0.01, 0.67, hexc("#e09a5a"))
    for dx in (-0.04, 0.0, 0.04):
        c.line([(x, 0.62), (x + dx * 2.5, 0.30)], hexc("#7cb04a"), 0.025)


def head_moonmelon(c, x):
    s = hexc("#6a8ad0")
    c.line([(x - 0.12, 0.74), (x + 0.12, 0.66)], hexc("#4a7d34"), 0.025)
    c.ellipse(x - 0.12, 0.54, x + 0.12, 0.76, shade(s, 0.7))
    c.ellipse(x - 0.11, 0.53, x + 0.11, 0.73, s)
    c.line([(x, 0.54), (x, 0.72)], shade(s, 1.35), 0.02)
    c.circle(x - 0.05, 0.58, 0.025, hexc("#eef2ff"))


def plot_crop(head, stage):
    """A farming plot (ContentDb.Farming): stage 0 bare soil, 1 sprouts, 2 leafy, 3 ripe with the crop's heads."""
    if stage == 0:
        return plot_empty()
    if stage == 1:
        return plot_sprout()
    if stage == 2:
        return plot_growing()
    return plot_ripe(head)


# Farming plots (ContentDb.Farming): node id -> the ripe crop's head drawn three times on the bed.
FARM_PLOTS = {
    "potato_patch": head_potato, "onion_patch": head_onion, "cabbage_patch": head_cabbage, "wheat_field": head_wheat,
    "pumpkin_patch": head_pumpkin, "moonmelon_patch": head_moonmelon, "emberpepper_patch": head_ember,
    "starwheat_field": head_starwheat,
}


def tool_hoe(metal):
    """A flat blade on a long wooden handle (the Farming shop tools)."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.16, 0.92), (0.70, 0.22)], hexc("#7a5130"), 0.08)
        c.line([(0.18, 0.88), (0.68, 0.24)], shade(hexc("#7a5130"), 1.3), 0.02)
        c.poly([(0.62, 0.20), (0.90, 0.28), (0.86, 0.46), (0.66, 0.30)], shade(m, 0.7))
        c.poly([(0.64, 0.20), (0.88, 0.27), (0.85, 0.42), (0.67, 0.28)], m)
        c.line([(0.86, 0.29), (0.84, 0.42)], shade(m, 1.5), 0.02)
        c.circle(0.66, 0.24, 0.04, shade(m, 0.6))
    return draw


def pet_rabbit():
    fur, belly = hexc("#c8a888"), hexc("#f0e4d4")

    def draw(c):
        c.ellipse(0.30, 0.50, 0.86, 0.90, shade(fur, 0.75))
        c.ellipse(0.32, 0.48, 0.84, 0.86, fur)
        c.circle(0.86, 0.70, 0.07, belly)  # tail
        c.ellipse(0.10, 0.40, 0.46, 0.74, fur)  # head
        for x0 in (0.18, 0.30):  # ears
            c.ellipse(x0, 0.06, x0 + 0.10, 0.46, shade(fur, 0.85))
            c.ellipse(x0 + 0.03, 0.10, x0 + 0.07, 0.40, hexc("#e8a0a8"))
        c.ellipse(0.36, 0.66, 0.58, 0.86, belly)
        _eye(c, 0.22, 0.54, 0.035)
        c.circle(0.10, 0.62, 0.025, hexc("#d07080"))
        c.poly([(0.44, 0.88), (0.62, 0.70), (0.66, 0.78), (0.50, 0.92)], hexc("#8cc05a"))  # a cabbage leaf
    return draw


def baked_potato():
    s = hexc("#a87a48")

    def draw(c):
        c.ellipse(0.10, 0.80, 0.90, 0.94, (0, 0, 0, 70))
        c.ellipse(0.10, 0.38, 0.90, 0.86, shade(s, 0.7))
        c.ellipse(0.10, 0.36, 0.90, 0.82, s)
        c.poly([(0.30, 0.46), (0.70, 0.46), (0.62, 0.62), (0.38, 0.62)], hexc("#f4e2a8"))
        c.rect(0.44, 0.40, 0.58, 0.50, hexc("#ffe46a"))
        c.rect(0.46, 0.40, 0.52, 0.44, hexc("#fff4b0"))
        for x in (0.40, 0.60):
            c.line([(x, 0.30), (x + 0.04, 0.20), (x, 0.10)], (236, 236, 236, 150), 0.03)
    return draw


def soup(broth, bits, wood="#8a5a32"):
    """A wooden bowl of soup: broth colour and (x, y, r, colour) chunks."""
    wood, broth = hexc(wood), hexc(broth)

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.08, 0.50), (0.92, 0.50), (0.78, 0.86), (0.22, 0.86)], wood)
        c.poly([(0.14, 0.64), (0.86, 0.64), (0.80, 0.80), (0.20, 0.80)], shade(wood, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.58, shade(wood, 1.2))
        c.ellipse(0.13, 0.44, 0.87, 0.56, broth)
        for x, y, r, col in bits:
            c.circle(x, y, r, hexc(col))
        for x in (0.36, 0.56):
            c.line([(x, 0.36), (x + 0.04, 0.26), (x, 0.16)], (236, 236, 236, 150), 0.03)
    return draw


def pumpkin_pie():
    crust, fill = hexc("#d8a050"), hexc("#e07a26")

    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.92, (0, 0, 0, 70))
        c.poly([(0.08, 0.52), (0.92, 0.52), (0.84, 0.82), (0.16, 0.82)], shade(crust, 0.75))
        c.ellipse(0.06, 0.40, 0.94, 0.64, crust)
        c.ellipse(0.14, 0.43, 0.86, 0.61, fill)
        c.ellipse(0.24, 0.45, 0.50, 0.53, shade(fill, 1.3))
        for x in (0.14, 0.30, 0.50, 0.70, 0.86):
            c.circle(x, 0.52, 0.04, shade(crust, 1.15))
        c.ellipse(0.42, 0.44, 0.58, 0.52, hexc("#f8f0e0"))  # cream
    return draw


def starbread():
    base = bread()

    def draw(c):
        base(c)
        for x, y in ((0.30, 0.46), (0.62, 0.40), (0.48, 0.60)):
            c.circle(x, y, 0.025, hexc("#fff6c8"))
        for x, y in ((0.14, 0.18), (0.84, 0.22)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc("#fff6c8"))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc("#fff6c8"))
    return draw


def wheelbarrow():
    """Farming's rank workplace: a wooden barrow heaped with crops."""
    wood, dark, iron = hexc("#a8784a"), hexc("#6b4426"), hexc("#5a5e66")

    def draw(c):
        c.ellipse(0.08, 0.84, 0.92, 0.96, (0, 0, 0, 70))
        c.line([(0.60, 0.56), (0.96, 0.70)], dark, 0.05)  # handles
        c.line([(0.70, 0.70), (0.72, 0.88)], dark, 0.04)  # leg
        for x, y, col in ((0.26, 0.40, "#e07a26"), (0.42, 0.34, "#8cc05a"), (0.56, 0.40, "#c49a5a"), (0.36, 0.44, "#c8743a")):
            c.circle(x, y, 0.09, hexc(col))
        c.poly([(0.08, 0.44), (0.70, 0.44), (0.62, 0.70), (0.20, 0.70)], wood)
        c.rect(0.08, 0.44, 0.70, 0.50, shade(wood, 1.25))
        c.line([(0.30, 0.50), (0.28, 0.68)], dark, 0.02)
        c.line([(0.48, 0.50), (0.48, 0.68)], dark, 0.02)
        c.circle(0.24, 0.80, 0.11, iron)
        c.circle(0.24, 0.80, 0.05, shade(iron, 1.5))
    return draw


# Skill gloves (ContentDb.SkillGloves): glove colour, emblem disc colour, emblem.
SKILL_GLOVES = {
    "woodcutting": ("#a83a32", "#8ac05a", "leaf"), "mining": ("#8a6a4a", "#7ab0e8", "gem"),
    "fishing": ("#3f6a8a", "#e0b84a", "fish"), "foraging": ("#6a8a3a", "#e8a0c0", "flower"),
    "thieving": ("#3a3448", "#9a72c4", "mask"), "sailing": ("#2f5a8a", "#e8e4dc", "anchor"),
    "smithing": ("#5a4a3e", "#d0663c", "hammer"), "cooking": ("#ece8dc", "#e08a3a", "flame"),
    "crafting": ("#5fb0a0", "#f0d870", "star"), "fletching": ("#5a7a4a", "#e8dcc0", "feather"),
    "inscription": ("#6f86d6", "#e6dcc4", "quill"), "farming": ("#8db84a", "#c49a5a", "sprout"),
}

# Wish orbs (ContentDb, GameContent.WishOrbList): red glass with 1-7 bright star pips; the 7th's centre pip is a lemon.
_WISH_PIPS = {
    1: [(0, 0)],
    2: [(-3, -2), (3, 2)],
    3: [(0, -4), (-4, 3), (4, 3)],
    4: [(-3, -3), (3, -3), (-3, 3), (3, 3)],
    5: [(0, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)],
    6: [(-3, -5), (3, -5), (-5, 0), (5, 0), (-3, 5), (3, 5)],
    7: [(0, 0), (-3, -6), (3, -6), (-6, 0), (6, 0), (-3, 6), (3, 6)],
}


def wish_orb(stars, glass="#d22a1a", pip="#ffc21a", glint="#fff4b0"):
    g, pip, glint = hexc(glass), hexc(pip), hexc(glint)
    u = 1 / 32

    def draw(c):
        c.circle(0.5, 0.53, 0.40, shade(g, 0.72))
        c.circle(0.48, 0.50, 0.37, g)
        c.circle(0.44, 0.45, 0.27, shade(g, 1.25))
        for i, (dx, dy) in enumerate(_WISH_PIPS[stars]):
            px, py = (15 + dx) * u, (16 + dy) * u
            if stars == 7 and i == 0:
                lemon = hexc("#ffe94a")
                c.rect(14 * u, 15 * u, 18 * u, 18 * u, lemon)
                c.rect(13 * u, 16 * u, 19 * u, 17 * u, lemon)
                c.rect(16 * u, 14 * u, 17 * u, 15 * u, hexc("#3f9a3a"))
                continue
            c.rect(px - u, py, px + 2 * u, py + u, pip)   # plus-shaped pip, bright centre
            c.rect(px, py - u, px + u, py + 2 * u, pip)
            c.rect(px, py, px + u, py + u, glint)
        c.ellipse(0.28, 0.24, 0.40, 0.32, hexc("#fff6d8"))
    return draw


SUBJECTS = {
    # Items (one per ItemDef id)
    "log_normal": ("Items", log("#8a5a32", "#dcb47c")),
    "log_oak": ("Items", log("#6e4a2a", "#c99a5c")),
    "log_willow": ("Items", log("#7a7444", "#d6cc8a")),
    "log_maple": ("Items", log("#7a4a2a", "#e0b070")),
    "log_yew": ("Items", log("#5a3a28", "#c88a5a")),
    "log_ironwood": ("Items", log("#4f5560", "#a8aeb8")),
    "log_elderwood": ("Items", log("#4a3a5a", "#c8a8e0")),
    "bird_nest": ("Items", nest()),
    "wish_orb_1": ("Items", wish_orb(1)),
    "wish_orb_2": ("Items", wish_orb(2)),
    "wish_orb_3": ("Items", wish_orb(3)),
    "wish_orb_4": ("Items", wish_orb(4)),
    "wish_orb_5": ("Items", wish_orb(5)),
    "wish_orb_6": ("Items", wish_orb(6)),
    "wish_orb_7": ("Items", wish_orb(7)),
    "ore_copper": ("Items", ore("#6d6762", "#d27a3c")),
    "ore_tin": ("Items", ore("#6d6762", "#cfd6de")),
    "ore_iron": ("Items", ore("#6d6762", "#a8563c")),
    "coal": ("Items", coal()),
    "bar_bronze": ("Items", bar("#c98a3d")),
    "bar_iron": ("Items", bar("#9aa0a8")),
    "bar_steel": ("Items", bar("#7f97b4")),
    "ore_duskite": ("Items", ore("#4f4a55", "#8a68c0")),
    "ore_starsteel": ("Items", ore("#3f4650", "#7fe3e0")),
    "bar_duskite": ("Items", bar("#6e52a0")),
    "bar_starsteel": ("Items", bar("#5cc8cc")),
    "raw_shrimp": ("Items", shrimp("#d9a39a")),
    "shrimp": ("Items", shrimp("#ee7a45")),
    "feather": ("Items", feather()),
    "bones": ("Items", bones()),
    "coins": ("Items", coins()),
    # Gathering nodes (processing nodes use their output item's sprite)
    "tree_normal": ("Nodes", tree("#5f9a43")),
    "tree_oak": ("Nodes", tree("#4a7d34", shape="oak")),
    "tree_willow": ("Nodes", tree("#9aab4a", trunk="#6a5a36", shape="willow")),
    "tree_maple": ("Nodes", tree("#d0692e", trunk="#6b4426")),
    "tree_yew": ("Nodes", tree("#2f5a3a", trunk="#5a3a28", shape="pine")),
    "tree_ironwood": ("Nodes", tree("#5f7f8a", trunk="#4f5560", shape="oak")),
    "tree_elderwood": ("Nodes", tree("#9a72c4", trunk="#4a3a5a", shape="willow")),
    "rock_copper": ("Nodes", rock_node("#6d6762", "#d27a3c")),
    "rock_tin": ("Nodes", rock_node("#6d6762", "#cfd6de")),
    "rock_iron": ("Nodes", rock_node("#6d6762", "#a8563c")),
    "rock_coal": ("Nodes", rock_node("#55504b", "#1f1d1c", dark_specks=True)),
    "rock_duskite": ("Nodes", rock_node("#4f4a55", "#8a68c0")),
    "rock_starsteel": ("Nodes", rock_node("#3f4650", "#7fe3e0")),
    "rock_geode": ("Nodes", rock_node("#6a6470", "#4f7fd8")),
    "rock_deep_coal": ("Nodes", rock_node("#5a554f", "#1a1817", style="vein")),
    "rock_starsteel_vein": ("Nodes", rock_node("#3f4650", "#7fe3e0", style="vein")),
    "rock_fallen_star": ("Nodes", rock_node("#2a2530", "#ffd27a", style="star")),
    **{"rock_" + g: ("Nodes", rock_node("#5f5a60", col, style="crystal")) for g, col in GEMS.items()},
    "spot_shrimp": ("Nodes", fishing_spot()),
    # Monsters and the player
    "straw_dummy": ("Monsters", straw_dummy()),
    "wooden_dummy": ("Monsters", wooden_dummy()),
    "armoured_dummy": ("Monsters", armoured_dummy()),
    "chicken": ("Monsters", chicken()),
    "goblin": ("Monsters", goblin()),
    "player": ("Characters", player()),
    "reaper": ("Characters", reaper()),
    # Skill and menu icons
    "woodcutting": ("Skills", icon_axe()),
    "mining": ("Skills", icon_pickaxe()),
    "fishing": ("Skills", icon_fish()),
    "smithing": ("Skills", icon_anvil()),
    "cooking": ("Skills", icon_pot()),
    "melee": ("Skills", icon_sword()),
    "hitpoints": ("Skills", icon_heart()),
    "bank": ("Skills", icon_chest()),
    "combat": ("Skills", icon_crossed_swords()),
    "pets": ("Skills", icon_paw()),
    "completion": ("Skills", icon_book_check()),
    "statistics": ("Skills", icon_chart()),
    "shop": ("Skills", icon_shop()),
    "exchange": ("Skills", icon_exchange()),
    "queue": ("Skills", icon_queue()),
    "achievements": ("Skills", icon_trophy()),
    "settings": ("Skills", icon_gear()),
    "daily": ("Skills", icon_calendar()),
    "graphs": ("Skills", icon_graphs()),
    "food": ("Skills", icon_food()),
    "gear": ("Skills", icon_armour()),
    "bread": ("Items", bread()),
    **{g: ("Items", gem(col)) for g, col in GEMS.items()},
    "gold_ring": ("Items", ring()),
    "npc_farmer": ("Nodes", npc("#5f7a3a", prop=_pitchfork, hat=_straw_hat)),
    "npc_fisherman": ("Nodes", npc("#c9a13a", hat=_sou_wester, prop=_rod)),
    "npc_guard": ("Nodes", npc("#34507a", hat=_helmet, prop=_spear)),
    "npc_merchant": ("Nodes", npc("#6a3f7a", skin="#c48e64", hat=_turban, prop=_coin_bag)),
    "npc_noble": ("Nodes", npc("#8a2f3a", hat=_noble_hat, prop=_cane)),
    "npc_knight": ("Nodes", npc("#8a8f98", hat=_knight_helm, prop=_knight_sword)),
    "npc_archmage": ("Nodes", npc("#2f3a7a", hat=_wizard_hat, prop=_staff)),
    "npc_treasurer": ("Nodes", npc("#c9a13a", skin="#c48e64", hat=_chain_cap, prop=_key_ring)),
    "thieving": ("Skills", icon_mask()),
    "pet_thieving": ("Pets", pet_ferret()),
    "thieving_tool_bronze": ("Upgrades", tool_gloves(METALS["bronze"])),
    "thieving_tool_iron": ("Upgrades", tool_gloves(METALS["iron"])),
    "thieving_tool_steel": ("Upgrades", tool_gloves(METALS["steel"])),
    "wiki": ("Skills", icon_wiki()),
    "appearance": ("Skills", icon_palette()),
    "knowhow": ("Upgrades", icon_knowhow()),
    "worker2": ("Upgrades", worker_head("#3f6b3a", "#8a6a3a")),
    "worker3": ("Upgrades", worker_head("#34507a", "#5a5048")),
    "worker4": ("Upgrades", worker_head("#9a5a2a", "#3f3a36")),
    "worker5": ("Upgrades", worker_head("#6a3f7a", "#b8954a")),
    "thrift": ("Upgrades", icon_thrift()),
    "foreman": ("Upgrades", icon_foreman()),
    "surplus": ("Upgrades", icon_surplus()),
    "woodcutting_tool_bronze": ("Upgrades", tool_axe(METALS["bronze"])),
    "woodcutting_tool_iron": ("Upgrades", tool_axe(METALS["iron"])),
    "woodcutting_tool_steel": ("Upgrades", tool_axe(METALS["steel"])),
    "mining_tool_bronze": ("Upgrades", tool_pickaxe(METALS["bronze"])),
    "mining_tool_iron": ("Upgrades", tool_pickaxe(METALS["iron"])),
    "mining_tool_steel": ("Upgrades", tool_pickaxe(METALS["steel"])),
    "fishing_tool_bronze": ("Upgrades", tool_harpoon(METALS["bronze"])),
    "fishing_tool_iron": ("Upgrades", tool_harpoon(METALS["iron"])),
    "fishing_tool_steel": ("Upgrades", tool_harpoon(METALS["steel"])),
    "smithing_tool_bronze": ("Upgrades", tool_hammer(METALS["bronze"])),
    "smithing_tool_iron": ("Upgrades", tool_hammer(METALS["iron"])),
    "smithing_tool_steel": ("Upgrades", tool_hammer(METALS["steel"])),
    "cooking_tool_bronze": ("Upgrades", tool_pan(METALS["bronze"])),
    "cooking_tool_iron": ("Upgrades", tool_pan(METALS["iron"])),
    "cooking_tool_steel": ("Upgrades", tool_pan(METALS["steel"])),
    # Tool tiers past steel, for every skill
    **{"%s_tool_%s" % (sk, m): ("Upgrades", fn(METALS[m]))
       for m in ("duskite", "starsteel")
       for sk, fn in (("woodcutting", tool_axe), ("mining", tool_pickaxe), ("fishing", tool_harpoon),
                      ("smithing", tool_hammer), ("cooking", tool_pan), ("thieving", tool_gloves))},
    # Pets (one per skill, id pet_<skill>)
    "pet_woodcutting": ("Pets", pet_beaver()),
    "pet_mining": ("Pets", pet_mole()),
    "pet_fishing": ("Pets", pet_otter()),
    "pet_smithing": ("Pets", pet_salamander()),
    "pet_cooking": ("Pets", pet_raccoon()),
    "pet_melee": ("Pets", pet_wolf()),
    "pet_hitpoints": ("Pets", pet_phoenix()),
    # Gear (smithed in three metals, plus monster-only pieces) and the higher monsters
    **{"%s_%s" % (m, piece): ("Items", fn(GEAR_METALS[m]))
       for m in GEAR_METALS
       for piece, fn in (("sword", gear_sword), ("helmet", gear_helmet), ("shield", gear_shield),
                         ("platelegs", gear_platelegs), ("platebody", gear_platebody))},
    "bone_helmet": ("Items", bone_helmet()),
    "troll_club": ("Items", troll_club()),
    "wyvern_shield": ("Items", gear_shield("#356150", face="#4f8a6a", boss="#c9b26a")),
    "bandit": ("Monsters", bandit()),
    "skeleton": ("Monsters", skeleton()),
    "troll": ("Monsters", troll()),
    "wyvern": ("Monsters", wyvern()),
    # Fish (raw and cooked), their fishing spots, late monsters and their rare gear
    "raw_trout": ("Items", fish("#8a9a6a", "#e8d8b8", "#6a7a4a", spots="#3a3a2a")),
    "trout": ("Items", fish("#8a9a6a", "#e8d8b8", "#6a7a4a", cooked=True, spots="#3a3a2a")),
    "spot_trout": ("Nodes", fish_spot("#4a8a9a", "#8a9a6a")),
    "raw_salmon": ("Items", fish("#b8c0c8", "#f08a6a", "#8a929a", spots=None)),
    "salmon": ("Items", fish("#b8c0c8", "#f08a6a", "#8a929a", cooked=True, spots=None)),
    "spot_salmon": ("Nodes", fish_spot("#3f7fa6", "#b8c0c8")),
    "raw_glimmerfin": ("Items", fish("#4fb0c8", "#d8f4fa", "#e0c04a", spots="#fff6c0")),
    "glimmerfin": ("Items", fish("#4fb0c8", "#d8f4fa", "#e0c04a", cooked=True, spots="#fff6c0")),
    "spot_glimmerfin": ("Nodes", fish_spot("#2f8a9a", "#4fb0c8")),
    "raw_moonray": ("Items", fish("#5a5a8a", "#c8c8e8", "#8a8ac8", spots="#eaeaff")),
    "moonray": ("Items", fish("#5a5a8a", "#c8c8e8", "#8a8ac8", cooked=True, spots="#eaeaff")),
    "fish_stew": ("Items", stew()),
    "glazed_moonray": ("Items", plated([_plate_fish("#4a4a6e", "#f0a838"), _fruit_slice(0.80, 0.72)])),
    "starfeast": ("Items", plated([_plate_fish("#4a4a6e", "#f0a838", x0=0.10, x1=0.62, y=0.52), _small_cap(0.76, 0.58),
                                   _fruit_slice(0.26, 0.74, 0.06), _fruit_slice(0.44, 0.76, 0.06)],
                                  plate="#e8d8a0", sparkle="#fff6c0")),
    "spot_moonray": ("Nodes", fish_spot("#2a3f6a", "#5a5a8a")),
    "raw_perch": ("Items", fish("#7a9a3a", "#e8e0a0", "#e0702a", stripes="#2f3f1a")),
    "perch": ("Items", fish("#7a9a3a", "#e8e0a0", "#e0702a", cooked=True, stripes="#2f3f1a")),
    "spot_perch": ("Nodes", fish_spot("#3f7a5a", "#7a9a3a")),
    "raw_mackerel": ("Items", fish("#3a7a9a", "#eef2f4", "#5a6a7a", stripes="#1a2a3a")),
    "mackerel": ("Items", fish("#3a7a9a", "#eef2f4", "#5a6a7a", cooked=True, stripes="#1a2a3a")),
    "spot_mackerel": ("Nodes", fish_spot("#2a5f8a", "#3a7a9a")),
    "raw_sturgeon": ("Items", fish("#6a6458", "#d8d0c0", "#4a463e", spots="#c8c0a8")),
    "sturgeon": ("Items", fish("#6a6458", "#d8d0c0", "#4a463e", cooked=True, spots="#c8c0a8")),
    "raw_anglerfish": ("Items", fish("#2f4a3a", "#9ab8a0", "#1f3028", spots="#b8ff9a")),
    "anglerfish": ("Items", fish("#2f4a3a", "#9ab8a0", "#1f3028", cooked=True, spots="#b8ff9a")),
    "spot_sturgeon_falls": ("Nodes", fish_spot("#4a8ab0", "#6a6458", foam="#f0faff")),
    "spot_anglerfish": ("Nodes", fish_spot("#14233a", "#2f4a3a", foam="#b8ff9a")),
    "spot_leviathan_pool": ("Nodes", fish_spot("#2a1a4a", "#2f4a3a", foam="#e0c0ff")),
    "spot_sturgeon": ("Nodes", fish_spot("#355a6a", "#6a6458")),
    "golem_helm": ("Items", golem_helm()),
    "wraith_blade": ("Items", wraith_blade()),
    "frostplate": ("Items", frostplate()),
    "drakefang": ("Items", drakefang()),
    "stone_golem": ("Monsters", stone_golem()),
    "wraith": ("Monsters", wraith()),
    "frost_giant": ("Monsters", frost_giant()),
    "elder_drake": ("Monsters", elder_drake()),
    # Crafting: skill icon, pet, knife tools, totems, amulets and the ring
    "crafting": ("Skills", icon_spool()),
    "pet_crafting": ("Pets", pet_magpie()),
    **{"crafting_tool_%s" % m: ("Upgrades", tool_knife(METALS[m])) for m in METALS},
    **{totem_id(w, bone, t): ("Items", totem(col, bone, t)) for w, col in TOTEM_WOOD.items() for bone in (False, True) for t in TOTEM_TIERS},
    **{"%s_amulet" % m: ("Items", amulet(METALS[m], GEMS[AMULET_GEM[m]])) for m in METALS},
    **{g + "_ring": ("Items", gem_ring(col)) for g, col in GEMS.items()},
    # Inscription: bark trees and bark, glyphs, skill icon, pet, stylus tools
    "tree_birch": ("Nodes", tree("#8fc45a", trunk="#ece6da", marks="#2a2622")),
    "tree_silverbark": ("Nodes", tree("#a8c8e0", trunk="#c8d0dc", shape="oak", sparkle="#f2f8ff")),
    **{"bark_" + b: ("Items", bark(*v)) for b, v in BARKS.items()},
    "bark_inscription": ("Items", bark_sheet()),
    **{"glyph_" + g: ("Items", glyph(g)) for g in GLYPHS},
    "inscription": ("Skills", icon_inkwell()),
    "pet_inscription": ("Pets", pet_octopus()),
    **{"inscription_tool_%s" % m: ("Upgrades", tool_stylus(METALS[m])) for m in METALS},
    # Fletching: skill icon, pet, whittling knife tools (its arrows are with the bows below)
    "fletching": ("Skills", icon_fletching()),
    "pet_fletching": ("Pets", pet_porcupine()),
    **{"fletching_tool_%s" % m: ("Upgrades", tool_whittler(METALS[m])) for m in METALS},
    # Ranged and Magic: skill icons, pets, a bow and a staff per wood, and one icon per skill-tree effect
    "ranged": ("Skills", icon_bow()),
    "magic": ("Skills", icon_staff()),
    "pet_ranged": ("Pets", pet_falcon()),
    "pet_magic": ("Pets", pet_owl()),
    "crude_bow": ("Items", crude_bow()),
    "unstrung_crude_bow": ("Items", crude_bow(strung=False)),
    **{"unstrung_bow_" + w: ("Items", bow(col, strung=False)) for w, col in TOTEM_WOOD.items()},
    "crude_staff": ("Items", crude_staff()),
    **{"bow_" + w: ("Items", bow(col)) for w, col in TOTEM_WOOD.items()},
    **{"arrow_" + t: ("Items", arrows(t)) for t in ARROWS},
    **{"staff_" + w: ("Items", staff(col, STAFF_GEMS[w])) for w, col in TOTEM_WOOD.items()},
    **{"blank_staff_" + w: ("Items", blank_staff(col)) for w, col in TOTEM_WOOD.items()},
    **{name: ("Talents", fn()) for name, fn in (
        ("accuracy", talent_accuracy), ("maxhit", talent_maxhit), ("evasion", talent_evasion), ("speed", talent_speed),
        ("crit", talent_crit), ("lifesteal", talent_lifesteal), ("regen", talent_regen), ("loot", talent_loot), ("xp", talent_xp))},
    # Foraging: plants, their produce, the bowstring, skill icon, pet and sickle tools
    "flax": ("Items", flax()),
    "bowstring": ("Items", bowstring()),
    "wild_berries": ("Items", berries()),
    "mushroom": ("Items", mushroom()),
    "weeds": ("Items", weeds()),
    "sunfruit": ("Items", sunfruit()),
    "glowcap": ("Items", mushroom(cap="#3a5aa8", stalk="#c8d8f0", glow="#7fe3e0")),
    "starbloom": ("Items", starbloom()),
    # Teas (Cooking): restore Stature while thieving.
    "nettle_tea": ("Items", tea("#7a9a3a", garnish="#4f8a3a")),
    "berry_tea": ("Items", tea("#b0344f", garnish="#7a2a8a")),
    "mushroom_brew": ("Items", tea("#7a5a3a", vessel="mug", body="#9aa0a6")),
    "sunfruit_tea": ("Items", tea("#f0a030", garnish="#3f7a3a")),
    "glowcap_brew": ("Items", tea("#4fc8d0", vessel="mug", body="#3a5aa8", glow="#7fe3e0")),
    "starbloom_tonic": ("Items", tea("#c8c0ff", vessel="vial", body="#d8e8f0", glow="#fff0c4")),
    "sunfruit_bush": ("Nodes", bush("#f0a030", leaf="#3f7a3a")),
    "cliffside_nests": ("Nodes", cliff_nests()),
    "glowcap_hollow": ("Nodes", mushroom_ring(cap="#3a5aa8", moss="#2f4a3a", glow="#7fe3e0")),
    "silverbark_thicket": ("Nodes", saplings()),
    "starbloom_glade": ("Nodes", flax_plants(rows=2, flowers="#e8e4ff", stem="#4f8a4a", soil="#3a3050", glow="#c8c0ff")),
    "flax_patch": ("Nodes", flax_plants()),
    "berry_bush": ("Nodes", bush("#c2384a")),
    "nesting_hedge": ("Nodes", bush(None, leaf="#3f6b3a", feathers=True)),
    "mushroom_ring": ("Nodes", mushroom_ring()),
    "flax_field": ("Nodes", flax_plants(rows=2)),
    "foraging": ("Skills", icon_forage()),
    "pet_foraging": ("Pets", pet_hedgehog()),
    **{"foraging_tool_%s" % m: ("Upgrades", tool_sickle(METALS[m])) for m in METALS},
    # Quests: the Questing skill icon and pet, each quest's icon, NPC portraits, quest nodes, bosses and rewards
    "questing": ("Skills", icon_quest()),
    "pet_questing": ("Pets", pet_wisp()),
    "lantern_in_the_reeds": ("Quests", quest_lantern_reeds()),
    "npc_maren": ("Quests", portrait("#d9a878", "#6a4a2a", "#3f5a6a", scarf="#a8413a")),
    "npc_tobin": ("Quests", portrait("#e0b48e", "#8a5a2a", "#5f7a3a", cap="#4a5a3a")),
    "npc_lamplighter": ("Quests", portrait("#a8c4b0", "#3a4a48", "#2f4a48", hat="#1f2f2e", glow="#9fe870", beard=True)),
    "quest_wade_reeds": ("Nodes", reeds_wade()),
    "quest_read_glyphs": ("Nodes", lantern_glyphs()),
    "quest_ward_lantern": ("Nodes", lantern_warded()),
    "quest_slip_past": ("Nodes", drowned_lighthouse()),
    "drowned_lamplighter": ("Monsters", drowned_lamplighter()),
    "lamplighter_lantern": ("Items", lamplighter_lantern()),
    "spot_ferry_landing": ("Nodes", ferry_landing()),
    "hen_thief": ("Quests", quest_hen_thief()),
    "npc_odda": ("Quests", portrait("#e8b890", "#b8b0a0", "#7a6a3a", scarf="#5a7a9a")),
    "npc_grubb": ("Quests", portrait("#7aae48", "#3f5a2a", "#6a4a2a", glow="#f2d23c")),
    "quest_follow_feathers": ("Nodes", follow_feathers()),
    "quest_stake_out": ("Nodes", hen_coop()),
    "grubb": ("Monsters", grubb()),
    "grubbs_tooth": ("Items", grubbs_tooth()),
    "henhouse": ("Nodes", henhouse()),
    "cotton_bush": ("Nodes", bush("#f4f0e8", leaf="#5f7a3a")),
    "cotton": ("Items", cotton()),
    # Style armour: hides, thread and leather (Ranged), cloth and robes (Magic)
    "thread": ("Items", thread()),
    "cloth": ("Items", cloth()),
    **{h: ("Items", hide(*LEATHER[t])) for h, t in HIDES.items()},
    **{"%s_%s" % (t, p): ("Items", fn(*v)) for t, v in LEATHER.items()
       for p, fn in (("coif", leather_coif), ("body", leather_body), ("chaps", leather_chaps))},
    **{"outfit_" + k: ("Items", outfit(*v)) for k, v in OUTFITS.items()},
    **{"gloves_" + k: ("Items", skill_gloves(*v)) for k, v in SKILL_GLOVES.items()},
    **{"%s_%s" % (t, p): ("Items", fn(*v)) for t, v in ROBES.items()
       for p, fn in (("hat", robe_hat), ("robe_top", robe_top), ("robe_bottom", robe_bottom))},
    # Sailing: voyages (other people's boats, your skiff, your ship), the boats Crafting builds, icon, pet, compasses
    "crew_ferry": ("Nodes", boat("ferry", hull="#6b4a2e", water="#2f6f9a")),
    "crew_fishing_boat": ("Nodes", boat("fishing", hull="#4a6a7a", cloth="#d9c8a0", water="#2f6f9a")),
    "crew_merchant_ship": ("Nodes", boat("merchant", hull="#7a3a2a", cloth="#efe8da", water="#2a6390")),
    "sail_coastal_run": ("Nodes", boat("skiff", water="#3a7fa0", extra="rocks")),
    "sail_island_hop": ("Nodes", boat("skiff", water="#2f9aa8", extra="island")),
    "sail_river_trade": ("Nodes", boat("skiff", water="#4a7a6a", extra="reeds")),
    "sail_trade_route": ("Nodes", boat("ship", hull="#7a5130", water="#2a6390")),
    "sail_far_isles": ("Nodes", boat("ship", hull="#6b4426", cloth="#f4ead2", water="#2f9aa8", extra="island")),
    "sail_edge_of_map": ("Nodes", boat("ship", hull="#3e3a44", cloth="#c8c0b0", water="#1f3a52", extra="storm")),
    **{w: ("Items", workplace(w)) for w in ("logging_camp", "mine_cart", "rowboat", "foragers_basket", "lockpicks",
                                               "bellows", "iron_stove", "tool_chest", "scribes_desk", "fletchers_bench")},
    "skiff": ("Items", boat("skiff", water=None)),
    "ship": ("Items", boat("ship", water=None)),
    "sailing": ("Skills", icon_wheel()),
    # Farming (ContentDb.Farming): crops, the plots in their ripe stage (their growth stages are in anim.py), dishes
    "potato": ("Items", potato()),
    "onion": ("Items", onion()),
    "cabbage": ("Items", cabbage()),
    "wheat": ("Items", wheat()),
    "pumpkin": ("Items", pumpkin()),
    "moonmelon": ("Items", moonmelon()),
    "emberpepper": ("Items", emberpepper()),
    "starwheat": ("Items", starwheat()),
    "baked_potato": ("Items", baked_potato()),
    "vegetable_soup": ("Items", soup("#c8a050", ((0.32, 0.49, 0.05, "#e6d4a0"), (0.50, 0.47, 0.045, "#c8743a"), (0.66, 0.50, 0.05, "#8cc05a")))),
    "pumpkin_pie": ("Items", pumpkin_pie()),
    "ember_stew": ("Items", soup("#b8402a", ((0.32, 0.49, 0.05, "#e6d4a0"), (0.50, 0.47, 0.045, "#ff9a3a"), (0.66, 0.50, 0.05, "#d83a26")))),
    "starbread": ("Items", starbread()),
    "wheelbarrow": ("Items", wheelbarrow()),
    **{n: ("Nodes", plot_crop(h, 3)) for n, h in FARM_PLOTS.items()},
    "farming": ("Skills", icon_watering_can()),
    "pet_farming": ("Pets", pet_rabbit()),
    **{"farming_tool_%s" % m: ("Upgrades", tool_hoe(METALS[m])) for m in METALS},
    "pet_sailing": ("Pets", pet_gull()),
    **{"sailing_tool_%s" % m: ("Upgrades", tool_compass(METALS[m])) for m in METALS},
}

SAMPLE = ["log_normal", "ore_copper", "bar_bronze", "raw_shrimp", "tree_normal", "chicken"]


# ---------------------------------------------------------------- sheets

def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def tile(img, px):
    """Show a sprite at px on a UI-like stone tile (nearest for pixel art, smooth otherwise)."""
    t = Image.new("RGBA", (px + 24, px + 24), hexc("#26201b"))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, px + 23, px + 23], radius=12, outline=hexc("#3e342b"), width=2, fill=hexc("#26201b"))
    resample = Image.NEAREST if img.width <= 32 else Image.LANCZOS
    t.alpha_composite(img.resize((px, px), resample), (12, 12))
    return t


def sample_sheet():
    os.makedirs(OUT, exist_ok=True)
    px, pad, label_w = 128, 18, 190
    cols = len(SAMPLE)
    w = label_w + cols * (px + 24 + pad) + pad
    h = 70 + len(STYLES) * (px + 24 + pad + 22) + pad
    sheet = Image.new("RGBA", (w, h), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 18), "Rovlem Idle: art style test (same shapes, two renderers)", font=font(22, True), fill=hexc("#d9ad55"))
    y = 70
    for name, style in STYLES.items():
        d.text((pad, y + px / 2), "A  Pixel 32x32" if name == "pixel" else "B  Painted 128", font=font(17, True), fill=hexc("#efe3cc"))
        x = label_w
        for sid in SAMPLE:
            img = render(SUBJECTS[sid][1], style)
            sheet.alpha_composite(tile(img, px), (x, y))
            d.text((x + 4, y + px + 28), sid, font=font(13), fill=hexc("#a8977e"))
            x += px + 24 + pad
        y += px + 24 + pad + 22
    path = os.path.join(OUT, "style_sample.png")
    sheet.save(path)
    print(path)


def build(style_name):
    style = STYLES[style_name]
    sprites = []
    for sid, (folder, fn) in SUBJECTS.items():
        d = os.path.join(ART, folder)
        os.makedirs(d, exist_ok=True)
        img = render(fn, style)
        img.save(os.path.join(d, sid + ".png"))
        sprites.append((folder, sid, img))
    contact_sheet(sprites)
    print("built %d sprites (%s)" % (len(sprites), style_name))
    ui_assets()
    title_art()
    backgrounds()
    cursors()
    buttons()
    import anim  # work-scene animation strips use these sprites
    anim.build()


# "LEMROV." wordmark (title design 2, "engraved serif"): 13 px tall caps with thick stems, thin hairlines and
# bracketed serifs, a gold ramp top to bottom, a dark outline and a 1 px drop shadow; the period is a red wax seal
# in a gold ring. Shown at whole multiples (USS). Each glyph is also saved alone so the splash can drop them in.
TITLE_GLYPHS = {
    "L": ["#####....", ".##......", ".##......", ".##......", ".##......", ".##......", ".##......",
          ".##......", ".##......", ".##......", ".##.....#", ".##....##", "#########"],
    "E": ["#########", ".##....##", ".##.....#", ".##......", ".##...#..", ".######..", ".##...#..",
          ".##......", ".##......", ".##.....#", ".##....##", ".##...###", "#########"],
    "M": ["###.......###", ".##.......##.", ".###.....###.", ".#.##...#.##.", ".#.##...#.##.", ".#..##.#..##.",
          ".#..##.#..##.", ".#...###..##.", ".#...###..##.", ".#....#...##.", ".#....#...##.", ".#........##.",
          "###......####"],
    "R": ["#######....", ".##...##...", ".##....##..", ".##....##..", ".##....##..", ".##...##...", ".######....",
          ".##..##....", ".##...##...", ".##...##...", ".##....##..", ".##....##..", "####...####"],
    "O": ["...#####...", "..##...##..", ".##.....##.", ".##.....##.", "##.......##", "##.......##", "##.......##",
          "##.......##", "##.......##", ".##.....##.", ".##.....##.", "..##...##..", "...#####..."],
    "V": ["####....###", ".##......#.", ".##......#.", "..##....#..", "..##....#..", "...##..#...", "...##..#...",
          "....##.#...", "....##.#...", ".....###...", ".....###...", "......#....", "......#...."],
    # The seal sits on the baseline: rows 6-12 of the 13.
    ".": ["", "", "", "", "", "", "..ggg..", ".gRRRg.", "gRHRRRg", "gRRRRRg", "gRRRRRd", ".gRRRd.", "..ddd.."],
}
TITLE_WORD = "LEMROV."
TITLE_GAP = 3


def _title_glyph(ch):
    """One glyph as an RGBA image: 1 px outline round it and the shadow 2 px below (width+2, 13+2+1)."""
    rows = TITLE_GLYPHS[ch]
    w = max(len(r) for r in rows)
    ramp = ["#fff0c4", "#fbdc8e", "#f3cd75", "#f3cd75", "#f3cd75", "#f3cd75", "#f3cd75", "#e8bf64", "#e3b85d",
            "#d9ad55", "#d9ad55", "#c99c46", "#b8893a"]
    seal = {"g": hexc("#d9ad55"), "d": hexc("#8a6a2c"), "R": hexc("#c4472a"), "H": hexc("#f08a62")}
    fill = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                fill[(x, y)] = hexc(ramp[y]) if c == "#" else seal[c]
    img = Image.new("RGBA", (w + 2, 13 + 3))
    outline, shadow = hexc("#1c1408"), hexc("#5a3f14")
    for (x, y) in fill:  # shadow first, then outline, then the letter on top
        for dy in (1, 2):
            img.putpixel((x + 1, y + 1 + dy), shadow)
    for (x, y) in fill:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                img.putpixel((x + 1 + dx, y + 1 + dy), outline)
    for (x, y), c in fill.items():
        img.putpixel((x + 1, y + 1), c)
    return img


def title_art():
    """Art/Ui/title_wordmark.png (whole word) and title_glyph_<i>.png (one per character, for the splash)."""
    d = os.path.join(ART, "Ui")
    glyphs = [_title_glyph(ch) for ch in TITLE_WORD]
    width = sum(g.width for g in glyphs) + TITLE_GAP * (len(glyphs) - 1) - 2 * (len(glyphs) - 1)
    word = Image.new("RGBA", (width, 16))
    x = 0
    for i, g in enumerate(glyphs):
        word.alpha_composite(g, (x, 0))
        g.save(os.path.join(d, "title_glyph_%d.png" % i))
        x += g.width - 2 + TITLE_GAP
    word.save(os.path.join(d, "title_wordmark.png"))
    print("title: word %dx%d, glyphs %s" % (word.width, word.height, [g.width for g in glyphs]))


def ui_assets():
    """Art/Ui: carousel edge fades (white -> transparent; USS tints them to the background) and 12x8 chevrons
    shown at 2x (white; USS tints them gold), and a soft 9-sliced drop shadow."""
    d = os.path.join(ART, "Ui")
    os.makedirs(d, exist_ok=True)
    panel = (255, 255, 255)
    n = 64
    ramp = [int(255 * (1 - i / (n - 1)) ** 1.6) for i in range(n)]  # opaque at the edge
    for name, size, at in (("fade_top", (1, n), lambda i: (0, i)), ("fade_bottom", (1, n), lambda i: (0, n - 1 - i)),
                           ("fade_left", (n, 1), lambda i: (i, 0)), ("fade_right", (n, 1), lambda i: (n - 1 - i, 0))):
        img = Image.new("RGBA", size)
        for i, a in enumerate(ramp):
            img.putpixel(at(i), panel + (a,))
        img.save(os.path.join(d, name + ".png"))
    # Soft drop shadow, 9-sliced (24 px each side) behind floating panels (the away report): UI Toolkit has no
    # box-shadow. A rounded black rect blurred out; the middle is solid, the panel covers it.
    sh = Image.new("L", (96, 96), 0)
    ImageDraw.Draw(sh).rounded_rectangle((24, 24, 71, 71), radius=10, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    shadow = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    shadow.putalpha(sh)
    shadow.save(os.path.join(d, "shadow_soft.png"))
    # The same for round things (the keep doors' seal): a hollow ring, drawn stretched, not sliced.
    sh = Image.new("L", (160, 160), 0)
    ImageDraw.Draw(sh).ellipse((24, 24, 135, 135), fill=230)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    ImageDraw.Draw(sh).ellipse((24, 24, 135, 135), fill=0)  # hollow: it's drawn over the seal, which covers the rest
    shadow = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    shadow.putalpha(sh)
    shadow.save(os.path.join(d, "shadow_round.png"))
    white = (255, 255, 255, 255)  # chevrons: USS tints them with the theme's gold
    up = Image.new("RGBA", (12, 8))
    for k in range(6):  # 2px-thick "^", rows 1..6
        for x in (5 - k, 6 - k, 5 + k, 6 + k):
            up.putpixel((x, k + 1), white)
    up.save(os.path.join(d, "chevron_up.png"))
    up.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(d, "chevron_down.png"))
    left = up.rotate(90, expand=True)
    left.save(os.path.join(d, "chevron_left.png"))
    left.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(d, "chevron_right.png"))
    # 9x11 padlock (bank: locked items never sell with "Sell all").
    lock = Image.new("RGBA", (9, 11))
    dark, body = hexc("#5e4a22"), hexc("#d9ad55")
    for x, y in ((2, 1), (2, 2), (2, 3), (2, 4), (6, 1), (6, 2), (6, 3), (6, 4), (3, 0), (4, 0), (5, 0)):
        lock.putpixel((x, y), hexc("#c9c2b4"))
    for y in range(5, 11):
        for x in range(0, 9):
            lock.putpixel((x, y), dark if y in (5, 10) or x in (0, 8) else body)
    lock.putpixel((4, 7), dark)
    lock.putpixel((4, 8), dark)
    lock.save(os.path.join(d, "lock.png"))
    # The same padlock opened (left leg out of the body): the sidebar Gains tray's "unlock to move" button.
    unlock = Image.new("RGBA", (9, 11))
    for x, y in ((2, 1), (2, 2), (6, 1), (6, 2), (6, 3), (6, 4), (3, 0), (4, 0), (5, 0)):
        unlock.putpixel((x, y), hexc("#c9c2b4"))
    for y in range(5, 11):
        for x in range(0, 9):
            unlock.putpixel((x, y), lock.getpixel((x, y)))
    unlock.save(os.path.join(d, "unlock.png"))
    # 7x9 bookmark ribbon (bank: the item keeps a placeholder slot when it runs out).
    bm = Image.new("RGBA", (7, 9))
    rows = ["DDDDDDD", "DHHHHHD", "DGGGGGD", "DGGGGGD", "DGGGGGD", "DGGGGGD", "DGGDGGD", "DGD.DGD", "DD...DD"]
    pal = {"D": hexc("#5e4a22"), "G": hexc("#d9ad55"), "H": hexc("#f3cd75")}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                bm.putpixel((x, y), pal[ch])
    bm.save(os.path.join(d, "bookmark.png"))
    # Action-card stat icons (ActionTimer), shown at 2x: 5x7 hourglass (time) and 7x7 sparkle (xp).
    wood, glass, sand = hexc("#8a6a2c"), hexc("#cfc3ad"), hexc("#f3cd75")
    hg = Image.new("RGBA", (5, 7))
    rows = ["WWWWW", ".GSG.", "..S..", "..G..", "..S..", ".SSS.", "WWWWW"]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                hg.putpixel((x, y), {"W": wood, "G": glass, "S": sand}[ch])
    hg.save(os.path.join(d, "icon_time.png"))
    star = Image.new("RGBA", (7, 7))
    rows = ["...B...", "...B...", "..BYB..", "BBYWYBB", "..BYB..", "...B...", "...B..."]  # 4-point sparkle
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                star.putpixel((x, y), {"B": hexc("#d9ad55"), "Y": sand, "W": hexc("#fff0c4")}[ch])
    star.save(os.path.join(d, "icon_xp.png"))
    # 7x7 rising graph: a skill's xp per action (wiki node pages), shown at 2x. Axes in dark gold, the line bright.
    graph = Image.new("RGBA", (7, 7))
    rows = ["A.....Y", "A....Y.", "A...Y..", "A.YY...", "AY.....", "A......", "AAAAAAA"]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                graph.putpixel((x, y), {"A": hexc("#8a6a2c"), "Y": hexc("#f3cd75")}[ch])
    graph.save(os.path.join(d, "icon_graph.png"))
    # 7x9 medal: opens a node's mastery tree (node cards), shown at 2x.
    medal = Image.new("RGBA", (7, 9))
    rows = ["RR...RR", ".RR.RR.", "..RRR..", ".GGGGG.", "GGYYYGG", "GYYWYYG", "GYYYYYG", "GGYYYGG", ".GGGGG."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                medal.putpixel((x, y), {"R": hexc("#6489b3"), "G": hexc("#8a6a2c"), "Y": hexc("#d9ad55"), "W": hexc("#fff0c4")}[ch])
    medal.save(os.path.join(d, "icon_mastery.png"))
    # Thieving stat icons (node cards), shown at 2x: 7x7 green tick (success chance) and 7x7 violet shield (Stature lost when caught).
    tick = Image.new("RGBA", (7, 7))
    rows = [".......", "......L", ".....LG", "L...LG.", "GL.LG..", ".GLG...", "..G...."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                tick.putpixel((x, y), {"L": hexc("#a6e08a"), "G": hexc("#5fae4a")}[ch])
    tick.save(os.path.join(d, "icon_success.png"))
    shield = Image.new("RGBA", (7, 7))
    rows = ["DDDDDDD", "DWRRRRD", "DWRRRRD", "DRRRRRD", ".DRRRD.", "..DRD..", "...D..."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                shield.putpixel((x, y), {"R": hexc("#8a72d0"), "D": hexc("#4e3d8a"), "W": hexc("#c8bcf2")}[ch])
    shield.save(os.path.join(d, "icon_hit.png"))


# ---------------------------------------------------------------- background tiles

def _wrap_tile(w, h, draw, base):
    """Draw a seamless tile: shapes are drawn on a 3x3 copy and the middle is kept, so anything crossing an edge
    comes back on the other side. draw(d, ox, oy) draws one copy offset by (ox, oy)."""
    big = Image.new("RGBA", (w * 3, h * 3), hexc(base))
    d = ImageDraw.Draw(big)
    for j in range(3):
        for i in range(3):
            draw(d, i * w, j * h)
    return big.crop((w, h, 2 * w, 2 * h))


def _noise(img, rng, amount, chance=1.0):
    """Darken or lighten single pixels a little (stone and paper grain)."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if rng.random() < chance:
                px[x, y] = shade(px[x, y], 1 + rng.uniform(-amount, amount))


def bg_cobble(rng):
    stones = [(0, 0, 15, 13, "#3a3129"), (16, 2, 31, 14, "#342b24"), (8, 16, 23, 29, "#2f2721"), (24, 17, 39, 30, "#393027")]

    def draw(d, ox, oy):
        for x0, y0, x1, y1, c in stones:
            d.rounded_rectangle([ox + x0 + 1, oy + y0 + 1, ox + x1 - 1, oy + y1 - 1], radius=4, fill=hexc(c))
            d.line([ox + x0 + 4, oy + y0 + 2, ox + x1 - 5, oy + y0 + 2], fill=shade(hexc(c), 1.12))
            d.line([ox + x0 + 4, oy + y1 - 2, ox + x1 - 5, oy + y1 - 2], fill=shade(hexc(c), 0.75))
    img = _wrap_tile(32, 32, draw, "#171310")
    _noise(img, rng, 0.06, 0.4)
    return img


def bg_parchment(rng):
    img = Image.new("RGBA", (32, 32), hexc("#3e3020"))
    _noise(img, rng, 0.12)
    d = ImageDraw.Draw(img)
    for _ in range(5):  # fibres
        x, y = rng.randrange(32), rng.randrange(32)
        d.line([x, y, (x + rng.randrange(3, 7)) % 32, y], fill=hexc("#4a3a26"))
    return img


def bg_planks(rng):
    img = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 31], fill=hexc("#4a3420"))
    d.rectangle([16, 0, 31, 31], fill=hexc("#563d26"))
    for x in range(32):  # grain
        if x % 16 in (0, 15):
            continue
        for y in range(32):
            if rng.random() < 0.18:
                img.putpixel((x, y), shade(img.getpixel((x, y)), 0.85))
    d.line([15, 0, 15, 31], fill=hexc("#140f0b"))
    d.line([31, 0, 31, 31], fill=hexc("#140f0b"))
    d.line([0, 20, 14, 20], fill=hexc("#140f0b"))  # board ends, staggered
    d.line([16, 6, 30, 6], fill=hexc("#140f0b"))
    d.ellipse([5, 9, 8, 12], fill=hexc("#3a2716"))  # knot
    return img


def bg_scales(rng):
    def draw(d, ox, oy):
        for row in range(5):
            y = row * 8 - 8
            shift = 8 if row % 2 else 0
            for col in range(3):
                x = col * 16 + shift - 8
                d.ellipse([ox + x, oy + y, ox + x + 15, oy + y + 15], fill=hexc("#151b13"))
                d.ellipse([ox + x + 1, oy + y + 1, ox + x + 14, oy + y + 14], fill=hexc("#2e3d2a" if (row + col) % 2 else "#33452e"))
                d.arc([ox + x + 3, oy + y + 3, ox + x + 12, oy + y + 12], 200, 290, fill=hexc("#4a6040"))
    return _wrap_tile(32, 32, draw, "#121810")


def bg_keep_wall(rng):
    img = Image.new("RGBA", (32, 16), hexc("#1a1410"))
    d = ImageDraw.Draw(img)
    cols = ["#4a352a", "#3f2d23", "#523b2e", "#46322a"]
    bricks = [(0, 0, 15, 7), (16, 0, 31, 7), (-8, 8, 7, 15), (8, 8, 23, 15), (24, 8, 39, 15)]
    for i, (x0, y0, x1, y1) in enumerate(bricks):
        c = hexc(cols[i % 4])
        for dx in (0, -32, 32):
            d.rectangle([x0 + dx + 1, y0 + 1, x1 + dx - 1, y1 - 1], fill=c)
            d.line([x0 + dx + 1, y0 + 1, x1 + dx - 1, y0 + 1], fill=shade(c, 1.15))
    _noise(img, rng, 0.05, 0.3)
    return img


def bg_leather(rng):
    img = Image.new("RGBA", (32, 32), hexc("#4a3220"))
    _noise(img, rng, 0.05, 0.5)
    px = img.load()
    for y in range(32):
        for x in range(32):
            a, b = (x + y) % 16, (x - y) % 16
            if a == 0 or b == 0:
                px[x, y] = hexc("#2e1f14")
            elif a in (1, 15) or b in (1, 15):
                px[x, y] = shade(px[x, y], 0.9)
            elif 6 <= a <= 10 and 6 <= b <= 10:
                px[x, y] = shade(px[x, y], 1.08)
    return img


def bg_runes(rng):
    img = Image.new("RGBA", (32, 32), hexc("#1c1815"))
    _noise(img, rng, 0.08, 0.5)
    d = ImageDraw.Draw(img)
    rune = hexc("#3d3220")
    d.line([5, 3, 5, 13], fill=rune)          # ᚠ-like
    d.line([5, 5, 9, 3], fill=rune)
    d.line([5, 8, 9, 6], fill=rune)
    d.line([20, 18, 26, 24], fill=rune)       # ᚷ-like
    d.line([26, 18, 20, 24], fill=rune)
    d.line([19, 4, 23, 8], fill=rune)         # ᚲ-like
    d.line([23, 8, 19, 12], fill=rune)
    d.line([4, 20, 7, 26], fill=rune)         # ᚢ-like
    d.line([7, 26, 10, 20], fill=rune)
    return img


def _sparse(base, dots, rng, count):
    img = Image.new("RGBA", (32, 32), hexc(base))
    _noise(img, rng, 0.08, 0.3)
    for _ in range(count):
        img.putpixel((rng.randrange(32), rng.randrange(32)), hexc(rng.choice(dots)))
    return img


def bg_hex(rng):
    # Pointy hexes 16 wide, rows every 14 px (2 rows per 28, two periods per tile).
    line = hexc("#1e4650")

    def draw(d, ox, oy):
        for row in range(4):
            cy = row * 14 + 7
            shift = 8 if row % 2 else 0
            for col in range(3):
                cx = col * 16 + shift
                pts = [(cx, cy - 9), (cx + 8, cy - 4), (cx + 8, cy + 4), (cx, cy + 9), (cx - 8, cy + 4), (cx - 8, cy - 4), (cx, cy - 9)]
                d.line([(ox + x, oy + y) for x, y in pts], fill=line)
    return _wrap_tile(32, 56, draw, "#0b1418")


BACKGROUNDS = {
    "bg_cobble": bg_cobble,
    "bg_parchment": bg_parchment,
    "bg_planks": bg_planks,
    "bg_scales": bg_scales,
    "bg_keep_wall": bg_keep_wall,
    "bg_leather": bg_leather,
    "bg_runes": bg_runes,
    "bg_embers": lambda rng: _sparse("#1a0f0b", ["#3a1a10", "#4a2210"], rng, 6),
    "bg_night_sky": lambda rng: _sparse("#0a0e1a", ["#2a3450", "#3a4a6a"], rng, 5),
    "bg_synthwave": lambda rng: _sparse("#0b0716", ["#140c24"], rng, 4),
    "bg_hex": bg_hex,
    "bg_neon_rain": lambda rng: _sparse("#060b14", ["#0d1a2a"], rng, 8),
}


def backgrounds():
    """Art/Backgrounds/<cosmetic id>: seamless pixel tiles for the Background cosmetics (USS tiles them at 2x;
    CosmeticFx animates the moving ones on top). Also out/backgrounds_sheet.png: each tile repeated, at 2x."""
    import random
    d = os.path.join(ART, "Backgrounds")
    os.makedirs(d, exist_ok=True)
    tiles = []
    for bid, fn in BACKGROUNDS.items():
        img = fn(random.Random(bid))
        img.save(os.path.join(d, bid + ".png"))
        tiles.append((bid, img))
    os.makedirs(OUT, exist_ok=True)
    cw, ch, pad, cols = 256, 160, 18, 4
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * (cw + pad), 60 + rows * (ch + 40)), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Background tiles (repeated, at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (bid, img) in enumerate(tiles):
        x, y = pad + (i % cols) * (cw + pad), 60 + (i // cols) * (ch + 40)
        big = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
        cell = Image.new("RGBA", (cw, ch))
        for ty in range(0, ch, big.height):
            for tx in range(0, cw, big.width):
                cell.paste(big, (tx, ty))
        sheet.alpha_composite(cell, (x, y))
        dr.text((x, y + ch + 6), bid, font=font(13), fill=hexc("#a8977e"))
    path = os.path.join(OUT, "backgrounds_sheet.png")
    sheet.save(path)
    print(path)


# ---------------------------------------------------------------- cursors

CURSOR_PAL = {"K": "#1a120c", "G": "#d9ad55", "Y": "#f3cd75", "W": "#fff0c4", "D": "#8a6a2c", "S": "#a9b3be",
              "s": "#6b747e", "B": "#8a5a32", "b": "#5e3b1f", "R": "#c2483f", "O": "#f59a2f", "F": "#ffd27a", "C": "#22e4ff",
              "c": "#cffbff", "k": "#06141a", "P": "#ff3df0", "E": "#79a85a", "Q": "#efe3cc", "q": "#a8977e",
              "w": "#ffffff"}
_ARROW = ["K...............", "KK..............", "KYK.............", "KYGK............", "KYGGK...........",
          "KYGGGK..........", "KYGGGGK.........", "KYGGGGGK........", "KYGGGGGGK.......", "KYGGGGGGGK......",
          "KYGGGGKKKKK.....", "KYGKGGK.........", "KYK.KGGK........", "KK...KGGK.......", "......KGGK......",
          ".......KK......."]
_HAND = ["....KK..........", "...KSSK.........", "...KSSK.........", "...KSSK.........", "...KSSKKK.......",
         "...KSSKSSKKK....", ".KKKSSKSSKSSKK..", "KSSKSSSSSSSSSK..", "KSSSSSSSSSSSSK..", ".KSSSSSSSSSSSK..",
         "..KSSSSSSSSSSK..", "..KsSSSSSSSSK...", "...KsSSSSSSSSK..", "...KKKKKKKKKK...", "...KDDDDDDDDK...",
         "...KKKKKKKKKK..."]
_WAND = ["................", "................", "................", "....K...........", "....KBK.........",
         ".....KBK........", "......KBK.......", ".......KBK......", "........KBK.....", ".........KBK....",
         "..........KBK...", "...........KBK..", "............KWK.", ".............KWK", "..............KK",
         "................"]
_WAND_STARS = [["..Y..", ".YWY.", "YWWWY", ".YWY.", "..Y.."], [".....", "..Y..", ".YWY.", "..Y..", "....."],
               [".....", ".....", "..W..", ".....", "....."], [".....", "..Y..", ".YWY.", "..Y..", "....."]]
_TORCH = ["................", "................", "................", ".FRRK...........", "..KBBK..........",
          "...KBBK.........", "....KBBK........", ".....KBBK.......", "......KBBK......", ".......KBBK.....",
          "........KBBK....", ".........KBK....", "..........K.....", "................", "................",
          "................"]
_FLAMES = [[".F..", "FOF.", "FROF"], ["F...", "FOF.", ".ROF"], [".F..", ".OF.", "FROF"]]


def _recolor(grid, m):
    return ["".join(m.get(ch, ch) for ch in row) for row in grid]


def _stamp(grid, patch, x0, y0):
    rows = [list(r) for r in grid]
    for y, row in enumerate(patch):
        for x, ch in enumerate(row):
            if ch != ".":
                rows[y0 + y][x0 + x] = ch
    return ["".join(r) for r in rows]


def _grid_img(grid):
    img = Image.new("RGBA", (16, 16))
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), hexc(CURSOR_PAL[ch]))
    return img.resize((32, 32), Image.NEAREST)


def _rune_ring(frame, frames=8):
    """32x32 violet reticle: a dashed ring that turns one step per frame, an inner ring, four ticks."""
    img = Image.new("RGBA", (32, 32))
    violet, pale, white = hexc("#8a5cff"), hexc("#d6caff"), hexc("#ffffff")
    turn = frame / frames * (2 * math.pi / 6)
    for i in range(360):
        a = math.radians(i)
        if int(((a - turn) % (2 * math.pi)) / (2 * math.pi) * 12) % 2 == 0:
            img.putpixel((int(round(16 + 12 * math.cos(a))) % 32, int(round(16 + 12 * math.sin(a))) % 32), violet)
        img.putpixel((int(round(16 + 6 * math.cos(a))), int(round(16 + 6 * math.sin(a)))), pale)
    for k in range(3):
        for x, y in ((16, 1 + k), (16, 29 + k), (1 + k, 16), (29 + k, 16)):
            img.putpixel((x, y), pale)
    img.putpixel((16, 16), white)
    return img


def _outlined(px):
    """16x16 grid from {(x, y): colour}, with a K outline on every empty cell touching a filled one (4-way), so
    diagonal tools stay straight 45-degree staircases."""
    g = [["."] * 16 for _ in range(16)]
    for (x, y), c in px.items():
        if 0 <= x < 16 and 0 <= y < 16: g[y][x] = c
    out = [r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] == "." and any(0 <= x+dx < 16 and 0 <= y+dy < 16 and g[y+dy][x+dx] != "." for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x] = "K"
    return ["".join(r) for r in out]


def _cursor_sword():
    p = {}
    for i in range(0, 10): p[(i, i)] = "W"
    for i in range(1, 10): p[(i - 1, i)] = "S"
    for k in range(-2, 3): p[(10 + k, 10 - k)] = "D"         # guard, perpendicular, centred on the blade end
    for i in range(11, 14): p[(i, i)] = "B"                 # grip
    p[(14, 14)] = "D"                                       # pommel
    return _outlined(p)


def _cursor_quill():
    p = {}
    # vane: a band along the diagonal, widest in the middle, on the lower-left side
    for s in range(0, 26):              # s = x + y
        w = [0,0,1,1,2,2,3,3,3,3,3,3,3,3,3,2,2,2,1,1,0,0,0,0,0,0][s]
        for d in range(0, w + 1):       # d = y - x
            if (s - d) % 2: continue
            x, y = (s - d) // 2, (s + d) // 2
            p[(x, y)] = "q" if d == 0 and s < 20 else "Q"
    for i in range(10, 15): p[(i, i)] = "q"                  # bare shaft
    p[(0, 0)] = "q"
    return _outlined(p)


def _cursor_pickaxe():
    """Handle from bottom-left up to the head; the head is a solid crescent bowing up-right, its points at the
    top-left (the hotspot) and the bottom-right."""
    p = {}
    for i in range(0, 9): p[(1 + i, 14 - i)] = "b" if i % 3 == 2 else "B"
    P0, C, P2 = (1.5, 2.0), (12.5, 2.5), (13.0, 13.5)
    for n in range(0, 201):
        t = n / 200.0
        x = (1-t)**2*P0[0] + 2*(1-t)*t*C[0] + t*t*P2[0]
        y = (1-t)**2*P0[1] + 2*(1-t)*t*C[1] + t*t*P2[1]
        r = 0.5 + 0.6 * math.sin(math.pi * t)        # thin points, thick middle
        for yy in range(int(y - 2), int(y + 3)):
            for xx in range(int(x - 2), int(x + 3)):
                if (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r:
                    # lighter on the outer (up-right) edge, shade on the inner edge
                    p[(xx, yy)] = "S" if (xx + 0.5 - x) - (yy + 0.5 - y) > -0.3 else "s"
    return _outlined(p)


def _cursor_frames():
    """id -> list of frames (first = still). Hover variants are '<id>_hover'."""
    neon = _recolor(_ARROW, {"K": "C", "Y": "k", "G": "k"})
    comet = _recolor(_ARROW, {"Y": "w", "G": "c", "K": "k"})
    out = {
        "cursor_gilded_arrow": [_grid_img(_ARROW)],
        "cursor_gauntlet": [_grid_img(_HAND)],
        "cursor_gauntlet_hover": [_grid_img(_recolor(_HAND, {"S": "G", "s": "D", "D": "Y"}))],
        "cursor_sword": [_grid_img(_cursor_sword())],
        "cursor_quill": [_grid_img(_cursor_quill())],
        "cursor_wand": [_grid_img(_stamp(_WAND, star, 0, 0)) for star in _WAND_STARS],
        "cursor_pickaxe": [_grid_img(_cursor_pickaxe())],
        "cursor_torch": [_grid_img(_stamp(_TORCH, f, 0, 0)) for f in _FLAMES],
        "cursor_glove": [_grid_img(_recolor(_HAND, {"S": "w", "s": "Q", "D": "E"}))],
        "cursor_neon_arrow": [_grid_img(neon)],
        "cursor_crosshair": [_grid_img([".......P........", ".......P........", ".......P........", "................",
                                        ".....PPPPP......", "....P.....P.....", "....P.....P.....", "PPP.P..w..P.PPP.",
                                        "....P.....P.....", "....P.....P.....", ".....PPPPP......", "................",
                                        ".......P........", ".......P........", ".......P........", "................"])],
        "cursor_comet": [_grid_img(comet)],
        "cursor_rune_ring": [_rune_ring(i) for i in range(8)],
    }
    return out


def cursors():
    """Art/Cursors/<cosmetic id>.png (32x32: 16x16 art at 2x), extra animation frames as <id>_f1, _f2, ... and
    hover variants as <id>_hover. CursorSkin (Game/UI/Fx) sets them as the hardware cursor. Sheet: out/cursors_sheet.png."""
    d = os.path.join(ART, "Cursors")
    os.makedirs(d, exist_ok=True)
    shown = []
    for cid, frames in _cursor_frames().items():
        for i, img in enumerate(frames):
            img.save(os.path.join(d, cid + ("" if i == 0 else "_f%d" % i) + ".png"))
        shown.append((cid, frames))
    os.makedirs(OUT, exist_ok=True)
    px, pad, cols = 96, 18, 7
    cell_w, cell_h = px * 2 + 30, px + 60
    rows = (len(shown) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * cell_w, 60 + rows * cell_h), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Cursors (32x32, shown at 3x; frames side by side)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (cid, frames) in enumerate(shown):
        x, y = pad + (i % cols) * cell_w, 60 + (i // cols) * cell_h
        for k, img in enumerate(frames[:2]):
            sheet.alpha_composite(tile(img, px - 24), (x + k * (px + 4), y))
        dr.text((x, y + px + 4), cid.replace("cursor_", "") + ("  x%d" % len(frames) if len(frames) > 1 else ""),
                font=font(12), fill=hexc("#a8977e"))
    path = os.path.join(OUT, "cursors_sheet.png")
    sheet.save(path)
    print(path)


# ---------------------------------------------------------------- button sprites

# Corner cuts per radius: pixels removed on each side of the k-th row from the top/bottom.
_CUT = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1]}


def _mask(w, h, r, x0=0, y0=0):
    """Pixels of a w x h rounded rectangle at (x0, y0), with pixel-art corners of radius r."""
    cut = _CUT[r]
    out = set()
    for y in range(h):
        k = min(y, h - 1 - y)
        c = cut[k] if k < len(cut) else 0
        for x in range(c, w - c):
            out.add((x0 + x, y0 + y))
    return out


def _depths(mask):
    """Distance in pixels from the shape's edge (0 = outline), by repeated 4-neighbour erosion."""
    depth, cur, d = {}, set(mask), 0
    while cur:
        edge = {(x, y) for (x, y) in cur if any(n not in cur for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
        for p in edge:
            depth[p] = d
        cur -= edge
        d += 1
    return depth


def _g(v, a=255):
    """Grey for sprites the USS tints (white x tint = the theme colour)."""
    v = max(0, min(255, int(round(255 * v))))
    return (v, v, v, a)


def _c(hx, a=1.0):
    return hexc(hx, int(round(255 * a)))


def _paint(w, h, depth, colour):
    img = Image.new("RGBA", (w, h))
    for (x, y), d in depth.items():
        c = colour(x, y, d)
        if c is not None and 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    return img


def btn_gilded(primary):
    """Gold plaque: bright top edge, engraved inner line, a 2px lip. Tinted by the theme's gold in USS.
    Plain: only the trim (the face is the element's background colour)."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 2))

    def col(x, y, d):
        if d == 0:
            return _g(0.22)
        if y >= h - 3:
            return _g(0.5 if primary else 0.55)
        if not primary and d >= 2 and not (d == 2 or y == h - 4):
            return None
        if y == 1:
            return _g(1.0)
        if x == 1:
            return _g(0.92)
        if x == w - 2 or y == h - 4:
            return _g(0.62)
        if d == 2:  # engraved line around the face
            return _g(0.95) if (y == 3 or x == 3) else _g(0.66)
        return _g(0.8)
    return _paint(w, h, dep, col)


def btn_shine(primary):
    """Glossy gold: a light upper half and a deeper lower half, a specular glint, a 2px lip."""
    w, h = 24, 16
    dep = _depths(_mask(w, h, 3))

    def col(x, y, d):
        if d == 0:
            return _g(0.25)
        if y >= h - 3:
            return _g(0.5)
        if not primary:
            return _g(1.0) if d == 1 and y < h // 2 else _g(0.7) if d == 1 else None
        if (x, y) in ((3, 2), (4, 2), (3, 3)):
            return _g(1.0)
        if y == 1:
            return _g(1.0)
        if x == w - 2:
            return _g(0.62)
        return _g(0.97) if y < h // 2 else _g(0.76)
    return _paint(w, h, dep, col)


def btn_stone(primary):
    """Chiselled block: lit top-left bevel, dark 3px base, a chipped corner and a hairline crack.
    Tinted in USS (main: the text colour, plain: the dim text colour) so it follows the theme."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 1))
    marks = {(w - 3, 1): 0.45, (w - 2, 2): 0.3, (w - 3, 2): 0.55, (3, h - 6): 0.34, (4, h - 7): 0.34, (4, h - 6): 0.45,
             (2, 3): 0.62, (w - 4, 4): 0.48, (5, 2): 0.7}

    def col(x, y, d):
        if d == 0:
            return _g(0.12)
        if (x, y) in marks:
            return _g(marks[(x, y)])
        if y >= h - 4:
            return _g(0.3 if y < h - 2 else 0.22)
        if y == 1:
            return _g(0.85)
        if y == 2 or x == 1:
            return _g(0.72)
        if x == w - 2:
            return _g(0.38)
        return _g(0.55)
    return _paint(w, h, dep, col)


def btn_wax(primary):
    """Main: a red wax seal with an embossed ring, a glossy streak and two drips. Plain: a dark tag tied with red cord."""
    w, h = 26, 17
    body = _mask(w, 15, 4)
    if primary:
        body |= {(4, 15), (4, 16), (w - 6, 15)}
    dep = _depths(body)

    def col(x, y, d):
        if not primary:
            if d == 0:
                return _c("#a8352d")
            if d == 1:
                return _c("#4a1f1c")
            if d == 2:
                return _c("#6e211c")
            return _c("#24120f")
        if d == 0:
            return _c("#5a1a16")
        if y >= 13:
            return _c("#7a2620")
        if y == 1 and 4 <= x <= 8:
            return _c("#f08a80")
        if y == 1 or (x == 1 and y < 8):
            return _c("#c2483f")
        if d == 3:  # embossed ring: dark above, lit below
            return _c("#8a2a24") if y <= 4 or x <= 4 else _c("#d0554a")
        return _c("#a8352d")
    return _paint(w, h, dep, col)


def btn_scroll(primary):
    """A parchment strip between two rolled ends (the plain button stays an inked link, no sprite)."""
    w, h = 30, 16
    img = Image.new("RGBA", (w, h))
    line, face = _c("#5e4a2c"), _c("#e9d8b0")
    for x in range(5, w - 5):  # the strip
        img.putpixel((x, 1), line)
        img.putpixel((x, 2), _c("#f7ecd2"))
        for y in range(3, 12):
            img.putpixel((x, y), face)
        img.putpixel((x, 12), _c("#cdb68c"))
        img.putpixel((x, 13), _c("#a8885a"))
        img.putpixel((x, 14), line)
    shades = ["#5e4a2c", "#a8885a", "#d8c49a", "#f4e6c4", "#c9ad7c", "#7a5c34"]
    for i, hx in enumerate(shades):  # rolls, lit from the left
        for y in range(0, h):
            edge = y in (0, h - 1)
            for x in (i, w - 6 + i):
                if edge and i in (0, 5):
                    continue
                img.putpixel((x, y), line if edge or i == 0 else _c(hx))
    for x in (w - 1,):
        for y in range(1, h - 1):
            img.putpixel((x, y), line)
    for x, y in ((2, 2), (w - 4, 2)):  # the curl
        img.putpixel((x, y), line)
        img.putpixel((x + 1, y + 1), line)
    return img


def btn_iron(primary):
    """Steel plate with a rivet in each corner, lit from above, with a 2px lip. Plain: darker iron."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 0))
    p = {"hi": "#b0b9c3", "side": "#9aa3ad", "face": "#6b747e", "low": "#5a636d", "right": "#4a525b", "lip": "#3c434b",
         "r1": "#e4eaf0", "r2": "#a9b3be", "r3": "#2a3038"} if primary else \
        {"hi": "#6b747e", "side": "#5a636d", "face": "#3c434b", "low": "#333a41", "right": "#2a3038", "lip": "#22272d",
         "r1": "#a9b3be", "r2": "#6b747e", "r3": "#14171b"}
    rivets = {}
    for rx, ry in ((3, 3), (w - 5, 3), (3, h - 6), (w - 5, h - 6)):
        rivets[(rx, ry)], rivets[(rx + 1, ry)], rivets[(rx, ry + 1)], rivets[(rx + 1, ry + 1)] = "r1", "r2", "r2", "r3"

    def col(x, y, d):
        if d == 0:
            return _c("#1b1f24")
        if (x, y) in rivets:
            return _c(p[rivets[(x, y)]])
        if y >= h - 3:
            return _c(p["lip"])
        if y == 1:
            return _c(p["hi"])
        if x == 1:
            return _c(p["side"])
        if x == w - 2:
            return _c(p["right"])
        if y == h - 4:
            return _c(p["low"])
        return _c(p["face"])
    return _paint(w, h, dep, col)


def btn_rune(primary):
    """Arcane plate: a violet outline with a soft halo, a dark inner line and a rune scratched in each corner.
    Plain: the same frame over an empty face."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 2))
    glyphs = {(3, 3), (3, 4), (4, 3), (5, 4),  (w - 4, 3), (w - 5, 4), (w - 4, 5),
              (3, h - 4), (4, h - 5), (5, h - 4),  (w - 4, h - 4), (w - 4, h - 5), (w - 5, h - 4)}

    def col(x, y, d):
        if d == 0:
            return _c("#8a5cff", 0.35)
        if d == 1:
            return _c("#a888ff")
        if (x, y) in glyphs:
            return _c("#c9b8ff", 0.85)
        if d == 2:
            return _c("#3d2a80")
        return _c("#1a1630") if primary else _c("#1a1630", 0.35)
    return _paint(w, h, dep, col)


def _tube(w, h, r, glow, core, fill=None):
    """Neon tube: an outer glow, a hot pale core line and an inner glow, with an optional face."""
    dep = _depths(_mask(w, h, r))

    def col(x, y, d):
        if d == 0:
            return _c(glow, 0.22)
        if d == 1:
            return _c(glow, 0.55)
        if d == 2:
            return _c(core)
        if d == 3:
            return _c(glow, 0.85) if fill is None else _c(glow)
        if fill is not None:
            return _c(fill)
        return _c(glow, 0.3) if d == 4 else None
    return _paint(w, h, dep, col)


def btn_neon_outline(primary):
    return _tube(24, 14, 3, "#22e4ff", "#cffbff") if primary else _tube(24, 14, 3, "#ff3df0", "#ffd0fb")


def btn_neon_fill(primary):
    """Main: a solid magenta pill with a lit top and a halo. Plain: an empty magenta tube."""
    if not primary:
        return _tube(24, 14, 5, "#ff3df0", "#ffd0fb")
    w, h = 24, 14
    dep = _depths(_mask(w, h, 5))

    def col(x, y, d):
        if d == 0:
            return _c("#ff3df0", 0.3)
        if d == 1:
            return _c("#ff8cf6")
        if y == 2:
            return _c("#ffc2fa")
        if y == h - 3:
            return _c("#d12bc4")
        return _c("#ff3df0")
    return _paint(w, h, dep, col)


def btn_neon_trail(primary):
    """Dark glass with a dim cyan tube and a bright connector at each corner (the light runs on it: CosmeticFx)."""
    w, h, r = 24, 14, 3
    dep = _depths(_mask(w, h, r))
    lights = {(r, 0), (0, r), (w - 1 - r, 0), (w - 1, r), (r, h - 1), (0, h - 1 - r), (w - 1 - r, h - 1), (w - 1, h - 1 - r)}

    def col(x, y, d):
        if d == 0:
            return _c("#22e4ff") if (x, y) in lights else _c("#1d4a55" if primary else "#163a44")
        if d == 1:
            return _c("#0f2a33") if y == 1 else _c("#0a1d24")
        return _c("#06141a")
    return _paint(w, h, dep, col)


def btn_glitch(primary):
    """Black slab with clipped corners and a white frame torn into pink and cyan copies (chromatic split)."""
    w, h = 26, 14
    body = {(x, y) for x in range(1, w - 1) for y in range(h) if (x - 1) + y >= 2 and (w - 2 - x) + (h - 1 - y) >= 2}
    dep = _depths(body)
    frame = "#ffffff" if primary else "#a8977e"
    img = Image.new("RGBA", (w, h))
    for (x, y), d in dep.items():
        img.putpixel((x, y), _c("#0d0b09"))
    for (x, y), d in dep.items():
        if d == 0:
            for dx, hx in ((-1, "#ff3df0"), (1, "#22e4ff")):
                if 0 <= x + dx < w and dep.get((x + dx, y), 0) != 0:
                    img.putpixel((x + dx, y), _c(hx))
    for (x, y), d in dep.items():
        if d == 0:
            img.putpixel((x, y), _c(frame))
    for x, y in ((4, 0), (5, 0), (w - 6, h - 1), (w - 7, h - 1)):  # torn spots
        img.putpixel((x, y), _c("#ff3df0"))
    img.putpixel((2, 5), _c("#22e4ff", 0.8))
    img.putpixel((w - 3, 8), _c("#ff3df0", 0.8))
    return img


def btn_pixel(primary):
    """8-bit block: black outline with stepped corners, 2px highlight and 2px shadow. Main green, plain steel blue."""
    w, h = 20, 14
    dep = _depths(_mask(w, h, 2))
    p = ("#0f1a08", "#c4e39c", "#a8d07e", "#79a85a", "#4a6e34") if primary else ("#0a1422", "#d4e4f4", "#a9c3e0", "#6489b3", "#3f5f85")

    def col(x, y, d):
        if d == 0:
            return _c(p[0])
        if y >= h - 3 or x == w - 2:
            return _c(p[4])
        if y == 1 and x <= 3:
            return _c(p[1])
        if y in (1, 2) or x == 1:
            return _c(p[2])
        return _c(p[3])
    return _paint(w, h, dep, col)


# id -> draw fn, 9-slice borders (left, top, right, bottom, at 1x), and for the preview sheet only: tint
# (main, plain; None = drawn in colour), text colours, plain face colour. The USS rules ("Button cosmetics")
# use the same slices.
BUTTONS = {
    "button_gilded": (btn_gilded, (5, 5, 5, 6), ("#d9ad55", "#d9ad55"), ("#1c1408", "#f3cd75"), "#312922"),
    "button_wax_seal": (btn_wax, (7, 5, 7, 7), None, ("#ffd9d4", "#e0675e"), None),
    "button_stone": (btn_stone, (5, 4, 5, 6), ("#efe3cc", "#a8977e"), ("#0d0b09", "#efe3cc"), None),
    "button_scroll": (btn_scroll, (7, 4, 7, 5), None, ("#3a2c1b", "#d9ad55"), None),
    "button_iron": (btn_iron, (6, 5, 6, 6), None, ("#eef3f8", "#a9c3e0"), None),
    "button_rune": (btn_rune, (5, 5, 5, 5), None, ("#d6caff", "#d6caff"), None),
    "button_neon_outline": (btn_neon_outline, (5, 5, 5, 5), None, ("#cffbff", "#ffd0fb"), None),
    "button_neon_fill": (btn_neon_fill, (6, 5, 6, 5), None, ("#2a0026", "#ff8cf6"), None),
    "button_neon_trail": (btn_neon_trail, (5, 5, 5, 5), None, ("#fff0c4", "#cffbff"), None),
    "button_glitch": (btn_glitch, (5, 4, 5, 4), None, ("#efe3cc", "#efe3cc"), None),
    "button_pixel": (btn_pixel, (5, 5, 5, 6), None, ("#0f1a08", "#0a1422"), None),
    "button_shine": (btn_shine, (6, 8, 6, 5), ("#d9ad55", "#d9ad55"), ("#1c1408", "#f3cd75"), "#312922"),
}


def _hover(img):
    """Hover: every colour a fifth brighter (multiplied, so dark faces stay dark and lit edges glow; alpha kept)."""
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3]:
                px[x, y] = tuple(min(255, int(v * 1.2 + 6)) for v in p[:3]) + (p[3],)
    return out


def _pressed(img):
    """Pressed: one pixel lower (the lip disappears) and a touch darker."""
    out = Image.new("RGBA", img.size)
    out.paste(img.crop((0, 0, img.width, img.height - 1)), (0, 1))
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if px[x, y][3]:
                px[x, y] = shade(px[x, y], 0.92)
    return out


def _nine(img, sl, w, h, s=2):
    """9-slice img to w x h at scale s, the way UI Toolkit draws -unity-slice-* (for the preview sheet)."""
    l, t, r, b = sl
    W, H = img.size
    xs, ys = [0, l, W - r, W], [0, t, H - b, H]
    dx, dy = [0, l * s, w - r * s, w], [0, t * s, h - b * s, h]
    out = Image.new("RGBA", (w, h))
    for j in range(3):
        for i in range(3):
            part = img.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            size = (max(1, dx[i + 1] - dx[i]), max(1, dy[j + 1] - dy[j]))
            out.alpha_composite(part.resize(size, Image.NEAREST), (dx[i], dy[j]))
    return out


def _tint(img, hx):
    if hx is None:
        return img
    t = hexc(hx)
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            px[x, y] = (p[0] * t[0] // 255, p[1] * t[1] // 255, p[2] * t[2] // 255, p[3])
    return out


def buttons():
    """Art/Buttons/<cosmetic id>_<primary|plain>[_hover|_pressed].png: 9-sliced pixel sprites for the Button
    cosmetics (USS draws them at 2x with -unity-slice-*). Sheet: out/buttons_sheet.png, every style at 2x."""
    d = os.path.join(ART, "Buttons")
    os.makedirs(d, exist_ok=True)
    rows = []
    for bid, (fn, sl, tint, text, plain_bg) in BUTTONS.items():
        made = {}
        for kind in ("primary", "plain"):
            if bid == "button_scroll" and kind == "plain":
                continue  # an inked link: text only
            base = fn(kind == "primary")
            for state, img in (("", base), ("_hover", _hover(base)), ("_pressed", _pressed(base))):
                img.save(os.path.join(d, "%s_%s%s.png" % (bid, kind, state)))
                made[kind + state] = img
        rows.append((bid, made, sl, tint, text, plain_bg))

    os.makedirs(OUT, exist_ok=True)
    bw, bh, gap, pad, label_w = 132, 38, 16, 20, 150
    cols = [("primary", "Chop"), ("primary_hover", "Hover"), ("primary_pressed", "Pressed"), ("plain", "Sell all"), ("plain_hover", "Hover")]
    sheet = Image.new("RGBA", (label_w + len(cols) * (bw + gap) + pad, 64 + len(rows) * (bh + 22)), hexc("#1c1815"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 18), "Button cosmetics (UI size: sprites 9-sliced at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    f = font(14, True)
    for r, (bid, made, sl, tint, text, plain_bg) in enumerate(rows):
        y = 64 + r * (bh + 22)
        dr.text((pad, y + 10), bid.replace("button_", ""), font=font(14), fill=hexc("#a8977e"))
        for c, (key, label) in enumerate(cols):
            x = label_w + c * (bw + gap)
            primary = key.startswith("primary")
            pressed = key.endswith("pressed")
            if key in made:
                if not primary and plain_bg:
                    ImageDraw.Draw(sheet).rounded_rectangle([x, y, x + bw - 1, y + bh - 1], radius=4, fill=hexc(plain_bg))
                img = _tint(made[key], tint[0 if primary else 1] if tint else None)
                sheet.alpha_composite(_nine(img, sl, bw, bh), (x, y))
                ty = y + bh // 2 - 10 + (2 if pressed else 0)
            else:  # scroll's plain button: an underlined link
                dr.line([x + 30, y + bh - 9, x + bw - 30, y + bh - 9], fill=hexc("#8a6a2c"))
                ty = y + bh // 2 - 10
            tw = dr.textlength(label, font=f)
            dr.text((x + (bw - tw) / 2, ty), label, font=f, fill=hexc(text[0 if primary else 1]))
    path = os.path.join(OUT, "buttons_sheet.png")
    sheet.save(path)
    print(path)


def contact_sheet(sprites, px=96, cols=8):
    """Every sprite at 3x on UI tiles, grouped by folder -> Tools/ArtGen/out/contact_sheet.png"""
    os.makedirs(OUT, exist_ok=True)
    groups = []
    for folder, sid, img in sprites:
        if not groups or groups[-1][0] != folder:
            groups.append((folder, []))
        groups[-1][1].append((sid, img))
    cell_w, cell_h, pad = px + 24 + 14, px + 24 + 30, 18
    rows = sum((len(g[1]) + cols - 1) // cols for g in groups)
    w = pad * 2 + cols * cell_w
    h = 60 + rows * cell_h + len(groups) * 34 + pad
    sheet = Image.new("RGBA", (w, h), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Rovlem Idle art (pixel 32x32, shown at 3x)", font=font(22, True), fill=hexc("#d9ad55"))
    y = 60
    for folder, items in groups:
        d.text((pad, y), folder.upper(), font=font(14, True), fill=hexc("#d9ad55"))
        y += 26
        for i, (sid, img) in enumerate(items):
            x = pad + (i % cols) * cell_w
            if i and i % cols == 0:
                y += cell_h
            sheet.alpha_composite(tile(img, px), (x, y))
            d.text((x + 2, y + px + 27), sid, font=font(12), fill=hexc("#a8977e"))
        y += cell_h + 8
    path = os.path.join(OUT, "contact_sheet.png")
    sheet.save(path)
    print(path)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sample"
    if cmd == "sample":
        sample_sheet()
    elif cmd == "backgrounds":
        backgrounds()
    elif cmd == "cursors":
        cursors()
    elif cmd == "buttons":
        buttons()
    elif cmd == "build":
        build(sys.argv[2] if len(sys.argv) > 2 else "pixel")
    else:
        print(__doc__)
