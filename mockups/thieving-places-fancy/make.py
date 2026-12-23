"""Mockup: Thieving's ten job places (behind the job list while you work a job), redrawn (kit.py, places_a.py,
places_b.py). Writes the sheet, a loop per place, all ten moving, preview.html and the stills page.html needs.
Run: python3 make.py (1 min), node shot.js, python3 make.py grid. today/: the places as the game shows them now."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
import places_a as a  # noqa: E402
import places_b as b  # noqa: E402

N, W, H = kit.N, kit.W, kit.H
PLACES = {"farmstead": (a.Farmstead, "Farmer, Farmhouse Chest"), "docks": (a.Docks, "Fisherman, Tackle Box"),
          "guardhouse": (a.Guardhouse, "Guard, Guardhouse Chest"), "market": (a.Market, "Merchant, Townhouse, Strongbox, Jeweller's Shop"),
          "warehouses": (a.Warehouses, "Courier, Warehouse"), "estate": (b.Estate, "Noble, Noble's Coffer, Country Estate"),
          "bank": (b.Bank, "Banker, Bank Vault"), "barracks": (b.Barracks, "Knight, Barracks, Footlocker"),
          "tower": (b.Tower, "Archmage, Wizard's Tower"), "palace": (b.Palace, "Treasurer, Royal Strongbox, Royal Treasury")}
BG, STILL = (18, 16, 14), 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def flat(im):
    o = Image.new("RGB", im.size, BG)
    o.paste(im, (0, 0), im)
    return o


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer; each colour counts by the root of its use."""
    px = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(px, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(key):
    kit.view()
    s = PLACES[key][0](key)
    fr = [kit.feather(s.frame(i / N)) for i in range(N)]
    f = [flat(x) for x in fr]
    gif(f, os.path.join(HERE, key + ".gif"))
    fr[STILL].save(os.path.join(HERE, key + ".png"))
    q = [np.asarray(x).astype(int) for x in f]
    d = [np.abs(q[i] - q[i - 1]).mean() for i in range(N)]  # d[0] is the seam: last frame to first
    return key, fr[STILL], f, d


def main():
    with Pool(4) as p:
        res = p.map(one, PLACES, chunksize=1)
    for k, _, _, d in res:
        print("%-11s step mean %.2f max %.2f, seam %.2f" % (k, np.mean(d[1:]), max(d[1:]), d[0]))
    f, pad, th = ImageFont.truetype(FONT, 18), 10, 28
    rh = H * 2 + th + pad
    sheet = Image.new("RGB", (W * 4 + pad * 3, rh * len(res)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Thieving job places</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Thieving: the ten job places</h1><p>Shown at full strength. In the game they sit dimmed behind the cards.</p>']
    for i, (k, im, _, _) in enumerate(res):
        y = rh * i
        d.text((pad + 4, y + 6), k.upper() + ": TODAY", (168, 151, 126), f); d.text((pad * 2 + W * 2 + 4, y + 6), "NEW", (243, 205, 117), f)
        sheet.paste(flat(Image.open(os.path.join(HERE, "today", k + ".png")).convert("RGBA")).resize((W * 2, H * 2), 0), (pad, y + th))
        sheet.paste(flat(im).resize((W * 2, H * 2), 0), (pad * 2 + W * 2, y + th))
        html.append('<h2>%s</h2><p>%s: %s</p><img alt="" src="%s.gif">' % (k.upper(), PLACES[k][1], " ".join(PLACES[k][0].__doc__.split()), k))
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    with open(os.path.join(HERE, "preview.html"), "w") as o:
        o.write("".join(html) + "</body></html>")
    out = []
    for t in range(N):  # all ten, moving
        im = Image.new("RGB", (W * 2 + 6, (H + 4) * 5), (13, 11, 9))
        for i, (_, _, fr, _) in enumerate(res):
            im.paste(fr[t], ((i % 2) * (W + 6), i // 2 * (H + 4)))
        out.append(im)
    gif(out, os.path.join(HERE, "3-all-moving.gif"))


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY, NO JOB: THE ALLEY (45%)", "TODAY, ON A JOB (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, AS THE ALLEY (45%)"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, (243, 205, 117), f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
