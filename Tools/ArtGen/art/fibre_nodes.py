"""The node sprites of the places the robes' materials come from (ContentDb.Skills.cs: Foraging's five and Fishing's clam bed).
Their scenes are living_forage_fibres.py, forage_fibres.py and fish_strip.py."""

from .core import hexc, shade

SH = (0, 0, 0, 70)


def thistle_patch(c):  # purple heads, one gone to down
    stem, head, down = hexc("#5c8a44"), hexc("#a85ad0"), hexc("#f2ecdc")
    c.ellipse(0.06, 0.82, 0.94, 0.96, SH)
    c.ellipse(0.10, 0.82, 0.90, 0.94, hexc("#5a7a34"))
    for x, y, lean, soft in ((0.24, 0.40, -0.04, 0), (0.78, 0.36, 0.05, 0), (0.52, 0.22, 0.0, 1)):
        c.line([(x - lean, 0.88), (x, y + 0.10)], shade(stem, 0.8), 0.045)
        for s, q in ((-1, 0.62), (1, 0.70), (-1, 0.80)):  # spiny leaves
            c.poly([(x, q), (x + s * 0.17, q - 0.12), (x + s * 0.10, q - 0.01), (x + s * 0.02, q + 0.06)], stem if s < 0 else shade(stem, 1.2))
        if soft:
            c.circle(x, y, 0.17, shade(down, 0.8))
            c.circle(x - 0.01, y - 0.02, 0.145, down)
            c.circle(x - 0.05, y - 0.06, 0.05, hexc("#ffffff"))
            c.ellipse(x - 0.06, y + 0.10, x + 0.06, y + 0.20, stem)
        else:
            c.poly([(x - 0.13, y - 0.12), (x - 0.06, y - 0.08), (x, y - 0.16), (x + 0.06, y - 0.08), (x + 0.13, y - 0.12), (x + 0.07, y + 0.04), (x - 0.07, y + 0.04)], head)
            c.line([(x - 0.05, y - 0.06), (x - 0.03, y + 0.02)], shade(head, 1.4), 0.03)
            c.ellipse(x - 0.09, y, x + 0.09, y + 0.15, stem)
            c.ellipse(x - 0.07, y + 0.01, x, y + 0.09, shade(stem, 1.3))
    for x, y in ((0.80, 0.12), (0.92, 0.22), (0.70, 0.04)):  # some of it on the wind
        c.circle(x, y, 0.025, down)


def lotus_pond(c):  # a pink lotus over its pads
    water, pad, pink = hexc("#3a8aa0"), hexc("#4f9a50"), hexc("#f08ab8")
    c.ellipse(0.02, 0.44, 0.98, 0.98, shade(water, 0.7))
    c.ellipse(0.04, 0.44, 0.96, 0.94, water)
    c.ellipse(0.16, 0.52, 0.84, 0.80, shade(water, 1.15))
    for x, y, r in ((0.24, 0.66, 0.17), (0.78, 0.62, 0.15), (0.56, 0.84, 0.18)):
        c.ellipse(x - r, y - r * 0.44, x + r, y + r * 0.5, shade(pad, 0.7))
        c.ellipse(x - r, y - r * 0.5, x + r, y + r * 0.4, pad)
        c.poly([(x, y), (x + r, y - r * 0.4), (x + r, y + r * 0.1)], water)
        c.line([(x - r * 0.7, y - r * 0.1), (x, y)], shade(pad, 1.35), 0.02)
    c.line([(0.50, 0.74), (0.49, 0.48)], shade(pad, 0.8), 0.04)
    for dx, h, w, f in ((-0.30, 0.20, 0.10, 0.75), (0.30, 0.20, 0.10, 0.7), (-0.19, 0.34, 0.10, 0.9), (0.19, 0.34, 0.10, 0.85), (0.0, 0.42, 0.11, 1.0)):  # petals
        c.poly([(0.49, 0.54), (0.49 + dx - w, 0.54 - h * 0.6), (0.49 + dx * 1.05, 0.54 - h), (0.49 + dx + w, 0.54 - h * 0.6)], shade(pink, f))
    c.poly([(0.46, 0.46), (0.42, 0.28), (0.48, 0.15), (0.49, 0.40)], shade(pink, 1.5))
    c.ellipse(0.42, 0.44, 0.56, 0.54, hexc("#ffd860"))


