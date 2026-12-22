"""Mockup: Arcana's sanctum in living light, redrawn at the detail of the trees' places and Sailing's. Writes the one in the
game (kept in today*.png) against the new, wide and upright, and the loops. Run: python3 mockups/arcana-fancy/make.py, then
node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sanctum  # noqa: E402
from art import living_arcana  # noqa: E402

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DARK, DIM, GOLD = (13, 11, 9), (168, 151, 126), (243, 205, 117)


def at(name):
    return os.path.join(HERE, name)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def palette(fr):
    """One palette for the loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    return Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)


def some(a):
    return sanctum.frames(*a)


def loops():
    """The wide and the tall loop, drawn in parts side by side."""
    n = sanctum.N
    parts = [(tall, list(range(i, min(i + 12, n)))) for tall in (False, True) for i in range(0, n, 12)]
    with Pool() as p:
        out = p.map(some, parts, 1)
    half = len(out) // 2
    return [f for o in out[:half] for f in o], [f for o in out[half:] for f in o]


def main():
    if not os.path.exists(at("today.png")):
        living_arcana.frames()[STILL].save(at("today.png"))
        living_arcana.frames(True)[STILL].save(at("today-tall.png"))
    wide, tall = loops()
    wide[STILL].save(at("new.png")); tall[STILL].save(at("new-tall.png"))
    for fr, name, z in ((wide, "sanctum.gif", 2), (tall, "sanctum-tall.gif", 2)):
        rgb = [flat(f) for f in fr]
        pal = palette(rgb)
        q = [f.resize((f.width * z, f.height * z), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb]
        q[0].save(at(name), save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)
    f = ImageFont.truetype(FONT, 26)
    W, H = 432 * 3, 150 * 3
    sheet = Image.new("RGB", (W + 40, 2 * (H + 56) + 10), DARK)
    d = ImageDraw.Draw(sheet)
    for i, (im, t, col) in enumerate(((Image.open(at("today.png")), "TODAY", DIM), (wide[STILL], "NEW", GOLD))):
        d.text((22, 14 + i * (H + 56)), t, col, f)
        sheet.paste(flat(im).resize((W, H), 0), (20, 50 + i * (H + 56)))
    sheet.save(at("0-today-vs-new.png"), optimize=True)
    W, H = 432, 768
    sheet = Image.new("RGB", (2 * (W + 20) + 20, H + 70), DARK)
    d = ImageDraw.Draw(sheet)
    for i, (im, t, col) in enumerate(((Image.open(at("today-tall.png")), "TODAY", DIM), (tall[STILL], "NEW", GOLD))):
        d.text((22 + i * (W + 20), 14), t, col, f)
        sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), 50))
    sheet.save(at("3-upright.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [at("tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), DARK)
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(at("2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
