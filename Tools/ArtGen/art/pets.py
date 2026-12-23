"""Pets (32x32 critters, facing left)"""

from .core import hexc, shade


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


def icon_medal():
    """A gold medal with a star, on a blue ribbon: proficiency (its small version is Ui/icon_proficiency)."""
    import math
    blue, gold = hexc("#6489b3"), hexc("#e2b23f")
    star = [(0.5 + r * math.sin(i * math.pi / 5), 0.65 - r * math.cos(i * math.pi / 5)) for i in range(10) for r in [0.17 if i % 2 == 0 else 0.075]]

    def draw(c):
        c.poly([(0.16, 0.06), (0.36, 0.06), (0.58, 0.42), (0.40, 0.46)], blue)
        c.poly([(0.84, 0.06), (0.64, 0.06), (0.42, 0.42), (0.60, 0.46)], shade(blue, 0.8))
        c.poly([(0.22, 0.06), (0.28, 0.06), (0.50, 0.42), (0.45, 0.44)], shade(blue, 1.35))
        c.circle(0.5, 0.65, 0.30, shade(gold, 0.62))
        c.circle(0.5, 0.65, 0.25, gold)
        c.circle(0.46, 0.60, 0.16, shade(gold, 1.15))
        c.poly(star, hexc("#fff0c4"))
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
