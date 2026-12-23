"""Mockup: Fishing's waters (behind the spot list) redrawn. Writes the sheet, a loop per water, all of them moving,
preview.html and the stills page.html needs. Run: python3 make.py (1 min), node shot.js, python3 make.py grid.
today/: the waters as the game shows them now (living light on), kept so a rebuild can still compare."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "ArtGen")]
import deep  # noqa: E402
import waters  # noqa: E402
from kit import H, N, V, W, feather  # noqa: E402

SCENES = {"open": (waters.Open, "OPEN WATER", "while no spot is worked", "open"),
          "coast": (waters.Coast, "COAST", "Shrimp, Mackerel, Sea Bass, Moonray", "coast"),
          "lake": (waters.Lake, "LAKE", "Perch, Pike, Glimmerfin, Mirror Lake, Ferry Landing", "lake"),
          "river": (waters.River, "RIVER", "Trout, Salmon, Catfish, Sturgeon, Sturgeon Falls", "river"),
          "trench": (deep.Trench, "THE DEEP", "Abyssal Trench", "deep"),
          "pool": (deep.Pool, "LEVIATHAN'S POOL", "shares the Trench's water today", "deep"),
          "open-tall": (waters.OpenTall, "OPEN WATER, UPRIGHT", "phones held upright", "open-tall")}
WIDE = [k for k in SCENES if k != "open-tall"]
BG, INK, GOLD, DIM, STILL = (18, 16, 14), (13, 11, 9), (243, 205, 117), (168, 151, 126), 17
BEST = {"trench": 30}  # the frame shown as a still, where 17 misses something (the lure lit)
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


def today():
    """Kept from the game's own art the first time this runs."""
    d = os.path.join(HERE, "today")
    if os.path.exists(os.path.join(d, "open.png")):
        return
    from art import living_backdrops, living_spots
    os.makedirs(d, exist_ok=True)
    for tall in (False, True):
        living_backdrops.frames("fishing", tall)[STILL].save(os.path.join(d, "open-tall.png" if tall else "open.png"))
    for k in ("coast", "lake", "river", "deep"):
        living_spots.frames(k)[STILL].save(os.path.join(d, k + ".png"))


def one(key):
    V.use(1, *((144, 256) if key == "open-tall" else (W, H)), 0, 0)
    s = SCENES[key][0](key)
    fr = [feather(s.frame(i / N)) for i in range(N)]
    f = [flat(x) for x in fr]
    gif([x.resize((432, 768), 0) for x in f] if key == "open-tall" else f, os.path.join(HERE, key + ".gif"))
    k = BEST.get(key, STILL)
    fr[k].save(os.path.join(HERE, key + ".png"))
    q = [np.asarray(x).astype(int) for x in f]
    d = [np.abs(q[i] - q[i - 1]).mean() for i in range(N)]  # d[0] is the seam: last frame to first
    return key, fr[k], f, d


def main():
    today()
    with Pool(4) as p:
        res = {r[0]: r for r in p.map(one, SCENES, chunksize=1)}
    for k, _, _, d in res.values():
        print("%-10s step mean %.2f max %.2f, seam %.2f" % (k, np.mean(d[1:]), max(d[1:]), d[0]))
    old = {k: flat(Image.open(os.path.join(HERE, "today", v[3] + ".png")).convert("RGBA")) for k, v in SCENES.items()}
    f, pad, th = ImageFont.truetype(FONT, 18), 10, 28
    rh = H * 2 + th + pad
    sheet = Image.new("RGB", (W * 4 + pad * 3, rh * len(WIDE)), INK)
    d = ImageDraw.Draw(sheet)
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Fishing waters</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Fishing: the waters behind the spot list</h1><p>Shown at full strength. In the game they sit dimmed behind the cards, and the spot\'s fish swim over them.</p>']
    for i, k in enumerate(WIDE):
        y = rh * i
        d.text((pad + 4, y + 6), SCENES[k][1] + ": TODAY", DIM, f)
        d.text((pad * 2 + W * 2 + 4, y + 6), "NEW", GOLD, f)
        sheet.paste(old[k].resize((W * 2, H * 2), 0), (pad, y + th))
        sheet.paste(flat(res[k][1]).resize((W * 2, H * 2), 0), (pad * 2 + W * 2, y + th))
        html.append('<h2>%s</h2><p>%s</p><img alt="" src="%s.gif">' % (SCENES[k][1], SCENES[k][2], k))
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    with open(os.path.join(HERE, "preview.html"), "w") as o:
        o.write("".join(html) + '<h2>%s</h2><img alt="" src="open-tall.gif" style="width:432px"></body></html>' % SCENES["open-tall"][1])
    out = Image.new("RGB", (432 * 2 + 60, 768 + 72), INK)
    d = ImageDraw.Draw(out)
    for i, (im, n, col) in enumerate(((old["open-tall"], "TODAY", DIM), (flat(res["open-tall"][1]), "NEW", GOLD))):
        d.text((22 + i * 452, 18), n, col, ImageFont.truetype(FONT, 26))
        out.paste(im.resize((432, 768), 0), (20 + i * 452, 56))
    out.save(os.path.join(HERE, "3-upright.png"), optimize=True)
    fr = []
    for t in range(N):  # all six, moving
        im = Image.new("RGB", (W * 2 + 6, (H + 4) * 3), INK)
        for i, k in enumerate(WIDE):
            im.paste(res[k][2][t], ((i % 2) * (W + 6), i // 2 * (H + 4)))
        fr.append(im)
    gif(fr, os.path.join(HERE, "4-all-moving.gif"))


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), INK)
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, AS THE OTHER SKILLS (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
