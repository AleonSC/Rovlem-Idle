"""Mockup: Mining's own backdrop in living light, redrawn (cavern.py). Writes the loops, the stills the page uses, and
today / new / Woodcutting's side by side. Run: python3 mockups/mining-cavern/make.py, then node shot.js, then
python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cavern import N, frames  # noqa: E402 (puts Tools/ArtGen on the path)
from art import living_backdrops, living_forest  # noqa: E402

BG, INK = (18, 16, 14), (13, 11, 9)
STILL = 20
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer (as mockups/forage-tent-fancy)."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(job):
    kind, tall = job
    if kind == "today":
        path = os.path.join(HERE, "today-tall.png" if tall else "today.png")
        if not os.path.exists(path):  # kept from before it is built
            living_backdrops.frames("mining", tall)[STILL].save(path)
        return Image.open(path).convert("RGBA")
    if kind == "forest":
        return living_forest.frames(tall)[STILL]
    fr = frames(tall)
    name = "cavern-tall" if tall else "cavern"
    fr[STILL].save(os.path.join(HERE, name + ".png"))
    k = 2 if tall else 3
    gif([flat(f).resize((f.width * k, f.height * k), 0) for f in fr], os.path.join(HERE, name + ".gif"))
    return fr[STILL]


def main():
    with Pool(4) as p:
        w, t, ow, ot, fo = p.map(one, (("new", False), ("new", True), ("today", False), ("today", True), ("forest", False)), 1)
    f = ImageFont.truetype(FONT, 26)
    W, H, k = 432 * 3, 150 * 3, 3
    rows = ((ow, "TODAY"), (w, "NEW"), (fo, "WOODCUTTING, FOR COMPARISON"))
    out = Image.new("RGB", (W + 40, (H + 56) * len(rows) + 16), INK)
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(rows):
        d.text((22, 14 + i * (H + 56)), n, (243, 205, 117), f)
        out.paste(flat(im).resize((W, H), 0), (20, 52 + i * (H + 56)))
    out.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    out = Image.new("RGB", (144 * k * 2 + 60, 256 * k + 72), INK)
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(((ot, "TODAY"), (t, "NEW"))):
        d.text((22 + i * (144 * k + 20), 14), n, (243, 205, 117), f)
        out.paste(flat(im).resize((144 * k, 256 * k), 0), (20 + i * (144 * k + 20), 52))
    out.save(os.path.join(HERE, "3-upright.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), INK)
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, AS WOODCUTTING (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, (243, 205, 117), f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
