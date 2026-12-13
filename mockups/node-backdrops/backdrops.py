"""Mockup: themed pixel-art backdrops behind skill node cards (woodcutting forest, mining tunnel).
Draws at 240x150 and is shown scaled with pixelated rendering."""
import random, os
from PIL import Image, ImageDraw

W, H = 240, 150
OUT = os.path.dirname(os.path.abspath(__file__))

def hx(s, a=255):
    s = s.lstrip("#"); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))

def vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=mix(hx(top), hx(bot), y / (H - 1)))

def pine(d, x, base, h, col):
    w = h // 3
    for i in range(4):
        y0 = base - h + i * h // 5
        ww = w * (i + 2) // 5
        d.polygon([(x, y0), (x - ww, y0 + h // 3), (x + ww, y0 + h // 3)], fill=col)
    d.rectangle([x - 1, base - h // 5, x + 1, base], fill=col)

def round_tree(d, x, base, h, col, rng):
    d.rectangle([x - 2, base - h // 2, x + 2, base], fill=col)
    r = h // 3
    for _ in range(6):
        cx, cy = x + rng.randint(-r // 2, r // 2), base - h + r + rng.randint(-r // 3, r // 3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

def forest():
    rng = random.Random(4)
    img = Image.new("RGBA", (W, H)); vgrad(img, "#1d2a1c", "#141a12")
    d = ImageDraw.Draw(img)
    # light shafts through the canopy
    shafts = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shafts)
    for x in (40, 110, 175):
        sd.polygon([(x, 0), (x + 14, 0), (x + 44, H), (x + 22, H)], fill=(240, 220, 150, 22))
    # three depth layers of trees, far = lighter/bluer haze, near = dark
    layers = [("#2b3a2a", 60, 105, 9), ("#223021", 80, 118, 7), ("#172216", 105, 134, 6)]
    for col, h, base, n in layers:
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
            hh = h + rng.randint(-12, 12)
            (pine if rng.random() < 0.6 else lambda *a: round_tree(*a, rng))(d, x, base + rng.randint(-3, 3), hh, hx(col))
        d.rectangle([0, base, W, H], fill=hx(col))
    img.alpha_composite(shafts)
    d = ImageDraw.Draw(img)
    # ground: grass tufts, a stump with an axe, a log pile, wood chips
    for x in range(0, W, 3):
        if rng.random() < 0.5: d.line([x, 134, x + rng.choice((-1, 0, 1)), 131 - rng.randint(0, 2)], fill=hx("#2c4226"))
    d.rectangle([28, 124, 44, 136], fill=hx("#4a3420")); d.ellipse([27, 120, 45, 127], fill=hx("#9a7448"))
    d.ellipse([31, 122, 41, 125], outline=hx("#6e5030"))
    d.line([38, 112, 44, 124], fill=hx("#6e5030"), width=2); d.polygon([(34, 110), (40, 108), (39, 115)], fill=hx("#9aa3a8"))
    for i, (lx, ly) in enumerate([(178, 132), (192, 132), (206, 132), (185, 125), (199, 125), (192, 118)]):
        d.ellipse([lx, ly, lx + 12, ly + 8], fill=hx("#5a3e24")); d.ellipse([lx + 3, ly + 2, lx + 9, ly + 6], fill=hx("#b08856"))
    for _ in range(25):
        x, y = rng.randint(0, W), rng.randint(136, H - 2); d.point((x, y), fill=hx("#8a6a40"))
    # drifting leaves / motes
    for _ in range(18):
        d.point((rng.randint(0, W), rng.randint(0, 110)), fill=hx(rng.choice(["#6f8c3c", "#c9a24a", "#4f6e2e"])))
    return img

def tunnel():
    rng = random.Random(9)
    img = Image.new("RGBA", (W, H)); vgrad(img, "#1a1614", "#110e0c")
    d = ImageDraw.Draw(img)
    # rough rock blocks
    for _ in range(260):
        x, y = rng.randint(-6, W), rng.randint(-6, H)
        r = rng.randint(3, 9); c = rng.choice(["#241e1a", "#2a231e", "#1f1a17", "#2f2721"])
        d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=hx(c))
    # ore veins (copper, tin, iron, coal) as jagged streaks with glints
    for col, glint in [("#b8693a", "#f0a46a"), ("#8f9aa0", "#dfe6ea"), ("#8a5a44", "#c98a6a"), ("#3a3a3a", "#6a6a6a")]:
        for _ in range(2):
            x, y = rng.randint(10, W - 30), rng.randint(10, 110)
            for k in range(rng.randint(6, 11)):
                x += rng.randint(1, 4); y += rng.randint(-2, 2)
                d.rectangle([x, y, x + rng.randint(1, 2), y + 1], fill=hx(col))
                if rng.random() < 0.25: d.point((x, y), fill=hx(glint))
    # timber supports
    for x in (52, 186):
        d.rectangle([x, 22, x + 6, 140], fill=hx("#3e2a18")); d.line([x + 1, 22, x + 1, 140], fill=hx("#5a3e24"))
    d.rectangle([46, 18, 198, 24], fill=hx("#3e2a18")); d.line([46, 19, 198, 19], fill=hx("#5a3e24"))
    # lantern glows
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for cx, cy in ((63, 34), (181, 34)):
        for r, a in ((40, 10), (28, 14), (16, 22), (8, 30)):
            gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 180, 80, a))
    img.alpha_composite(glow); d = ImageDraw.Draw(img)
    for cx, cy in ((63, 34), (181, 34)):
        d.line([cx, 24, cx, 29], fill=hx("#2a2a2a")); d.rectangle([cx - 2, 29, cx + 2, 36], fill=hx("#4a3a28")); d.rectangle([cx - 1, 31, cx + 1, 34], fill=hx("#ffd27a"))
    # floor, rails, rubble
    d.rectangle([0, 138, W, H], fill=hx("#1b1613"))
    for y in (141, 147): d.line([0, y, W, y], fill=hx("#6a6058"))
    for x in range(2, W, 9): d.rectangle([x, 139, x + 4, H], fill=hx("#3a2a1c"))
    for y in (141, 147): d.line([0, y, W, y], fill=hx("#8a8078"))
    d.polygon([(200, 138), (204, 131), (209, 133), (214, 138)], fill=hx("#2f2721"))
    d.polygon([(16, 138), (19, 134), (24, 135), (26, 138)], fill=hx("#2a231e"))
    return img

for name, fn in (("forest", forest), ("tunnel", tunnel)):
    fn().save(os.path.join(OUT, name + ".png"))
