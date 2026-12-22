"""Small goods for the Trading Post's stalls (living_market.py), drawn at the scene's own scale. Each: draw(p, x, y, k), x its middle, y what it sits on."""

from .living_pages import mix, mul


def ball(col, leaf=None, r=3):
    def f(p, x, y, k=1):
        p.ell(x - r, y - 2 * r, x + r, y, mul(col, 0.62 * k))
        p.ell(x - r, y - 2 * r, x + r - 1, y - 1, mul(col, k))
        p.dot(x - 1, y - 2 * r + 2, mix(mul(col, k), "#ffffff", 0.6 * k))
        if leaf:
            p.line([(x, y - 2 * r), (x + 1, y - 2 * r - 1)], mul(leaf, k))
    return f


def pumpkin(p, x, y, k=1):
    p.ell(x - 6, y - 9, x + 6, y, mul("#b85a1c", k))
    for dx, col in ((-4, "#e88a30"), (0, "#f49c3c"), (4, "#d87424")):
        p.ell(x + dx - 2, y - 9, x + dx + 2, y - 1, mul(col, k))
    p.line([(x, y - 10), (x + 1, y - 12)], mul("#5c8a34", k), w=2)


def cabbage(p, x, y, k=1):
    p.ell(x - 5, y - 8, x + 5, y, mul("#4c8a40", k))
    p.ell(x - 3, y - 8, x + 4, y - 2, mul("#8cc868", k))
    p.line([(x, y - 7), (x, y - 1)], mul("#d0f0a8", k))
    p.line([(x - 3, y - 5), (x, y - 3), (x + 3, y - 6)], mul("#d0f0a8", k))


def fish(back, belly):
    def f(p, x, y, k=1):
        p.poly([(x + 5, y - 3), (x + 9, y - 6), (x + 9, y)], mul(back, 0.8 * k))
        p.ell(x - 7, y - 6, x + 6, y, mul(belly, k))
        p.ell(x - 6, y - 6, x + 5, y - 3, mul(back, k))
        p.dot(x - 5, y - 3, "#141018")
        p.line([(x - 3, y - 5), (x + 2, y - 5)], mix(mul(back, k), "#ffffff", 0.45))
    return f


def ore(vein):
    def f(p, x, y, k=1):
        p.poly([(x - 5, y), (x - 5, y - 4), (x - 2, y - 7), (x + 2, y - 7), (x + 5, y - 3), (x + 5, y)], mul("#6a6670", k))
        p.poly([(x - 4, y - 4), (x - 2, y - 7), (x + 2, y - 7), (x + 1, y - 4)], mul("#96929c", k))
        for dx, dy in ((-2, -2), (1, -5), (3, -2)):
            p.rect(x + dx, y + dy, x + dx + 1, y + dy, mul(vein, k))
    return f


def bar(col):
    def f(p, x, y, k=1):
        p.poly([(x - 6, y), (x - 4, y - 4), (x + 6, y - 4), (x + 5, y)], mul(col, 0.72 * k))
        p.poly([(x - 4, y - 4), (x - 2, y - 6), (x + 7, y - 6), (x + 6, y - 4)], mix(mul(col, k), "#ffffff", 0.35))
        p.poly([(x + 5, y), (x + 6, y - 4), (x + 7, y - 6), (x + 7, y - 2)], mul(col, 0.5 * k))
    return f


def log(col="#7a5030", r=4):
    def f(p, x, y, k=1):
        p.ell(x - r, y - 2 * r, x + r, y, mul(col, 0.8 * k))
        p.ell(x - r + 1, y - 2 * r + 1, x + r - 1, y - 1, mul("#dcb078", k))
        p.ell(x - r + 2, y - 2 * r + 2, x + r - 2, y - 2, mul("#b8864e", k))
        p.dot(x, y - r, mul("#7a5030", k))
    return f


def coal(p, x, y, k=1):
    p.poly([(x - 4, y), (x - 5, y - 3), (x - 1, y - 7), (x + 4, y - 5), (x + 5, y)], mul("#2a2a34", k))
    p.line([(x - 3, y - 4), (x - 1, y - 6)], mul("#7c8098", k))


# the back shelf ---------------------------------------------------------------
def cheese(p, x, y, k=1):
    p.ell(x - 8, y - 4, x + 8, y, "#b8862c")
    p.rect(x - 8, y - 9, x + 8, y - 2, "#d8a83c")
    p.ell(x - 8, y - 12, x + 8, y - 6, "#f0cc68")
    p.poly([(x + 1, y - 9), (x + 8, y - 8), (x + 5, y - 3), (x + 1, y - 2)], "#fae8a0")
    for dx, dy in ((3, -6), (5, -5)):
        p.dot(x + dx, y + dy, "#c89838")


def loaves(p, x, y, k=1):
    for dx, dy in ((-5, 0), (5, 0), (0, -5)):
        p.ell(x + dx - 6, y + dy - 6, x + dx + 6, y + dy, "#a4642c")
        p.ell(x + dx - 5, y + dy - 6, x + dx + 5, y + dy - 2, "#dca050")
        for j in (-3, 0, 3):
            p.line([(x + dx + j, y + dy - 5), (x + dx + j + 1, y + dy - 3)], "#f8dca0")


def pot(col, w=6, h=13):
    def f(p, x, y, k=1):
        p.ell(x - w, y - h + 3, x + w, y, mul(col, 0.7))
        p.ell(x - w, y - h + 3, x + w - 2, y - 1, col)
        p.rect(x - w + 3, y - h, x + w - 3, y - h + 4, mul(col, 0.85))
        p.rect(x - w + 2, y - h - 1, x + w - 2, y - h, mix(col, "#ffffff", 0.35))
        p.line([(x - w + 2, y - h + 7), (x - w + 2, y - 5)], mix(col, "#ffffff", 0.5))
    return f


