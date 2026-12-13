"""Skill backdrops for the combat style pages (backdrops.py): where each style trains."""

from PIL import Image, ImageDraw

from .core import hexc
from .backdrop_kit import H, W, bricks, glow, hills, round_tree, vgrad, wn, wx


def _battlements(d, top, bottom, rng):
    """A castle wall across the back: stone blocks with crenels on top."""
    bricks(d, 0, top, W, bottom, ["#4a4440", "#443e3a", "#4e4844"], "#2a2624", rng, 14, 6)
    for x in range(0, W, 14):
        d.rectangle([x, top - 7, x + 7, top - 1], fill=hexc("#4a4440"))
        d.line([x, top - 7, x + 7, top - 7], fill=hexc("#5e5854"))


def melee(rng):
    """A training yard at dusk: castle wall with red banners, a straw dummy, a weapon rack with swords, a spear and
    shields, and packed sand."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#2a1a22", "#5a3a34")
    d = ImageDraw.Draw(img)
    glow(img, wx(170), 70, (240, 140, 90), 2.0)
    d = ImageDraw.Draw(img)
    _battlements(d, 62, 124, rng)
    for bx in (wx(40), wx(120), wx(200)):
        d.line([bx, 52, bx, 64], fill=hexc("#3a2a20"))
        d.polygon([(bx - 8, 66), (bx + 8, 66), (bx + 8, 96), (bx, 90), (bx - 8, 96)], fill=hexc("#8a2a24"))
        d.line([bx - 8, 66, bx + 8, 66], fill=hexc("#c8a050"))
        d.polygon([(bx - 3, 74), (bx + 3, 74), (bx, 82)], fill=hexc("#c8a050"))
    d.rectangle([0, 124, W, H], fill=hexc("#6a5a40"))
    d.line([0, 124, W, 124], fill=hexc("#8a7a58"))
    for _ in range(wn(60)):
        d.point((rng.randint(0, W), rng.randint(126, H)), fill=hexc(rng.choice(["#5a4a34", "#7a6a4a"])))
    dx = wx(84)  # training dummy
    d.line([dx, 96, dx, 136], fill=hexc("#4a3420"), width=3)
    d.line([dx - 14, 104, dx + 14, 104], fill=hexc("#4a3420"), width=3)
    d.ellipse([dx - 9, 100, dx + 9, 126], fill=hexc("#9a7e44"))
    for y in range(103, 124, 3):
        d.line([dx - 7, y, dx + 7, y], fill=hexc("#7e6434"))
    d.line([dx - 9, 112, dx + 9, 112], fill=hexc("#6a4a2a"))
    d.ellipse([dx - 6, 88, dx + 6, 100], fill=hexc("#9a7e44"))
    d.line([dx - 6, 94, dx + 6, 94], fill=hexc("#6a4a2a"))
    for k in range(5):
        d.point((dx - 12 + k * 6, 126 + (k % 2)), fill=hexc("#b89a58"))
    rx = wx(156)  # weapon rack
    for px in (rx, rx + 40):
        d.rectangle([px, 96, px + 2, 136], fill=hexc("#4a3420"))
    for ry in (100, 126):
        d.rectangle([rx, ry, rx + 42, ry + 2], fill=hexc("#5a3e24"))
        d.line([rx, ry, rx + 42, ry], fill=hexc("#7a5430"))
    for k in range(3):
        sx = rx + 8 + k * 9
        d.line([sx, 94, sx, 124], fill=hexc("#a8b0b8"))
        d.line([sx + 1, 96, sx + 1, 124], fill=hexc("#6a7078"))
        d.line([sx - 3, 104, sx + 4, 104], fill=hexc("#8a6a30"))
        d.rectangle([sx, 105, sx + 1, 109], fill=hexc("#4a2a18"))
    d.line([rx + 36, 76, rx + 36, 126], fill=hexc("#6a4426"))
    d.polygon([(rx + 34, 78), (rx + 36, 70), (rx + 38, 78)], fill=hexc("#a8b0b8"))
    for sx, c in ((rx - 14, "#8a2a24"), (rx + 56, "#2a4a7a")):  # shields leaning
        d.ellipse([sx - 8, 120, sx + 8, 136], fill=hexc(c))
        d.ellipse([sx - 8, 120, sx + 8, 136], outline=hexc("#8a8a8a"))
        d.ellipse([sx - 2, 126, sx + 2, 130], fill=hexc("#c8a050"))
    return img


def ranged(rng):
    """An archery range by day: hills and trees, three targets on stands down the field, hay bales, a quiver stuck in
    the ground and a wind flag."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#1a2a3e", "#3e5a62")
    d = ImageDraw.Draw(img)
    for _ in range(wn(6)):
        cx, cy = rng.randint(0, W), rng.randint(10, 44)
        for _ in range(3):
            ox, r = rng.randint(-10, 10), rng.randint(4, 7)
            d.ellipse([cx + ox - r * 2, cy - r, cx + ox + r * 2, cy + r], fill=hexc("#4a5e70"))
    hills(d, 96, 6, "#263e2a", rng, 50)
    for _ in range(wn(10)):
        round_tree(d, rng.randint(0, W), 100, rng.randint(12, 20), hexc("#1e3420"), rng)
    hills(d, 112, 3, "#2e4624", rng, 70)
    d.rectangle([0, 124, W, H], fill=hexc("#2a4020"))
    for x in range(0, W, 2):
        if rng.random() < 0.5:
            d.line([x, 126, x, 126 - rng.randint(1, 3)], fill=hexc("#3a5428"))
    for tx, ty, s in ((wx(110), 104, 0.6), (wx(150), 106, 0.75), (wx(196), 108, 1.0)):  # targets
        r = int(14 * s)
        d.line([tx - r // 2, ty + r + 8, tx, ty], fill=hexc("#5a3a20"), width=2)
        d.line([tx + r // 2, ty + r + 8, tx, ty], fill=hexc("#5a3a20"), width=2)
        for k, c in enumerate(("#d8c8a0", "#c83a3a", "#d8c8a0", "#c83a3a", "#e8c040")):
            rr = max(1, r - k * r // 5)
            d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], fill=hexc(c))
        d.line([tx + 2, ty - 1, tx + 2 + int(10 * s), ty - int(6 * s)], fill=hexc("#c8b080"))
    for hx in (wx(60), wx(176)):  # hay bales
        d.rectangle([hx - 10, 118, hx + 10, 132], fill=hexc("#c8a050"))
        d.line([hx - 10, 118, hx + 10, 118], fill=hexc("#e0c070"))
        for y in range(121, 132, 3):
            d.line([hx - 9, y, hx + 9, y], fill=hexc("#a8843c"))
        d.line([hx - 4, 118, hx - 4, 132], fill=hexc("#6a4a2a"))
        d.line([hx + 4, 118, hx + 4, 132], fill=hexc("#6a4a2a"))
    qx = wx(84)  # quiver in the ground
    d.polygon([(qx - 3, 116), (qx + 3, 114), (qx + 5, 136), (qx - 1, 138)], fill=hexc("#6a3e22"))
    for k in range(4):
        d.line([qx - 2 + k * 2, 115, qx - 4 + k * 2, 104], fill=hexc("#c8b080"))
        d.point((qx - 4 + k * 2, 103), fill=hexc(["#d84a3a", "#e8e0d0", "#4a6a9a", "#d8b040"][k]))
    fx = wx(30)  # wind flag
    d.line([fx, 90, fx, 130], fill=hexc("#5a3a20"), width=2)
    d.polygon([(fx + 1, 90), (fx + 14, 93), (fx + 1, 97)], fill=hexc("#e8c040"))
    return img


def magic(rng):
    """A wizard's tower room: violet stone, a round window full of stars, a shelf of glowing potions, a crystal ball
    on a pedestal, a rune circle glowing on the floor, floating candles and sparkles."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#2e2640", "#342a48", "#2a223a", "#30284a"], "#18142a", rng, 14, 6)
    cx, cy = wx(54), 52  # round window
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=hexc("#3e3456"))
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=hexc("#120e28"))
    for _ in range(14):
        sx, sy = cx + rng.randint(-14, 14), cy + rng.randint(-14, 14)
        if (sx - cx) ** 2 + (sy - cy) ** 2 < 15 * 15:
            d.point((sx, sy), fill=hexc(rng.choice(["#c8c8f0", "#8a8ac8", "#f0e0a0"])))
    d.line([cx - 17, cy, cx + 17, cy], fill=hexc("#3e3456"))
    d.line([cx, cy - 17, cx, cy + 17], fill=hexc("#3e3456"))
    sx0, sx1 = wx(150), wx(210)  # potion shelves
    for sy in (48, 76):
        d.rectangle([sx0, sy, sx1, sy + 2], fill=hexc("#4a2e1a"))
        d.line([sx0, sy, sx1, sy], fill=hexc("#6a4426"))
        x = sx0 + 3
        while x < sx1 - 6:
            col = rng.choice([(120, 220, 140), (200, 120, 230), (110, 160, 240), (240, 120, 120)])
            glow(img, x + 2, sy - 4, col, 0.22)
            d = ImageDraw.Draw(img)
            d.ellipse([x, sy - 6, x + 5, sy - 1], fill=col + (255,))
            d.rectangle([x + 2, sy - 9, x + 3, sy - 6], fill=hexc("#a8b0c0"))
            d.point((x + 1, sy - 5), fill=hexc("#ffffff"))
            x += rng.randint(7, 10)
    d.rectangle([0, 128, W, H], fill=hexc("#1e1830"))
    d.line([0, 128, W, 128], fill=hexc("#0e0a18"))
    rc = (wx(124), 138)  # rune circle on the floor
    glow(img, rc[0], rc[1], (140, 110, 240), 1.2)
    d = ImageDraw.Draw(img)
    for rx, ry in ((40, 7), (32, 5)):
        d.ellipse([rc[0] - rx, rc[1] - ry, rc[0] + rx, rc[1] + ry], outline=hexc("#9a8af0"))
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.point((int(rc[0] + 36 * math.cos(a)), int(rc[1] + 6 * math.sin(a))), fill=hexc("#e0d8ff"))
    px = wx(124)  # pedestal and crystal ball
    d.rectangle([px - 5, 108, px + 5, 134], fill=hexc("#4a4260"))
    d.line([px - 5, 108, px - 5, 134], fill=hexc("#6a6084"))
    d.rectangle([px - 8, 106, px + 8, 109], fill=hexc("#5a5274"))
    d.rectangle([px - 8, 132, px + 8, 135], fill=hexc("#5a5274"))
    glow(img, px, 98, (150, 130, 255), 0.9)
    d = ImageDraw.Draw(img)
    d.ellipse([px - 7, 91, px + 7, 105], fill=hexc("#6a6ae8"))
    d.ellipse([px - 4, 94, px + 1, 99], fill=hexc("#a8a8ff"))
    d.point((px - 3, 95), fill=hexc("#ffffff"))
    for fx_, fy_ in ((wx(90), 40), (wx(100), 30), (wx(170), 22), (wx(226), 40)):  # floating candles
        glow(img, fx_, fy_ - 2, (255, 200, 120), 0.5)
        d = ImageDraw.Draw(img)
        d.rectangle([fx_ - 1, fy_, fx_ + 1, fy_ + 6], fill=hexc("#e8e0c8"))
        d.point((fx_, fy_ - 2), fill=hexc("#ffd060"))
        d.point((fx_, fy_ - 1), fill=hexc("#ff9a40"))
    for _ in range(wn(20)):  # sparkles
        d.point((rng.randint(wx(70), wx(220)), rng.randint(20, 126)), fill=hexc(rng.choice(["#c8b8ff", "#f0e0ff", "#8a7af0"])))
    return img
