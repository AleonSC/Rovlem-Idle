"""The Daily tasks page's notices (DailyPanel; mockups/daily-notices), Art/Ui: a parchment for each task (note_card: the wide
page's column; note_strip: a row, 9-sliced to the board's width), its pins (note_pin_0..2) and the bonus plank's wax
seals (note_seal, and note_seal_off, the empty hollow). All shown at 3x, about the scene's own pixel size. The papers carry
their shadow on the cork: the last SHADOW px at the right and bottom.

And the guild's notice board on its own, for the page without the guild hall behind it (mockups/daily-board): board_cork
(tiled), board_frame (9-sliced over it: wood, brass corners, its shadow on the cork) and board_scrap_0..5, the old
notices painted in the hall's own board (living_daily.py WIDE "notes"), a little dimmer. cosmetics.uss sizes them."""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from . import living_daily as hall
from .backdrop_styles import BAYER
from .core import hexc

SHADOW = 2
PINS = (("#d84a3a", "#8a241c"), ("#4a8ad0", "#244c7c"), ("#e0b040", "#8a6420"))


def _paper(w, h, seed):
    rng = random.Random(seed)
    img = Image.new("RGBA", (w + SHADOW, h + SHADOW))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, w + 1, h + 1], fill=(24, 12, 6, 150))
    d.rectangle([0, 0, w - 1, h - 1], fill=hexc("#e9d8b0"))
    d.line([0, 1, 0, h - 1], fill=hexc("#f0e2bf"))
    d.line([w - 1, 0, w - 1, h - 1], fill=hexc("#c3a878"))
    d.line([0, h - 1, w - 1, h - 1], fill=hexc("#a8885a"))
    d.line([0, 0, w - 1, 0], fill=hexc("#f7ecce"))
    for _ in range(w * h // 110):  # flecks in the paper
        x, y = rng.randint(2, w - 5), rng.randint(2, h - 4)
        d.line([x, y, x + rng.randint(0, 1), y], fill=hexc("#dfcca1"))
    shade = (24, 12, 6, 150)
    for _ in range((w + h) // 9):  # worn edges: the shadow shows through the nicks
        if rng.random() < 0.6:
            x = rng.randint(3, w - 12)
            d.line([x, h - 1, x + rng.randint(0, 1), h - 1], fill=shade)
        else:
            y = rng.randint(3, h - 10)
            d.line([w - 1, y, w - 1, y + rng.randint(0, 1)], fill=shade)
    for i in range(6):  # the curled corner
        d.line([w - 6 + i, h - 1 - i, w - 1, h - 1 - i], fill=shade)
        d.line([w - 6, h - 6 + i, w - 1 - i, h - 6 + i], fill=hexc("#c3a878" if i else "#a8885a"))
    return img


def notices(d):
    _paper(88, 95, 3).save(os.path.join(d, "note_card.png"))
    _paper(118, 26, 5).save(os.path.join(d, "note_strip.png"))
    for i, (light, dark) in enumerate(PINS):
        pin = Image.new("RGBA", (4, 5))
        p = ImageDraw.Draw(pin)
        p.rectangle([0, 0, 2, 2], fill=hexc(light))
        p.rectangle([0, 2, 2, 3], fill=hexc(dark))
        p.point((0, 0), fill=hexc("#fff0e0"))
        p.line([3, 3, 3, 4], fill=(40, 20, 8, 115))
        pin.save(os.path.join(d, "note_pin_%d.png" % i))
    for on in (True, False):
        s = Image.new("RGBA", (11, 11))
        for y in range(11):
            for x in range(11):
                r = math.hypot(x - 5, y - 5)
                if r < 5.2:
                    edge, face = ("#7c1e18", "#d2483c" if x + y < 8 else "#b0302c") if on else ("#2e1a0c", "#4a2c16")
                    s.putpixel((x, y), hexc(edge if r > 4 else face))
        if on:
            for x, y in ((3, 4), (4, 5), (5, 6), (6, 5), (7, 4), (8, 3)):  # a tick pressed into the wax
                for k in (0, 1):
                    s.putpixel((x, y + k), hexc("#f6d8b8"))
        s.save(os.path.join(d, "note_seal.png" if on else "note_seal_off.png"))
    board(d)


def _cork(w=96, h=96):
    """The hall board's cork, unlit: flecks over a slow drift of light and dark, wrapping both ways."""
    r = np.random.RandomState(5)
    y, x = np.mgrid[0:h, 0:w]
    v = np.zeros((h, w))
    for _ in range(7):
        fx, fy = r.randint(-3, 4), r.randint(-3, 4)
        v += np.sin(hall.TAU * (fx * x / w + fy * y / h + r.rand()))
    v = np.floor((0.80 + 0.0175 * v) * 20 + BAYER[y % 4, x % 4]) / 20
    rgb = np.array(hall.c("#8a6440"))[None, None] * v[..., None]
    for _ in range(w * h // 13):
        px, py = r.randint(w), r.randint(h)
        rgb[py, px] = np.array(hall.c(("#7a5636", "#9a7048", "#6e4c2e", "#a47a50")[r.randint(4)])) * 0.84
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).convert("RGBA")


def _frame(n=64):
    """The hall board's frame, for slices of 20 px a side: a lit top and left, a dark lip, brass corners, and the shadow
    it throws on the cork."""
    c = hall.c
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
    for k, a in enumerate((120, 96, 60, 30)):  # the shadow under the top and left lips
        d.line([8, 8 + k, e - 7, 8 + k], fill=(20, 10, 4, a))
        if k < 2:
            d.line([8 + k, 9 + k, 8 + k, e - 7], fill=(20, 10, 4, a - 30))
    for bx, sx in ((0, 1), (e, -1)):
        for by, sy in ((0, 1), (e, -1)):  # brass corners, each with a nail
            d.polygon([(bx, by), (bx + 13 * sx, by), (bx, by + 13 * sy)], fill=c("#d0a040" if sy > 0 else "#b4862f"))
            d.line([bx + 13 * sx, by, bx, by + 13 * sy], fill=c("#7a5820"))
            d.line([bx, by, bx + 12 * sx, by], fill=c("#ecc464" if sy > 0 else "#7a5820"))
            xs, ys = sorted((bx + 3 * sx, bx + 4 * sx)), sorted((by + 3 * sy, by + 4 * sy))
            d.rectangle([xs[0], ys[0], xs[1], ys[1]], fill=c("#7a5820"))
            d.point((bx + 3 * sx, by + 3 * sy), fill=c("#fff0b0"))
    return img


def board(d):
    _cork().save(os.path.join(d, "board_cork.png"))
    _frame().save(os.path.join(d, "board_frame.png"))
    for i, (_, _, w, h, kind) in enumerate(hall.WIDE["notes"]):
        img = Image.new("RGBA", (w + 6, h + 6))
        hall.Hall.note(None, ImageDraw.Draw(img), (1, 0, w, h, kind), i, -i * 0.23)  # t: its foot at rest
        a = np.asarray(img).astype(float)
        a[..., :3] *= 0.86
        Image.fromarray(a.astype("uint8")).crop(img.getbbox()).save(os.path.join(d, "board_scrap_%d.png" % i))
