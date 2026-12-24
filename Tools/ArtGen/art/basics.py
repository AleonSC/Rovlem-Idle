"""Subjects"""

import math

from .core import hexc, shade
from . import arms, look_weapons, outfit_art, wardrobe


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


def player():
    """The portrait: the current outfit, floating hands and the look weapon."""
    skin = hexc("#e0b48e")

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        outfit_art.front(c)
        arms.front_rest(c, skin)
        look_weapons.front(c)
        if wardrobe.WEAPON[0] != "none":
            arms.front_grip(c, look_weapons.grip(), skin)
    return draw