def moth_cocoons(c):  # silk cocoons hung from a bough, a moth beside them
    bark, silk, leaf = hexc("#6a4a34"), hexc("#f0b8c8"), hexc("#4f8a4a")
    c.line([(0.02, 0.22), (0.30, 0.14), (0.62, 0.18), (0.98, 0.08)], shade(bark, 0.75), 0.10)
    c.line([(0.02, 0.20), (0.30, 0.12), (0.62, 0.16), (0.98, 0.06)], shade(bark, 1.2), 0.035)
    for x, y in ((0.10, 0.12), (0.44, 0.06), (0.80, 0.04)):
        c.ellipse(x - 0.10, y - 0.05, x + 0.10, y + 0.07, leaf)
        c.ellipse(x - 0.07, y - 0.04, x + 0.03, y + 0.01, shade(leaf, 1.35))
    for x, y, h in ((0.22, 0.28, 0.42), (0.50, 0.32, 0.50), (0.76, 0.24, 0.36)):
        c.line([(x, 0.14), (x, y + 0.02)], shade(silk, 1.3), 0.025)
        c.ellipse(x - 0.115, y, x + 0.115, y + h, shade(silk, 0.72))
        c.ellipse(x - 0.115, y, x + 0.075, y + h - 0.03, silk)
        c.ellipse(x - 0.075, y + 0.05, x - 0.005, y + h * 0.5, shade(silk, 1.6))
        for q in (0.40, 0.60, 0.78):
            c.line([(x - 0.09, y + h * q), (x + 0.09, y + h * q - 0.03)], shade(silk, 0.8), 0.018)
    wing = hexc("#c8a0e8")
    c.poly([(0.78, 0.80), (0.60, 0.66), (0.62, 0.84), (0.70, 0.92)], wing)
    c.poly([(0.78, 0.80), (0.96, 0.66), (0.94, 0.84), (0.86, 0.92)], shade(wing, 0.85))
    c.circle(0.68, 0.76, 0.025, hexc("#ffe890"))
    c.circle(0.88, 0.76, 0.025, hexc("#ffe890"))
    c.ellipse(0.755, 0.70, 0.805, 0.92, hexc("#5a3e6a"))


def nightbloom_dell(c):  # white blooms open under a moon
    leaf, bloom = hexc("#2f5a6a"), hexc("#dfe6ff")
    c.ellipse(0.06, 0.82, 0.94, 0.96, SH)
    c.circle(0.80, 0.16, 0.12, hexc("#f4f0d0"))
    c.circle(0.85, 0.13, 0.10, (0, 0, 0, 0))
    c.ellipse(0.08, 0.80, 0.92, 0.94, hexc("#2a4a50"))
    for x, y, r in ((0.24, 0.52, 0.15), (0.76, 0.56, 0.14), (0.49, 0.34, 0.20)):
        c.line([(x, 0.88), (x, y)], leaf, 0.045)
        for s in (-1, 1):
            c.poly([(x, 0.80), (x + s * 0.15, 0.66), (x + s * 0.09, 0.80), (x, 0.86)], shade(leaf, 1.25 if s < 0 else 0.9))
        c.circle(x, y, r * 1.18, (150, 170, 255, 70))
        for px, py in ((-1, -0.15), (1, -0.15), (-0.62, 0.72), (0.62, 0.72), (0, -1)):  # five petals
            c.ellipse(x + px * r * 0.62 - r * 0.5, y + py * r * 0.62 - r * 0.5, x + px * r * 0.62 + r * 0.5, y + py * r * 0.62 + r * 0.5,
                      shade(bloom, 0.82) if px > 0 else bloom)
        c.circle(x, y, r * 0.34, hexc("#8a7af0"))
        c.circle(x, y, r * 0.17, hexc("#fff4a0"))


