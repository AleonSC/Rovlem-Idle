"""Mockup: a place of its own behind the skill page for five quest-only nodes, where the page kept the skill's room (built since:
Tools/ArtGen/art/living_quests.py).
Writes a still and a loop per node, today's rooms, the sheet and preview.html.
Run: python3 make.py (all, or the nodes named), node shot.js, python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.living_quests import H, N, SCENES, STILL, W, frames  # noqa: E402

FX = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "BackdropFx")
SKILL = {node: skill for node, (_, skill, _) in SCENES.items()}
QUEST = {"quest_wade_reeds": "THE LANTERN IN THE REEDS", "quest_slip_past": "THE LANTERN IN THE REEDS",
         "quest_follow_feathers": "THE HEN THIEF", "quest_stake_out": "THE HEN THIEF", "quest_mine_starstone": "THE HOLLOW STAR"}
BG, DARK, GOLD = (18, 16, 14), (13, 11, 9), (243, 205, 117)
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
    fr = frames(key)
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
    return "%-22s join %.2f, others %.2f to %.2f, %d KB" % (key, d[-1], d[:-1].min(), d[:-1].max(), os.path.getsize(path(key + ".gif")) // 1024)


def today():
    """The skill rooms the page shows now (living light), one frame of each."""
    for s in sorted(set(SKILL.values())):
        x, y = STILL % 4 * W, STILL // 4 * H
        Image.open(os.path.join(FX, "living_%s.png" % s)).convert("RGBA").crop((x, y, x + W, y + H)).save(path("today_%s.png" % s))


def sheets():
    pad, cell = 12, H * 2 + 40
    out = Image.new("RGB", (W * 4 + pad * 3, cell * len(SCENES) + pad), DARK)
    d = ImageDraw.Draw(out)
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Quest places</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Quest steps: five places of their own</h1><p>Shown at full strength. In the game they would sit dimmed behind the cards.</p>']
    for i, (key, (name, _, cls)) in enumerate(SCENES.items()):
        old, new = (flat(Image.open(path(n)).convert("RGBA")).resize((W * 2, H * 2), 0) for n in ("today_%s.png" % SKILL[key], key + ".png"))
        y = pad + i * cell
        d.text((pad + 4, y), "TODAY: %s'S USUAL ROOM" % SKILL[key].upper(), (168, 151, 126), font(20))
        d.text((pad * 2 + W * 2 + 4, y), name.upper(), GOLD, font(20))
        d.text((pad * 2 + W * 4 - 4, y + 4), QUEST[key], (168, 151, 126), font(15), anchor="ra")
        out.paste(old, (pad, y + 28)); out.paste(new, (pad * 2 + W * 2, y + 28))
        html.append('<h2>%s</h2><p>%s</p><img alt="" src="%s.gif">' % (name.upper(), " ".join(cls.__doc__.split()), key))
    out.save(path("0-today-vs-new.png"), optimize=True)
    with open(path("preview.html"), "w") as f:
        f.write("".join(html) + "</body></html>")


def grid():
    """The page shots (shot.js), today beside new, one row per node."""
    rows = [(k, v[0]) for k, v in SCENES.items()]
    ims = {(k, a): Image.open(path("tmp-%s-%s.png" % (k, a))).convert("RGB") for k, _ in rows for a in ("today", "new")}
    w, h = next(iter(ims.values())).size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * len(rows)), DARK)
    d = ImageDraw.Draw(out)
    for i, (k, name) in enumerate(rows):
        for j, a in enumerate(("today", "new")):
            x, y = 10 + j * (w + 10), i * (h + 56)
            d.text((x + 4, y + 14), "%s: %s" % (name.upper(), a.upper()), GOLD if j else (168, 151, 126), font(24))
            out.paste(ims[k, a], (x, y + 50))
    out.save(path("2-every-page.png"), optimize=True)
    for k, a in ims:
        os.remove(path("tmp-%s-%s.png" % (k, a)))


if __name__ == "__main__":
    if sys.argv[1:] == ["grid"]:
        grid()
    else:
        with Pool() as p:
            for line in p.imap_unordered(one, sys.argv[1:] or list(SCENES), 1):
                print(line, flush=True)
        today()
        sheets()
