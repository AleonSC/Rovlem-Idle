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


def _log_end(d, cx, cy, r, rng):
    """A cut log seen end-on: dark outline, bark rim (lit top-left), pale wood with growth rings, pith and a crack."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = (dx * dx + dy * dy) ** 0.5
            if dist > r + 0.4:
                continue
            lit = dx + dy < -r * 0.5
            if dist > r - 0.6:
                c = "#24170c"
            elif dist > r - 1.9:
                c = "#7a5430" if lit else "#4e321b"
            elif dist < 0.8:
                c = "#7a5430"
            elif abs(dist - r * 0.42) < 0.45 or abs(dist - r * 0.72) < 0.45:
                c = "#a8783f"
            elif lit:
                c = "#dcb274"
            elif dx + dy > r * 0.55:
                c = "#a87c48"
            else:
                c = "#c69a5c"
            d.point((cx + dx, cy + dy), fill=hexc(c))
    ang = rng.choice(((1, 0), (0, 1), (1, 1), (-1, 1)))
    for k in range(1, r - 1):
        d.point((cx + ang[0] * k, cy + ang[1] * k), fill=hexc("#6e4a28"))


def _side_log(d, x0, x1, cy, r, rng):
    """A log lying on its side: bark with grain lines, lit on top, its cut end on the right."""
    for y in range(cy - r, cy + r + 1):
        t = (y - (cy - r)) / (2 * r)
        c = "#24170c" if y in (cy - r, cy + r) else "#7a5430" if t < 0.3 else "#5a3a20" if t < 0.7 else "#3e2814"
        d.line([x0, y, x1, y], fill=hexc(c))
    for _ in range((x1 - x0) // 3):
        x, y = rng.randint(x0 + 1, x1 - 4), rng.randint(cy - r + 2, cy + r - 2)
        d.line([x, y, x + rng.randint(2, 4), y], fill=hexc("#33200f"))
    d.line([x0, cy - r + 1, x0, cy + r - 1], fill=hexc("#24170c"))
    _log_end(d, x1, cy, r, rng)


def _shaded_pine(d, x, base, h, col, lit):
    """A pine with a lit left edge: drawn once in the lit colour a pixel left, then in its own colour."""
    _pine(d, x - 1, base, h, hexc(lit))
    _pine(d, x, base, h, hexc(col))


def _trunk(d, x, w, bottom, rng):
    """A near tree whose trunk runs out of the top: bark streaks, a lit left edge, roots at its foot."""
    for i in range(w):
        c = "#3c2e20" if i == 0 else "#2e2318" if i < w - 2 else "#1f1810"
        d.line([x + i, 0, x + i, bottom], fill=hexc(c))
    for _ in range(14):
        bx, by = x + rng.randint(1, w - 2), rng.randint(0, bottom - 6)
        d.line([bx, by, bx, by + rng.randint(3, 7)], fill=hexc("#1a140d"))
    d.polygon([(x - 5, bottom + 1), (x + 1, bottom - 7), (x + 2, bottom + 1)], fill=hexc("#2a2016"))
    d.polygon([(x + w - 2, bottom + 1), (x + w - 1, bottom - 6), (x + w + 5, bottom + 1)], fill=hexc("#1f1810"))


def _fern(d, x, y, rng):
    for dx in (-4, -2, 0, 2, 4):
        d.line([x, y, x + dx, y - 5 + abs(dx) // 2], fill=hexc(rng.choice(["#3b5a2c", "#2f4a24"])))


def _mushroom(d, x, y):
    d.line([x, y, x, y - 1], fill=hexc("#d8c8a8"))
    d.line([x - 1, y - 2, x + 1, y - 2], fill=hexc("#b83a2a"))
    d.point((x, y - 3), fill=hexc("#b83a2a"))
    d.point((x - 1, y - 2), fill=hexc("#f0e0d0"))


def woodcutting(rng):
    """A forest: two layers of pines with lit edges, near trunks, a stump with an axe in it and a stacked log pile
    between posts, ferns, mushrooms, wood chips and light shafts."""
    img = Image.new("RGBA", (W, H))
    _vgrad(img, "#22311f", "#141a12")
    d = ImageDraw.Draw(img)
    for _ in range(_n(6)):  # light through gaps in the canopy
        x, y = rng.randint(0, W), rng.randint(-6, 14)
        d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=hexc("#2b3d27"))
    shafts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shafts)
    for x in (_x(30), _x(75), _x(120), _x(165), _x(210)):
        sd.polygon([(x, 0), (x + 14, 0), (x + 44, H), (x + 22, H)], fill=(240, 220, 150, 22))
    for col, lit, h, base, n in (("#2b3a2a", "#3a4d34", 60, 104, 9), ("#223021", "#2f432b", 80, 118, 7)):
        n = _n(n)
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
            hh, b = h + rng.randint(-12, 12), base + rng.randint(-3, 3)
            if rng.random() < 0.7:
                _shaded_pine(d, x, b, hh, col, lit)
            else:
                _round_tree(d, x, b, hh, hexc(col), rng)
        d.rectangle([0, base, W, H], fill=hexc(col))
    sx, lc = _x(36), _x(196)  # stump centre, log pile centre
    for x in (_x(14), _x(100), _x(150), _x(230)):  # near trunks, clear of the stump and the pile
        _trunk(d, x, rng.randint(7, 10), 131, rng)
    d.rectangle([0, 131, W, H], fill=hexc("#1c2415"))
    d.line([0, 131, W, 131], fill=hexc("#2a3a21"))
    for _ in range(_n(40)):  # soil specks and pebbles
        x, y = rng.randint(0, W), rng.randint(134, H - 1)
        d.point((x, y), fill=hexc(rng.choice(["#2a2418", "#33302a", "#151a10"])))
    img.alpha_composite(shafts)
    d = ImageDraw.Draw(img)
    for _ in range(_n(10)):
        x = rng.randint(0, W)
        if abs(x - sx) > 16 and abs(x - lc) > 34:
            _fern(d, x, 132, rng)
    for x in range(0, W, 2):  # grass tufts, two greens, a few flowers
        if rng.random() < 0.55:
            h = rng.randint(1, 4)
            d.line([x, 132, x + rng.choice((-1, 0, 1)), 132 - h], fill=hexc(rng.choice(["#2c4226", "#3a5a2e", "#24361f"])))
        if rng.random() < 0.03:
            d.point((x, 129), fill=hexc(rng.choice(["#d8c05a", "#e8e0d0", "#b8a0d8"])))
    for _ in range(_n(5)):
        x = rng.randint(4, W - 4)
        if abs(x - sx) > 14 and abs(x - lc) > 30:
            _mushroom(d, x, 133)

    # The stump: flared roots, shaded bark, rings on top, an axe bitten into it and chips around it.
    top, bot = 120, 136
    d.polygon([(sx - 14, bot), (sx - 9, bot - 6), (sx - 7, bot)], fill=hexc("#3e2a16"))
    d.polygon([(sx + 7, bot), (sx + 9, bot - 6), (sx + 14, bot)], fill=hexc("#2e1e10"))
    for i in range(-9, 10):
        c = "#6e4c2c" if i < -5 else "#56391f" if i < 3 else "#3e2816"
        d.line([sx + i, top + 3, sx + i, bot], fill=hexc(c))
        if i % 3 == 0:
            d.line([sx + i, top + 5 + (i % 2), sx + i, bot - 2], fill=hexc("#2e1e10"))
    d.line([sx - 10, top + 3, sx - 10, bot], fill=hexc("#24170c"))
    d.line([sx + 10, top + 3, sx + 10, bot], fill=hexc("#24170c"))
    d.ellipse([sx - 10, top - 1, sx + 10, top + 7], fill=hexc("#24170c"))
    d.ellipse([sx - 9, top, sx + 9, top + 6], fill=hexc("#c69a5c"))
    d.ellipse([sx - 6, top + 1, sx + 6, top + 5], outline=hexc("#a8783f"))
    d.ellipse([sx - 3, top + 2, sx + 3, top + 4], outline=hexc("#a8783f"))
    d.point((sx, top + 3), fill=hexc("#7a5430"))
    d.line([sx - 7, top + 1, sx - 3, top], fill=hexc("#dcb274"))
    d.line([sx + 1, top + 2, sx + 10, top - 12], fill=hexc("#24170c"), width=3)  # handle, outlined
    d.line([sx + 1, top + 2, sx + 10, top - 12], fill=hexc("#8a6038"), width=1)
    d.line([sx + 2, top + 1, sx + 10, top - 11], fill=hexc("#a87a48"))
    d.polygon([(sx - 4, top + 2), (sx - 3, top - 4), (sx + 4, top - 2), (sx + 3, top + 3)], fill=hexc("#24170c"))
    d.polygon([(sx - 3, top + 2), (sx - 2, top - 3), (sx + 3, top - 1), (sx + 2, top + 2)], fill=hexc("#8f9aa0"))
    d.line([sx - 3, top + 1, sx - 2, top - 3], fill=hexc("#dfe6ea"))
    for _ in range(9):
        x, y = sx + rng.randint(-18, 18), rng.randint(134, 140)
        if abs(x - sx) > 10:
            d.line([x, y, x + 1, y], fill=hexc(rng.choice(["#c69a5c", "#dcb274", "#a8783f"])))

    # The log pile: posts at each end, logs stacked 4-3-2, a long log lying in front on the left.
    r, step, rise, gy = 5, 10, 9, 139  # logs as wide as their spacing: each row sits in the dips of the one below
    for px in (lc - 22, lc + 22):
        d.rectangle([px, gy - 32, px + 1, gy], fill=hexc("#3a2614"))
        d.point((px, gy - 32), fill=hexc("#6e4c2c"))
        d.point((px + 1, gy - 32), fill=hexc("#6e4c2c"))
    for row, count in enumerate((4, 3, 2)):
        x0 = lc - (count - 1) * step // 2 - (1 if count % 2 == 0 else 0)
        for k in range(count):
            _log_end(d, x0 + k * step, gy - r - row * rise, r, rng)
    _side_log(d, lc - 64, lc - 34, gy - 4, 4, rng)

    for _ in range(_n(18)):  # drifting leaves and motes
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
