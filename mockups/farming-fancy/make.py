"""Mockup: Farming's backdrop in living light, redrawn at the detail of the trees' places and Sailing's. Writes today's art
(kept in today-all*.png) against the new at every time of day, wide and upright, and the loops.
Run: python3 mockups/farming-fancy/make.py (40 s), then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene  # noqa: E402

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ORDER = ("dawn", "day", "dusk", "night")
FX = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "BackdropFx")


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im if im.mode == "RGBA" else None)
    return b


def palette(fr):
    """One palette for a loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    return Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)


def quant(fr, z=1):
    pal = palette(fr)
    return [f.resize((f.width * z, f.height * z), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]


def save(q, path):
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)


def one(a):
    look, tall = a
    rgb = [flat(f) for f in scene.frames(look, tall)]
    if not tall:
        save(quant(rgb), os.path.join(HERE, "farm-%s.gif" % look))
    elif look == "day":
        save(quant(rgb, 2), os.path.join(HERE, "farm-day-tall.gif"))
    return rgb


def today():
    """Today's art, kept beside the mockup so it stays "today" once the new one is built."""
    for tall, (w, h) in ((False, (432, 150)), (True, (144, 256))):
        path = os.path.join(HERE, "today-all%s.png" % ("-tall" if tall else ""))
        if os.path.exists(path):
            continue
        out = Image.new("RGBA", (w, h * 4) if not tall else (w * 4, h))
        for i, look in enumerate(ORDER):
            s = Image.open(os.path.join(FX, "living_farming_%s%s.png" % (look, "_tall" if tall else ""))).convert("RGBA")
            n = s.width // w
            out.paste(s.crop((STILL % n * w, STILL // n * h, STILL % n * w + w, STILL // n * h + h)), (i * w, 0) if tall else (0, i * h))
        out.save(path, optimize=True)


def main():
    today()
    with Pool() as p:
        out = p.map(one, [(k, t) for t in (False, True) for k in ORDER], 1)
    wide, tall = out[:4], out[4:]
    day = []  # a whole day: each look for two seconds, then into the next
    for i in range(4):
        a, b = wide[i], wide[(i + 1) % 4]
        at = [(i * 30 + j) % 48 for j in range(30)]
        day += quant([a[k] for k in at[:22]], 2)
        day += [q for j, k in enumerate(at[22:]) for q in quant([Image.blend(a[k], b[k], (j + 1) / 9)], 2)]
    save(day, os.path.join(HERE, "farm-whole-day.gif"))
    a, b = (Image.open(os.path.join(HERE, n)) for n in ("today-all.png", "today-all-tall.png"))
    was = [flat(a.crop((0, i * 150, 432, i * 150 + 150))) for i in range(4)]
    was_tall = [flat(b.crop((i * 144, 0, i * 144 + 144, 256))) for i in range(4)]
    for i in (1, 2):
        was[i].save(os.path.join(HERE, "today-%s.png" % ORDER[i])); wide[i][STILL].save(os.path.join(HERE, "new-%s.png" % ORDER[i]))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 64 + 4 * (H + 38)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 18), "TODAY", (168, 151, 126), f); d.text((W + 42, 18), "NEW", (243, 205, 117), f)
    for i, look in enumerate(ORDER):
        y = 64 + i * (H + 38)
        for q, im in enumerate((was[i], wide[i][STILL])):
            sheet.paste(im.resize((W, H), 0), (20 + q * (W + 20), y + 28))
            d.text((22 + q * (W + 20), y + 2), look.capitalize(), ((168, 151, 126), (217, 173, 85))[q], small)
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    W, H = 288, 512
    sheet = Image.new("RGB", (20 + 4 * (W + 12), 2 * (H + 44) + 10), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for row, ims in enumerate((was_tall, [q[STILL] for q in tall])):
        d.text((22, 8 + row * (H + 44)), ("TODAY", "NEW")[row], ((168, 151, 126), (243, 205, 117))[row], f)
        for i, im in enumerate(ims):
            sheet.paste(im.resize((W, H), 0), (20 + i * (W + 12), 42 + row * (H + 44)))
    sheet.save(os.path.join(HERE, "3-upright.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (28%)", "A: NEW ART, TODAY'S DIMMING (28%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, (243, 205, 117), f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
