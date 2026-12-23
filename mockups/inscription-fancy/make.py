"""Mockup: Inscription's library in living light, redrawn at the detail of Sailing's and Woodcutting's places. Writes a loop per time
of day, wide and upright, and today against new (the old art is kept in today-all*.png).
Run: python3 mockups/inscription-fancy/make.py, then node shot.js, then python3 make.py grid.
python3 make.py stills: the still pictures alone (3 s)."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "ArtGen")]
from room import LOOKS, N, Library  # noqa: E402

BG = (18, 16, 14)
STILL = 8
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DIM, GOLD = (168, 151, 126), (243, 205, 117)
name = lambda n: os.path.join(HERE, n)  # noqa: E731


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)


def some(a):
    """A run of a loop's frames."""
    look, tall, run = a
    lib = Library(tall)
    return [lib.frame(look, i) for i in run]


def save(a):
    fr, z, path = a
    gif([flat(f).resize((f.width * z, f.height * z), 0) for f in fr], path)


def today():
    """The old art, drawn once and kept."""
    if not os.path.exists(name("today-all.png")):
        from art import living_inscription as old
        for tall, size, f in ((False, (432, 600), "today-all.png"), (True, (576, 256), "today-all-tall.png")):
            sheet = Image.new("RGBA", size)
            for k, look in enumerate(LOOKS):
                sheet.paste(old.frames(look, tall)[6], (k * 144, 0) if tall else (0, k * 150))
            sheet.save(name(f), optimize=True)
    a, b = Image.open(name("today-all.png")), Image.open(name("today-all-tall.png"))
    return [a.crop((0, k * 150, 432, k * 150 + 150)) for k in range(4)], [b.crop((k * 144, 0, k * 144 + 144, 256)) for k in range(4)]


def main(loops=True):
    with Pool() as p:
        stills = p.map(some, [(k, t, [STILL]) for t in (False, True) for k in LOOKS], 1)
        if loops:  # each in four runs, so every core stays busy
            todo = [(k, False) for k in LOOKS] + [("dusk", True)]
            runs = p.map(some, [(k, t, range(q, q + 12)) for k, t in todo for q in range(0, N, 12)], 1)
            p.map(save, [(sum(runs[n * 4:n * 4 + 4], []), 3 if t else 2, name(k + ("-tall" if t else "") + ".gif")) for n, (k, t) in enumerate(todo)], 1)
    wide, tall = [s[0] for s in stills[:4]], [s[0] for s in stills[4:]]
    was, was_tall = today()
    was[2].save(name("today.png")); wide[2].save(name("new.png"))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 60 + 4 * (H + 34)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 16), "TODAY", DIM, f); d.text((W + 42, 16), "NEW", GOLD, f)
    for j, k in enumerate(LOOKS):
        y = 56 + j * (H + 34)
        for i, im in enumerate((was[j], wide[j])):
            sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), y + 26))
            d.text((22 + i * (W + 20), y + 2), k.capitalize(), (217, 173, 85) if i else DIM, small)
    sheet.save(name("0-today-vs-new.png"), optimize=True)
    W, H = 432, 768
    sheet = Image.new("RGB", (20 + 4 * (W + 14), 2 * (H + 48) + 10), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for row, ims in enumerate((was_tall, tall)):
        d.text((22, 10 + row * (H + 48)), ("TODAY", "NEW")[row], (DIM, GOLD)[row], f)
        for j, im in enumerate(ims):
            sheet.paste(flat(im).resize((W, H), 0), (20 + j * (W + 14), 46 + row * (H + 48)))
    sheet.save(name("3-upright.png"), optimize=True)
    flat(wide[3]).resize((1728, 600), 0).save(name("4-close-up.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [name("tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(name("2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main(sys.argv[1:] != ["stills"])
