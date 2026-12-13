"""Skill backdrops: a pixel scene behind a skill's node list (SkillPanel, .node-backdrop)."""

import os
import random
from PIL import Image, ImageDraw, ImageEnhance

from .core import ART, OUT, font, hexc

W, H = 432, 150  # wide: fills the node area's height and crops at the sides, so pixels stay square
FEATHER = 18  # px of each edge that fade out, so the scene melts into the panel


def _n(n):
    """Counts were picked for a 240-wide canvas: keep the same density."""
    return n * W // 240


def _x(x):
    """Props were placed on a 240-wide canvas: spread them over the real width."""
    return x * W // 240


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def _vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=_mix(hexc(top), hexc(bot), y / (H - 1)))


def _finish(img):
    """Brighter and richer than the UI around it, then darkened towards the edges so cards sit on a calm middle."""
    img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = shade.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            t = max(0.0, min(1.0, ((dx * dx + dy * dy) ** 0.5 - 0.55) / 0.85))
            px[x, y] = (10, 8, 6, int(80 * t))
    img.alpha_composite(shade)
    px = img.load()
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y) / FEATHER
            if e < 1:
                e = e * e * (3 - 2 * e)  # smoothstep
                c = px[x, y]
                px[x, y] = (c[0], c[1], c[2], int(c[3] * e))
    return img


