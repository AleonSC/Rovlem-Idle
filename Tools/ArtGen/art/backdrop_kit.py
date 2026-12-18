"""Shared pieces for the skill backdrops (backdrops.py): canvas size, gradients, glows, the finishing pass, and shapes
several scenes use."""

from PIL import Image, ImageDraw, ImageEnhance

from .core import hexc

W, H = 432, 150  # wide: fills the node area's height and crops at the sides, so pixels stay square
FEATHER = 18  # px of each edge that fade out, so the scene melts into the panel


def wn(n):
    """Counts were picked for a 240-wide canvas: keep the same density."""
    return n * W // 240


def wx(x):
    """Props were placed on a 240-wide canvas: spread them over the real width."""
    return x * W // 240


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=mix(hexc(top), hexc(bot), y / (H - 1)))


def finish(img):
    """Brighter and richer than the UI around it, then darkened towards the edges so cards sit on a calm middle."""
    img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)
    W, H = img.size  # Smithing's is wider (backdrop_lava.py)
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


def glow(img, cx, cy, rgb, scale=1.0):
    """A soft round light (lantern, fire, window): stacked translucent discs."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r, a in ((40, 10), (28, 14), (16, 22), (8, 30)):
        r = int(r * scale)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb + (a,))
    img.alpha_composite(layer)


def bricks(d, x0, y0, x1, y1, cols, mortar, rng, bw=12, bh=5):
    """A brick or stone-block wall: staggered rows, each block a random shade with a lit top edge."""
    d.rectangle([x0, y0, x1, y1], fill=hexc(mortar))
    for row, y in enumerate(range(y0, y1, bh + 1)):
        off = (bw // 2) * (row % 2)
        for bx in range(x0 - off, x1, bw + 1):
            c = hexc(rng.choice(cols))
            d.rectangle([max(bx, x0), y, min(bx + bw - 1, x1), min(y + bh - 1, y1)], fill=c)
            d.line([max(bx, x0), y, min(bx + bw - 2, x1), y], fill=tuple(min(255, int(v * 1.18)) for v in c[:3]) + (255,))


def planks(d, x0, y0, x1, y1, cols, rng, w=9):
    """Upright wooden planks: a dark gap between boards, grain streaks and a nail at top and bottom."""
    for i, px in enumerate(range(x0, x1, w)):
        c = hexc(cols[i % len(cols)])
        d.rectangle([px, y0, min(px + w - 2, x1), y1], fill=c)
        d.line([px + w - 1, y0, px + w - 1, y1], fill=hexc("#1a120b"))
        for _ in range((y1 - y0) // 10):
            gx, gy = px + rng.randint(1, w - 3), rng.randint(y0, y1 - 6)
            d.line([gx, gy, gx, gy + rng.randint(3, 8)], fill=tuple(int(v * 0.82) for v in c[:3]) + (255,))
        for ny in (y0 + 3, y1 - 3):
            d.point((px + w // 2 - 1, ny), fill=hexc("#6a6058"))


def lantern(img, cx, cy, light=(255, 180, 80)):
    """A hanging lantern with its glow (cy is the hook)."""
    glow(img, cx, cy + 9, light)
    d = ImageDraw.Draw(img)
    d.line([cx, cy, cx, cy + 4], fill=hexc("#2a2a2a"))
    d.rectangle([cx - 2, cy + 4, cx + 2, cy + 11], fill=hexc("#3a3028"))
    d.rectangle([cx - 1, cy + 6, cx + 1, cy + 9], fill=hexc("#ffd27a"))


def window(img, x0, y0, w, h, light="#e8b860", frame="#2a1c10"):
    """A lit window with a cross frame and a sill, glowing outward."""
    glow(img, x0 + w // 2, y0 + h // 2, (255, 190, 100), 0.8)
    d = ImageDraw.Draw(img)
    d.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + h], fill=hexc(frame))
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=hexc(light))
    d.line([x0 + w // 2, y0, x0 + w // 2, y0 + h - 1], fill=hexc(frame))
    d.line([x0, y0 + h // 2, x0 + w - 1, y0 + h // 2], fill=hexc(frame))
    d.line([x0 - 2, y0 + h + 1, x0 + w + 1, y0 + h + 1], fill=hexc("#4a3a2a"))


def hills(d, base, amp, col, rng, period=60):
    """A rolling hill line across the whole width, filled down to the bottom."""
    import math
    ph = rng.random() * 6.28
    ph2 = rng.random() * 6.28
    for x in range(W):
        y = base - amp * (0.6 * math.sin(x / period + ph) + 0.4 * math.sin(x / (period * 0.43) + ph2))
        d.line([x, int(y), x, H], fill=hexc(col))
