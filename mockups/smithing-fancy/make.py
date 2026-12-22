"""Mockup: Smithing's lava works in living light, redrawn (scene.py). Writes the loops, the stills the page uses, and today
against new. Run: python3 mockups/smithing-fancy/make.py, then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scene import N, frames  # noqa: E402

BG, GOLD = (18, 16, 14), (243, 205, 117)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def some(a):
    return frames(*a)


def one(a):
    tall, fr = a
    out = lambda n: os.path.join(HERE, n)
    if tall:
        fr[STILL].save(out("works-tall.png"))
        gif([flat(f).resize((288, 512), 0) for f in fr], out("works-tall.gif"))
    else:
        fr[STILL].save(out("works.png"))
        rgb = [flat(f) for f in fr]
        gif(rgb, out("works.gif"))  # the page plays this one
        gif([f.crop((276, 0, 576, 150)).resize((900, 450), 0) for f in rgb], out("works-middle.gif"))
    return fr[STILL]


def today(tall):
    """The loop in the game now, from its own sheets (4 or 14 frames a row)."""
    fx = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "BackdropFx", "living_smithing_%s.png")
    path = os.path.join(HERE, "today-tall.png" if tall else "today.png")
    if not os.path.exists(path):  # kept, so it is still there once this is built
        w, h = (144, 256) if tall else (432, 150)
        im = Image.new("RGBA", (144, 256) if tall else (864, 150))
        for i, n in enumerate(("tall",) if tall else ("0", "1")):
            sheet = Image.open(fx % n).convert("RGBA")
            x, y = STILL % (sheet.width // w) * w, STILL // (sheet.width // w) * h
            im.paste(sheet.crop((x, y, x + w, y + h)), (i * w, 0))
        im.save(path)
    return Image.open(path)


def sheet(ims, k, path, down):
    f = ImageFont.truetype(FONT, 26)
    w, h = ims[0].width * k, ims[0].height * k
    out = Image.new("RGB", (w + 40, (h + 56) * 2 + 16) if down else (w * 2 + 60, h + 72), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(zip(ims, ("TODAY", "NEW"))):
        x, y = (20, i * (h + 56)) if down else (20 + i * (w + 20), 0)
        d.text((x + 2, y + 14), n, GOLD, f)
        out.paste(flat(im).resize((w, h), 0), (x, y + 52))
    out.save(os.path.join(HERE, path), optimize=True)


def main():
    n = os.cpu_count() or 4
    jobs = [(tall, list(range(i, N, n))) for tall in (False, True) for i in range(n)]
    with Pool(n) as p:  # every core draws a share of the frames, then each loop is saved on its own
        parts = dict(zip([(a, b[0]) for a, b in jobs], p.map(some, jobs, 1)))
        w, t = p.map(one, [(tall, [parts[tall, i % n][i // n] for i in range(N)]) for tall in (False, True)], 1)
    mid = (276, 0, 576, 150)  # what shows behind the cards, about
    sheet([today(False).crop(mid), w.crop(mid)], 5, "0-today-vs-new.png", True)
    sheet([today(False), w], 2, "1-whole.png", True)
    sheet([today(True), t], 3, "4-upright.png", False)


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
    out.save(os.path.join(HERE, "3-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
