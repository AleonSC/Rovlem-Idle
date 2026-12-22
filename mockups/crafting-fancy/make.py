"""Mockup (built): Crafting's workshop in living light, redrawn at the detail of Sailing's and Woodcutting's places. Writes a loop
per time of day, wide and upright, and the old one (kept in today-all*.png) against the new. Run: python3 mockups/crafting-fancy/make.py, then node shot.js, then
python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", "ArtGen"), HERE]
from art.living_crafting import N, Room  # noqa: E402 (built: the scene lives there now)
from cat import cat  # noqa: E402

BG = (18, 16, 14)
STILL = 6
LOOKS = ("dawn", "day", "dusk", "night")
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DIM, GOLD = (168, 151, 126), (243, 205, 117)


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


def one(a):
    look, tall = a
    r = Room(tall)
    fr = [r.frame(look, i) for i in range(N)]
    if not tall:
        for i, f in enumerate(fr):
            cat(f, look, *(("look", i, 6, 92, 72) if look == "day" else ("sleep", i, 4, 338, 128, True)))
    if not tall or look == "dusk":
        z = 3 if tall else 2  # whole pixels, so it stays sharp when shown bigger
        gif([flat(f).resize((f.width * z, f.height * z), 0) for f in fr], os.path.join(HERE, "%s%s.gif" % (look, "-tall" if tall else "")))
    return fr[STILL]


def today(look, tall):
    """The scene before this, kept in today-all*.png."""
    j = LOOKS.index(look)
    if tall:
        return Image.open(os.path.join(HERE, "today-all-tall.png")).crop((j * 144, 0, j * 144 + 144, 256))
    return Image.open(os.path.join(HERE, "today-all.png")).crop((0, j * 150, 432, j * 150 + 150))


def main():
    with Pool() as p:
        out = p.map(one, [(k, t) for t in (False, True) for k in LOOKS], 1)
    wide, tall = out[:4], out[4:]
    today("day", False).save(os.path.join(HERE, "today.png")); wide[1].save(os.path.join(HERE, "new.png"))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 60 + 4 * (H + 34)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 16), "TODAY", DIM, f); d.text((W + 42, 16), "NEW", GOLD, f)
    for j, k in enumerate(LOOKS):
        y = 56 + j * (H + 34)
        for i, im in enumerate((today(k, False), wide[j])):
            sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), y + 26))
            d.text((22 + i * (W + 20), y + 2), k.capitalize(), (217, 173, 85) if i else DIM, small)
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    W, H = 432, 768
    sheet = Image.new("RGB", (20 + 4 * (W + 14), 2 * (H + 48) + 10), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for row, ims in enumerate(([today(k, True) for k in LOOKS], tall)):
        d.text((22, 10 + row * (H + 48)), ("TODAY", "NEW")[row], (DIM, GOLD)[row], f)
        for j, im in enumerate(ims):
            sheet.paste(flat(im).resize((W, H), 0), (20 + j * (W + 14), 46 + row * (H + 48)))
    sheet.save(os.path.join(HERE, "3-upright.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
