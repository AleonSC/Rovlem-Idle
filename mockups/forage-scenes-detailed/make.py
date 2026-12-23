"""Mockup: Foraging's 13 plant scenes at the detail of Woodcutting's trees, each the place it is today. Writes a still and a
loop per plant, the sheets and preview.html. Run: python3 make.py (all, or the plants named), node shot.js, python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from plants import FPS, H, N, V, W, feather  # noqa: E402
from scenes import SCENES  # noqa: E402

TODAY = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "ForageBackdrops")
BG, DARK, GOLD, STILL = (18, 16, 14), (13, 11, 9), (243, 205, 117), 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def path(n):
    return os.path.join(HERE, n)


def font(n):
    return ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def one(key):
    V.use(1, W, H, 0, 0)
    s = SCENES[key][1](key)
    fr = [feather(s.frame(i / N)) for i in range(N)]
    fr[STILL].save(path(key + ".png"))
    f = [flat(a) for a in fr]
    a = np.concatenate([np.asarray(q).reshape(-1, 3) for q in f[::6]])  # one palette for the loop: still pixels never shimmer
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(200, method=Image.Quantize.MEDIANCUT, kmeans=2, dither=Image.Dither.NONE)
    q = [g.quantize(palette=pal, dither=Image.Dither.NONE) for g in f]
    q[0].save(path(key + ".gif"), save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)
    z = np.stack([np.asarray(g, dtype=np.int16) for g in f])
    d = np.abs(z - np.roll(z, -1, 0)).mean((1, 2, 3))  # each frame against the next; the last one is the loop's join
    return "%-19s join %.2f, others %.2f to %.2f, %d KB" % (key, d[-1], d[:-1].min(), d[:-1].max(), os.path.getsize(path(key + ".gif")) // 1024)


def sheets():
    pad, cell = 12, H * 2 + 40
    out = Image.new("RGB", (W * 4 + pad * 3, cell * len(SCENES) + pad), DARK)
    each = Image.new("RGB", (W * 4 + pad * 3, cell * 7 + pad), DARK)
    d, e = ImageDraw.Draw(out), ImageDraw.Draw(each)
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Plant scenes</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Foraging: the 13 plant scenes</h1><p>Shown at full strength. In the game they sit dimmed behind the cards.</p>']
    for i, (key, (name, cls)) in enumerate(SCENES.items()):
        old = flat(Image.open(os.path.join(TODAY, key + ".png")).convert("RGBA")).resize((W * 2, H * 2), 0)
        new = flat(Image.open(path(key + ".png"))).resize((W * 2, H * 2), 0)
        y = pad + i * cell
        d.text((pad + 4, y), name.upper() + ": TODAY", GOLD, font(20)); d.text((pad * 2 + W * 2 + 4, y), "NEW", GOLD, font(20))
        out.paste(old, (pad, y + 28)); out.paste(new, (pad * 2 + W * 2, y + 28))
        x, y = pad + i % 2 * (W * 2 + pad), pad + i // 2 * cell
        e.text((x + 4, y), name.upper(), GOLD, font(20)); each.paste(new, (x, y + 28))
        html.append('<h2>%s</h2><p>%s</p><img alt="" src="%s.gif">' % (name.upper(), " ".join(cls.__doc__.split()), key))
    out.save(path("0-today-vs-new.png"), optimize=True)
    each.save(path("3-every-place.png"), optimize=True)
    with open(path("preview.html"), "w") as f:
        f.write("".join(html) + "</body></html>")


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    names = [path("tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), DARK)
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, font(24))
        out.paste(im, (x, y + 50))
    out.save(path("2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    if sys.argv[1:] == ["grid"]:
        grid()
    else:
        with Pool() as p:
            for line in p.imap_unordered(one, sys.argv[1:] or list(SCENES), 1):
                print(line, flush=True)
        sheets()
