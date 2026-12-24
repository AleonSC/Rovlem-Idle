"""Shared drawing core: colours, the 0..1 canvas, styles, render, and fonts/tiles for sheets."""

import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "Tools", "ArtGen", "out")
ART = os.path.join(ROOT, "Assets", "Resources", "Art")
OUTLINE = (26, 18, 12, 255)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, f):
    """f < 1 darkens, f > 1 lightens (towards white)."""
    if f <= 1:
        return tuple(int(v * f) for v in c[:3]) + (c[3],)
    return tuple(int(v + (255 - v) * (f - 1)) for v in c[:3]) + (c[3],)


class Canvas:
    """Draws in 0..1 coordinates onto an N x N RGBA image."""

    def __init__(self, n):
        self.n = n
        self.img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.feet = None

    def stand(self, cx=15, rx=10.5):
        """The figure stands in a soft shadow (ground): render lays it under everything, so it gets no outline."""
        self.feet = (cx, rx)

    def _p(self, x, y):
        return (x * self.n, y * self.n)

    def _box(self, x0, y0, x1, y1):
        a, b = x0 * self.n, y0 * self.n
        return [a, b, max(a, x1 * self.n - 1), max(b, y1 * self.n - 1)]

    def ellipse(self, x0, y0, x1, y1, c):
        self.d.ellipse(self._box(x0, y0, x1, y1), fill=c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle(self._box(x0, y0, x1, y1), fill=c)

    def poly(self, pts, c):
        self.d.polygon([self._p(x, y) for x, y in pts], fill=c)

    def line(self, pts, c, w):
        self.d.line([self._p(x, y) for x, y in pts], fill=c, width=max(1, round(w * self.n)), joint="curve")


def ground(img, cx=15, rx=10.5):
    """The soft shadow a 48 px figure stands in, centred at cx and rx px to each side, where img is empty. Returns img."""
    px = img.load()
    for x in range(img.width):
        for y in range(40, 48):
            d = ((x - cx) / rx) ** 2 + ((y - 45.5) / 2.2) ** 2
            if d < 1 and px[x, y][3] == 0:
                px[x, y] = (0, 0, 0, int(120 * (1 - d) ** 0.5))
    return img


class Style:
    def __init__(self, name, size, ss, outline_px, painted):
        self.name, self.size, self.ss, self.outline_px, self.painted = name, size, ss, outline_px, painted


STYLES = {
    "pixel": Style("pixel", 32, 1, 1, False),
    "painted": Style("painted", 128, 4, 2.5, True),
}


def render(draw_fn, style):
    if hasattr(draw_fn, "picture"):  # drawn elsewhere, outline and all (the monsters' portraits, art/beasts)
        return draw_fn.picture()
    n = style.size * style.ss
    cv = Canvas(n)
    draw_fn(cv)
    body = cv.img
    alpha = body.getchannel("A").point(lambda a: 255 if a > 0 else 0)

    if style.painted:
        # Light from the top-left: brighten towards it, darken away from it, inside the shape only.
        light = Image.linear_gradient("L").resize((n, n))
        diag = Image.new("L", (n, n))
        diag.paste(light.rotate(45, resample=Image.BILINEAR, expand=False))
        dark = Image.new("RGBA", (n, n), (0, 0, 0, 255))
        bright = Image.new("RGBA", (n, n), (255, 245, 220, 255))
        shadow_mask = diag.point(lambda v: int(max(0, v - 128) * 0.55))
        bright_mask = diag.point(lambda v: int(max(0, 128 - v) * 0.30))
        lit = body.copy()
        lit.paste(dark, (0, 0), Image.composite(shadow_mask, Image.new("L", (n, n)), alpha))
        lit.paste(bright, (0, 0), Image.composite(bright_mask, Image.new("L", (n, n)), alpha))
        lit.putalpha(body.getchannel("A"))
        body = lit

    # Outline: dilate the silhouette and put a dark copy behind the body.
    radius = max(1, round(style.outline_px * style.ss))
    grown = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    if style.painted:
        # Soft drop shadow under the subject.
        sh = grown.filter(ImageFilter.GaussianBlur(radius * 2)).point(lambda v: int(v * 0.45))
        shadow = Image.new("RGBA", (n, n), (0, 0, 0, 255))
        out.paste(shadow, (0, int(radius * 1.5)), sh)
    out.paste(Image.new("RGBA", (n, n), OUTLINE), (0, 0), grown)
    out.alpha_composite(body)

    if style.ss > 1:
        out = out.resize((style.size, style.size), Image.LANCZOS)
    if not style.painted:  # glowing pixels get their halo (art/wardrobe.py bloom: circuit armour, the energy blade)
        from . import wardrobe
        wardrobe.bloom(out, OUTLINE)
        if getattr(draw_fn, "glow", None):  # a glowing fabric (style_armour.lit), a worn set's icon (worn/icons.py)
            draw_fn.glow(out)
    return ground(out, *cv.feet) if cv.feet else out


def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def tile(img, px):
    """Show a sprite at px on a UI-like stone tile (nearest for pixel art, smooth otherwise)."""
    t = Image.new("RGBA", (px + 24, px + 24), hexc("#26201b"))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, px + 23, px + 23], radius=12, outline=hexc("#3e342b"), width=2, fill=hexc("#26201b"))
    resample = Image.NEAREST if img.width <= 32 else Image.LANCZOS
    t.alpha_composite(img.resize((px, px), resample), (12, 12))
    return t
