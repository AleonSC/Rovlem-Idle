"""Subjects"""

import math

from .core import hexc, shade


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