def eggs(p, x, y, k=1):
    for dx, dy in ((-5, 0), (0, 0), (5, 0), (-3, -3), (3, -3)):
        p.ell(x + dx - 2, y + dy - 9, x + dx + 2, y + dy - 4, "#fff0dc")
    p.poly([(x - 9, y - 6), (x + 9, y - 6), (x + 6, y), (x - 6, y)], "#b88448")
    for j in range(-8, 9, 3):
        p.line([(x + j, y - 5), (x + j * 0.8 + 1, y - 1)], "#7e5428")
    p.line([(x - 9, y - 6), (x + 9, y - 6)], "#e8bc78")


def bolts(*cols):
    def f(p, x, y, k=1):
        for i, col in enumerate(cols):
            yy = y - i * 5
            p.rect(x - 10, yy - 4, x + 8, yy, col)
            p.line([(x - 10, yy - 4), (x + 8, yy - 4)], mix(col, "#ffffff", 0.35))
            p.ell(x + 5, yy - 4, x + 10, yy, mul(col, 0.7))
            p.dot(x + 7, yy - 2, "#f0e2c4")
    return f


def gems(p, x, y, k=1):
    p.rect(x - 12, y - 4, x + 12, y, "#4a2440")
    p.line([(x - 12, y - 4), (x + 12, y - 4)], "#8a4a78")
    for dx, col in ((-8, "#4a78e8"), (0, "#e8406a"), (8, "#3cc878")):
        p.poly([(x + dx - 3, y - 8), (x + dx + 3, y - 8), (x + dx, y - 4)], col, 0.25)
        p.poly([(x + dx - 3, y - 8), (x + dx - 2, y - 10), (x + dx + 2, y - 10), (x + dx + 3, y - 8)], mix(col, "#ffffff", 0.5), 0.25)


def helm(p, x, y, k=1):
    p.ell(x - 6, y - 13, x + 6, y - 2, "#7c8496")
    p.rect(x - 6, y - 7, x + 6, y, "#8c94a6")
    p.ell(x - 5, y - 13, x + 1, y - 6, "#c0c8d8")
    p.rect(x - 4, y - 7, x + 4, y - 5, "#1c1a24")
    p.line([(x, y - 7), (x, y)], "#5a6072")


def ingots(p, x, y, k=1):
    for dx, dy, col in ((-7, 0, "#c86a3c"), (6, 0, "#9aa2b4"), (0, -5, "#e8b83c")):
        bar(col)(p, x + dx, y + dy)


# hung from the rail (y: the rail; s: the sway) --------------------------------
def herb(col, flower=None):
    def f(p, x, y, s=0):
        for j in range(-5, 6):
            ln = 16 - abs(j) * 0.9
            p.line([(x, y + 3), (x + j * 1.2 + s, y + ln)], col if j % 2 else mul(col, 0.75), w=2 if j % 2 else 1)
            if flower:
                p.rect(x + j * 1.2 + s, y + ln - 1, x + j * 1.2 + s, y + ln + 1, flower)
        p.rect(x - 1, y + 2, x + 1, y + 4, "#d8b070")
    return f


def hide(col):
    def f(p, x, y, s=0):
        p.poly([(x - 8, y + 1), (x - 3, y + 3), (x + 3, y + 3), (x + 8, y + 1), (x + 6 + s, y + 9), (x + 8 + s, y + 17), (x + 3 + s, y + 15), (x + s, y + 18), (x - 3 + s, y + 15), (x - 8 + s, y + 17), (x - 6 + s, y + 9)], mul(col, 0.8))
        p.poly([(x - 5, y + 3), (x + 4, y + 4), (x + 3 + s, y + 13), (x - 4 + s, y + 13)], col)
    return f


def shield(p, x, y, s=0):
    x += s * 0.5
    p.poly([(x - 7, y + 2), (x + 7, y + 2), (x + 6, y + 11), (x, y + 17), (x - 6, y + 11)], "#5a6276")
    p.poly([(x - 5, y + 4), (x, y + 4), (x, y + 14), (x - 4, y + 10)], "#a8b2c6")
    p.poly([(x, y + 4), (x + 5, y + 4), (x + 4, y + 10), (x, y + 14)], "#7e88a0")
    p.ell(x - 2, y + 6, x + 2, y + 10, "#e0b848")


def sword(p, x, y, s=0):
    p.rect(x - 1, y + 1, x + 1, y + 5, "#6a4028")
    p.rect(x - 4, y + 5, x + 4, y + 6, "#e0b848")
    p.poly([(x - 1.5, y + 7), (x + 1.5, y + 7), (x + 1 + s, y + 20), (x + s, y + 22), (x - 1 + s, y + 20)], "#c8d0e0")
    p.line([(x + 1, y + 7), (x + 1 + s, y + 20)], "#8088a0")


def pan(p, x, y, s=0):
    p.line([(x, y + 1), (x + s * 0.5, y + 8)], "#4a4650", w=2)
    p.ell(x - 5 + s, y + 7, x + 5 + s, y + 17, "#3c3842")
    p.ell(x - 4 + s, y + 8, x + 3 + s, y + 15, "#c87a48")


def ham(p, x, y, s=0):
    p.line([(x, y + 1), (x, y + 5)], "#e8dcc0")
    p.ell(x - 5 + s, y + 4, x + 5 + s, y + 17, "#8e3e34")
    p.ell(x - 4 + s, y + 5, x + 2 + s, y + 14, "#c8685a")
    p.line([(x - 3 + s, y + 8), (x + 3 + s, y + 12)], "#f0d0b0")
