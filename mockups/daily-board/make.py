"""Mockup art: the guild's notice board on its own, for the Daily tasks page with Living light off. Pieces, so it fits any page:
art/cork.png (tiles), art/frame.png (9-sliced over it: wood, brass corners, the frame's shadow on the cork) and art/scrap_*.png
(the old notices painted in the living scene). All at the living board's pixel size (3 px a pixel). Run: python3 make.py, node shot.js"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_daily as ld  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402

c = ld.c
save = lambda img, name: img.save(os.path.join(HERE, "art", name + ".png"))


def cork(w=96, h=96):
    """The living board's cork, unlit: flecks over a slow drift of light and dark, wrapping both ways."""
    r = np.random.RandomState(5)
    y, x = np.mgrid[0:h, 0:w]
    v = np.zeros((h, w))
    for k in range(7):
        fx, fy = r.randint(-3, 4), r.randint(-3, 4)
        v += np.sin(ld.TAU * (fx * x / w + fy * y / h + r.rand()))
    v = 0.80 + 0.035 * v / 2
    v = np.floor(v * 20 + BAYER[y % 4, x % 4]) / 20
    rgb = np.array(c("#8a6440"))[None, None] * v[..., None]
    for _ in range(w * h // 13):
        px, py = r.randint(w), r.randint(h)
        rgb[py, px] = np.array(c(("#7a5636", "#9a7048", "#6e4c2e", "#a47a50")[r.randint(4)])) * 0.84
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).convert("RGBA")


def frame(n=64):
    """Slices of 20 px a side. The living board's frame: a lit top and left, a dark lip, brass corners, and the shadow it
    throws on the cork in two steps."""
    img = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(img)
    e = n - 1
    d.rectangle([0, 0, e, e], fill=c("#7c4e2a"))
    d.rectangle([0, e - 1, e, e], fill=c("#54331a"))
    d.rectangle([e - 1, 0, e, e], fill=c("#603a1e"))
    d.rectangle([0, 0, e, 1], fill=c("#a8703e"))
    d.rectangle([0, 0, 1, e - 1], fill=c("#986236"))
    d.rectangle([3, 4, e - 3, 4], fill=c("#6c4224"))  # grain
    d.rectangle([4, 3, 4, e - 3], fill=c("#6c4224"))
    d.rectangle([4, e - 3, e - 4, e - 3], fill=c("#6c4224"))
    d.rectangle([6, 6, e - 6, e - 6], fill=c("#3c2414"))
    d.rectangle([8, 8, e - 7, e - 7], fill=(0, 0, 0, 0))
    for k, a in ((0, 120), (1, 96), (2, 60), (3, 30)):  # shadow under the top and left lips
        d.line([8, 8 + k, e - 7, 8 + k], fill=(20, 10, 4, a))
        if k < 2:
            d.line([8 + k, 9 + k, 8 + k, e - 7], fill=(20, 10, 4, a - 30))
    for bx, sx in ((0, 1), (e, -1)):
        for by, sy in ((0, 1), (e, -1)):
            d.polygon([(bx, by), (bx + 13 * sx, by), (bx, by + 13 * sy)], fill=c("#d0a040" if sy > 0 else "#b4862f"))
            d.line([bx + 13 * sx, by, bx, by + 13 * sy], fill=c("#7a5820"))
            d.line([bx, by, bx + 12 * sx, by], fill=c("#ecc464" if sy > 0 else "#7a5820"))
            d.rectangle([min(bx + 3 * sx, bx + 4 * sx), min(by + 3 * sy, by + 4 * sy), max(bx + 3 * sx, bx + 4 * sx), max(by + 3 * sy, by + 4 * sy)], fill=c("#7a5820"))
            d.point((bx + 3 * sx, by + 3 * sy), fill=c("#fff0b0"))
    return img


def scraps():
    draw = ld.Hall.note
    for i, (x, y, w, h, kind) in enumerate(ld.WIDE["notes"]):
        img = Image.new("RGBA", (w + 6, h + 6))
        draw(None, ImageDraw.Draw(img), (1, 0, w, h, kind), i, -i * 0.23)  # t: its foot at rest
        a = np.asarray(img).astype(float)
        a[..., :3] *= 0.86  # older and dimmer than the day's tasks
        save(Image.fromarray(a.astype("uint8")).crop(img.getbbox()), "scrap_%d" % i)


save(cork(), "cork")
save(frame(), "frame")
scraps()
s = Image.new("RGBA", (420, 110), (18, 16, 14, 255))
s.paste(cork(), (4, 4)); s.alpha_composite(frame(), (110, 4))
x = 180
for i in range(6):
    p = Image.open(os.path.join(HERE, "art", "scrap_%d.png" % i)); s.alpha_composite(p, (x, 8)); x += p.width + 6
s.resize((1260, 330), 0).save(sys.argv[1]) if len(sys.argv) > 1 else None
