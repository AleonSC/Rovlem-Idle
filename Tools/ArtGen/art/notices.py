"""The Daily tasks page's notices (DailyPanel with living light on; mockups/daily-notices), Art/Ui: a parchment for each
task (note_card: the wide page's column; note_strip: a row, 9-sliced to the board's width), its pins (note_pin_0..2) and
the bonus plank's wax seals (note_seal, and note_seal_off, the empty hollow). All shown at 3x, about the scene's own
pixel size. The papers carry their shadow on the cork: the last SHADOW px at the right and bottom."""

import math
import os
import random

from PIL import Image, ImageDraw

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