def rift_cocoons(c):  # star-blue cocoons in a crystal tree
    tree, silk = hexc("#6a5cc0"), hexc("#7ad8f0")
    c.ellipse(0.14, 0.86, 0.86, 0.97, SH)
    c.ellipse(0.18, 0.84, 0.82, 0.94, hexc("#4a3c8a"))
    c.poly([(0.42, 0.90), (0.47, 0.34), (0.44, 0.06), (0.54, 0.30), (0.60, 0.90)], tree)
    c.poly([(0.52, 0.90), (0.51, 0.34), (0.54, 0.30), (0.60, 0.90)], shade(tree, 0.65))
    for pts in ([(0.48, 0.42), (0.28, 0.26), (0.08, 0.22)], [(0.30, 0.27), (0.22, 0.08)], [(0.52, 0.36), (0.72, 0.18), (0.92, 0.18)], [(0.72, 0.18), (0.76, 0.03)]):
        c.line(pts, shade(tree, 1.15), 0.05)
    for x, y, h in ((0.16, 0.26, 0.36), (0.82, 0.22, 0.42), (0.34, 0.36, 0.30)):
        c.ellipse(x - 0.15, y - 0.04, x + 0.15, y + h + 0.05, (120, 220, 255, 60))
        c.ellipse(x - 0.10, y, x + 0.10, y + h, shade(silk, 0.62))
        c.ellipse(x - 0.10, y, x + 0.06, y + h - 0.03, silk)
        c.ellipse(x - 0.06, y + 0.04, x, y + h * 0.45, hexc("#f0fcff"))
        c.line([(x - 0.07, y + h * 0.62), (x + 0.07, y + h * 0.56)], shade(silk, 0.75), 0.018)
    for x, y in ((0.64, 0.66), (0.10, 0.74), (0.62, 0.10), (0.94, 0.72)):
        c.rect(x - 0.014, y - 0.045, x + 0.014, y + 0.045, hexc("#ffffff"))
        c.rect(x - 0.045, y - 0.014, x + 0.045, y + 0.014, hexc("#ffffff"))


def spot_clam_bed(c):  # a great clam half open on a rock, its golden beard hanging
    water, rock, shell, gold = hexc("#2f8aa0"), hexc("#6a6c78"), hexc("#d8c4b4"), hexc("#f0c050")
    c.ellipse(0.02, 0.50, 0.98, 0.98, shade(water, 0.7))
    c.ellipse(0.04, 0.50, 0.96, 0.94, water)
    c.poly([(0.10, 0.86), (0.16, 0.68), (0.34, 0.60), (0.70, 0.60), (0.86, 0.70), (0.92, 0.86)], rock)
    c.poly([(0.66, 0.60), (0.86, 0.70), (0.92, 0.86), (0.72, 0.86)], shade(rock, 0.7))
    c.line([(0.06, 0.87), (0.94, 0.87)], hexc("#d8f2f4"), 0.035)
    c.poly([(0.14, 0.44), (0.20, 0.18), (0.38, 0.06), (0.62, 0.06), (0.80, 0.18), (0.86, 0.44)], shell)  # the lid, thrown back
    for x0, x1 in ((0.30, 0.22), (0.43, 0.40), (0.57, 0.60), (0.70, 0.78)):
        c.line([(0.5 + (x0 - 0.5) * 0.6, 0.42), (x1, 0.14 if 0.3 < x1 < 0.7 else 0.24)], shade(shell, 0.72), 0.03)
    c.line([(0.22, 0.20), (0.38, 0.09), (0.60, 0.09)], shade(shell, 1.6), 0.03)
    c.ellipse(0.14, 0.34, 0.86, 0.60, hexc("#7a3a78"))  # inside
    c.ellipse(0.20, 0.42, 0.80, 0.58, hexc("#d87ab0"))
    c.circle(0.50, 0.44, 0.075, hexc("#fff8f0"))
    c.circle(0.48, 0.42, 0.03, hexc("#ffffff"))
    c.poly([(0.10, 0.50), (0.24, 0.55), (0.38, 0.52), (0.50, 0.56), (0.62, 0.52), (0.76, 0.55), (0.90, 0.50), (0.80, 0.68), (0.62, 0.76), (0.38, 0.76), (0.20, 0.68)], shade(shell, 0.9))
    for x in (0.32, 0.50, 0.68):
        c.line([(x, 0.57), (0.5 + (x - 0.5) * 0.6, 0.74)], shade(shell, 0.65), 0.03)
    for x, y in ((0.40, 0.92), (0.47, 0.97), (0.54, 0.93), (0.61, 0.90)):  # the beard
        c.line([(0.50, 0.74), (x, y)], gold if x < 0.5 else shade(gold, 0.85), 0.035)


SUBJECTS = {n: ("Nodes", globals()[n]) for n in ("thistle_patch", "lotus_pond", "moth_cocoons", "nightbloom_dell", "rift_cocoons", "spot_clam_bed")}