def _pine(d, x, base, h, col):
    w = h // 3
    for i in range(4):
        y0 = base - h + i * h // 5
        ww = w * (i + 2) // 5
        d.polygon([(x, y0), (x - ww, y0 + h // 3), (x + ww, y0 + h // 3)], fill=col)
    d.rectangle([x - 1, base - h // 5, x + 1, base], fill=col)


def _round_tree(d, x, base, h, col, rng):
    d.rectangle([x - 2, base - h // 2, x + 2, base], fill=col)
    r = h // 3
    for _ in range(6):
        cx, cy = x + rng.randint(-r // 2, r // 2), base - h + r + rng.randint(-r // 3, r // 3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def woodcutting(rng):
    """A forest: three layers of trees, light shafts, a stump with an axe and a log pile."""
    img = Image.new("RGBA", (W, H))
    _vgrad(img, "#1d2a1c", "#141a12")
    d = ImageDraw.Draw(img)
    shafts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shafts)
    for x in (_x(30), _x(75), _x(120), _x(165), _x(210)):
        sd.polygon([(x, 0), (x + 14, 0), (x + 44, H), (x + 22, H)], fill=(240, 220, 150, 22))
    for col, h, base, n in (("#2b3a2a", 60, 105, 9), ("#223021", 80, 118, 7), ("#172216", 105, 134, 6)):
        n = _n(n)
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
            hh, b = h + rng.randint(-12, 12), base + rng.randint(-3, 3)
            if rng.random() < 0.6:
                _pine(d, x, b, hh, hexc(col))
            else:
                _round_tree(d, x, b, hh, hexc(col), rng)
        d.rectangle([0, base, W, H], fill=hexc(col))
    img.alpha_composite(shafts)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 3):
        if rng.random() < 0.5:
            d.line([x, 134, x + rng.choice((-1, 0, 1)), 131 - rng.randint(0, 2)], fill=hexc("#2c4226"))
    sx = _x(36) - 36  # the stump and axe move together
    d.rectangle([sx + 28, 124, sx + 44, 136], fill=hexc("#4a3420"))
    d.ellipse([sx + 27, 120, sx + 45, 127], fill=hexc("#9a7448"))
    d.ellipse([sx + 31, 122, sx + 41, 125], outline=hexc("#6e5030"))
    d.line([sx + 38, 112, sx + 44, 124], fill=hexc("#6e5030"), width=2)
    d.polygon([(sx + 34, 110), (sx + 40, 108), (sx + 39, 115)], fill=hexc("#9aa3a8"))
    lo = _x(196) - 196  # the log pile
    for lx, ly in ((178, 132), (192, 132), (206, 132), (185, 125), (199, 125), (192, 118)):
        lx += lo
        d.ellipse([lx, ly, lx + 12, ly + 8], fill=hexc("#5a3e24"))
        d.ellipse([lx + 3, ly + 2, lx + 9, ly + 6], fill=hexc("#b08856"))
    for _ in range(_n(25)):
        d.point((rng.randint(0, W), rng.randint(136, H - 2)), fill=hexc("#8a6a40"))
    for _ in range(_n(18)):
        d.point((rng.randint(0, W), rng.randint(0, 110)), fill=hexc(rng.choice(["#6f8c3c", "#c9a24a", "#4f6e2e"])))
    return img


def mining(rng):
    """A mine tunnel: rough rock with ore veins, timber supports, two lanterns and cart rails."""
    img = Image.new("RGBA", (W, H))
    _vgrad(img, "#1a1614", "#110e0c")
    d = ImageDraw.Draw(img)
    for _ in range(_n(260)):
        x, y, r = rng.randint(-6, W), rng.randint(-6, H), rng.randint(3, 9)
        c = rng.choice(["#241e1a", "#2a231e", "#1f1a17", "#2f2721"])
        d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=hexc(c))
    for col, glint in (("#b8693a", "#f0a46a"), ("#8f9aa0", "#dfe6ea"), ("#8a5a44", "#c98a6a"), ("#3a3a3a", "#6a6a6a")):
        for _ in range(_n(2)):
            x, y = rng.randint(10, W - 30), rng.randint(10, 110)
            for _ in range(rng.randint(6, 11)):
                x += rng.randint(1, 4)
                y += rng.randint(-2, 2)
                d.rectangle([x, y, x + rng.randint(1, 2), y + 1], fill=hexc(col))
                if rng.random() < 0.25:
                    d.point((x, y), fill=hexc(glint))
    for x in (_x(52), _x(186)):
        d.rectangle([x, 22, x + 6, 140], fill=hexc("#3e2a18"))
        d.line([x + 1, 22, x + 1, 140], fill=hexc("#5a3e24"))
    d.rectangle([_x(52) - 6, 18, _x(186) + 12, 24], fill=hexc("#3e2a18"))
    d.line([_x(52) - 6, 19, _x(186) + 12, 19], fill=hexc("#5a3e24"))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx, cy in ((_x(52) + 11, 34), (_x(186) - 5, 34)):
        for r, a in ((40, 10), (28, 14), (16, 22), (8, 30)):
            gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 180, 80, a))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    for cx, cy in ((_x(52) + 11, 34), (_x(186) - 5, 34)):
        d.line([cx, 24, cx, 29], fill=hexc("#2a2a2a"))
        d.rectangle([cx - 2, 29, cx + 2, 36], fill=hexc("#4a3a28"))
        d.rectangle([cx - 1, 31, cx + 1, 34], fill=hexc("#ffd27a"))
    d.rectangle([0, 138, W, H], fill=hexc("#1b1613"))
    for x in range(2, W, 9):
        d.rectangle([x, 139, x + 4, H], fill=hexc("#3a2a1c"))
    for y in (141, 147):
        d.line([0, y, W, y], fill=hexc("#8a8078"))
    d.polygon([(_x(207) - 7, 138), (_x(207) - 3, 131), (_x(207) + 2, 133), (_x(207) + 7, 138)], fill=hexc("#2f2721"))
    d.polygon([(16, 138), (19, 134), (24, 135), (26, 138)], fill=hexc("#2a231e"))
    return img


# skill id -> draw(rng). A skill without one shows its node list on the plain panel.
BACKDROPS = {
    "woodcutting": woodcutting,
    "mining": mining,
}


def backdrops():
    """Art/Backdrops/<skill id>, plus out/backdrops_sheet.png (each at 2x)."""
    d = os.path.join(ART, "Backdrops")
    os.makedirs(d, exist_ok=True)
    imgs = []
    for sid, fn in BACKDROPS.items():
        img = _finish(fn(random.Random(sid)))
        img.save(os.path.join(d, sid + ".png"))
        imgs.append((sid, img))
    pad = 18
    sheet = Image.new("RGBA", (pad + len(imgs) * (W * 2 + pad), 60 + H * 2 + 30), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Skill backdrops (at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (sid, img) in enumerate(imgs):
        x = pad + i * (W * 2 + pad)
        sheet.alpha_composite(img.resize((W * 2, H * 2), Image.NEAREST), (x, 60))
        dr.text((x, 60 + H * 2 + 6), sid, font=font(13), fill=hexc("#a8977e"))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "backdrops_sheet.png")
    sheet.save(path)
    print(path)
