"""Background tiles"""

import os
from PIL import Image, ImageDraw

from .core import ART, OUT, font, hexc, shade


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
