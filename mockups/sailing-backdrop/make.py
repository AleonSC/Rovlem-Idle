"""Mockup: Sailing's backdrop redrawn in living light. `python3 make.py [0-5]` (Pillow, numpy); places.py the places, boats.py the
vessels, kit.py the light and water."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import math  # noqa: E402
import random  # noqa: E402

from PIL import Image, ImageDraw  # noqa: E402

import boats  # noqa: E402
import kit  # noqa: E402
import places  # noqa: E402
from kit import TAU, W, Stage  # noqa: E402

BG = (22, 18, 16)


def frame(sid, look, t, tall=False):
    p = places.P[sid]
    h, hz = (256, 140) if tall else (150, 82)
    storm, dome = p.get("storm"), p.get("dome")
    S = Stage(look, h, hz, p.get("dim", 1), p.get("sky"), orb=not (storm or dome))
    if storm or dome:  # their own light: lamps and the crack always tell
        S.lamps = max(S.lamps, .75)
    back = getattr(places, "back_" + sid)(S, t)
    front = getattr(places, "front_" + sid, lambda S, t: [])(S, t)
    kind = p.get("pboat", p["boat"]) if tall else p["boat"]
    at = p["crop"] + 72 if tall else p.get("x", 216)
    wl = hz + p.get("wl", 32) + (0 if sid == "moored" else round(1.4 * math.sin(TAU * t))) + (10 if tall and sid != "moored" else 0)
    b = boats.boat(kind, t, p.get("sail", 1.0) if sid != "moored" else 0)
    ox, oy = at - boats.CX, wl - boats.WL
    S.pool(back + front)
    S.lights += [(x + ox, y + oy, r, c, k) for x, y, r, c, k in b.lights]
    S.sky(t, clouds=0 if dome or storm else 6, seed=len(sid) * 3 + 1, storm=storm)
    if storm and (t < .13 or .22 < t < .27):
        S.amb = tuple(v + .5 for v in S.amb)
    for l in back:
        S.put(l, t)
    if p.get("mist"):
        S.mist(hz - 5, 11, p["mist"], t)
    S.water(p["top"], p["deep"], t, p["chop"], p["mirror"])
    if p.get("mist"):
        S.mist(hz + 2, 5, p["mist"] * .7, t, 12)
    S.mirror(b, ox, oy, wl, t)
    half = boats.KINDS[kind][1]
    r = random.Random(3)
    over = [l for l in front if sid != "moored"]
    for l in over:
        S.put(l, t)
    if sid != "moored":  # wake, bow wave and spray
        pts = []
        for i in range(210):
            u = (r.random() + t * r.choice((1, 2))) % 1
            x, y = at + half - 6 - u * (half * 2 + 66), wl + 1 + r.uniform(-.6, 1) * (1 + u * 7)
            if r.random() > u * .75:
                pts += [(x, y), (x + 1, y)]
        S.dots(pts, (238, 248, 252), .62 if look != "night" else .34)
        S.dots([(at + half - 3 + 10 * v * r.uniform(-.2, 1), wl - 8 * math.sin(math.pi * v) * r.random()) for v in [(r.random() + t * 2) % 1 for _ in range(46)]], (250, 254, 255), .75 if look != "night" else .4)
    S.put(b, t, ox, oy)
    if sid == "moored":
        for l in front:
            S.put(l, t)
    if not (storm or dome):
        places.gulls(S, t, 5 if sid != "fishing" else 13, 10, hz - 26)
    if storm:
        r = random.Random(5)
        for _ in range(230):
            y = (r.uniform(0, h) + t * h * 4) % h
            x = (r.uniform(0, W) - y * .35) % W
            S.dots([(x - k * .4, y + k) for k in range(6)], (176, 188, 212), .38)
    return S.finish((p["crop"], 0, p["crop"] + 144, h) if tall else None)


def job(a):
    return frame(*a)


def run(calls):
    with ProcessPoolExecutor() as ex:
        return list(ex.map(job, calls, chunksize=2))


def up(im, k=2):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(ims, cols, labels, path, k=2, gap=10):
    w, h = ims[0].width * k, ims[0].height * k
    rows = -(-len(ims) // cols)
    out = Image.new("RGB", (cols * (w + gap) + gap, rows * (h + gap + 14) + gap), BG)
    d = ImageDraw.Draw(out)
    for i, im in enumerate(ims):
        x, y = gap + i % cols * (w + gap), gap + i // cols * (h + gap + 14)
        d.text((x + 4, y), labels[i], fill=(236, 206, 140))
        z = up(im, k)
        out.paste(z, (x, y + 14), z)
    out.save(os.path.join(HERE, path), optimize=True)


def gif(ims, path, k=2):
    fs = []
    for im in ims:
        o = Image.new("RGB", im.size, BG)
        o.paste(im, (0, 0), im)
        fs.append(o)
    pal = Image.new("RGB", (fs[0].width, fs[0].height * 3))
    for i in range(3):
        pal.paste(fs[i * len(fs) // 3], (0, i * fs[0].height))
    pal = pal.quantize(255, dither=0)
    fs = [up(f.quantize(palette=pal, dither=0), k) for f in fs]
    fs[0].save(os.path.join(HERE, path), save_all=True, append_images=fs[1:], duration=4000 // len(fs), loop=0, optimize=False)


SHOW = {"moored": "dusk", "ferry": "dawn", "fishing": "dawn", "merchant": "day", "coastal": "day", "chart": "dawn", "island": "day", "river": "dusk", "trade": "dusk", "isles": "night", "edge": "day", "firmament": "night"}


def today(sid, look, t=.2):
    """What's in the game now, put together as SailingBackdrop does."""
    from art import living_sailing as L, voyage as vy
    scene = {"moored": "moored", "merchant": "lane", "trade": "lane", "chart": "coastal", "ferry": "harbour", "firmament": "edge"}.get(sid, sid)
    kind = places.P[sid]["boat"]
    im = vy.sky(look, scene == "edge", True)
    f = L.Scene(scene, look).frame(t)
    im.alpha_composite(f)
    v = vy.tinted(vy.vessel(kind, 0 if sid == "moored" else 1)[0], vy.TINT[look])
    x, wl = (130, 118) if sid == "moored" else (216, 114)
    im.alpha_composite(v, (x - vy.CX, wl - vy.WL))
    if sid == "moored":
        im.alpha_composite(vy.lit_pier(look))
    return im


def main(which):
    ids = list(places.P)
    if "0" in which:
        pairs = [("moored", "dusk"), ("coastal", "day"), ("trade", "dusk"), ("isles", "night")]
        new = run([(s, l, .3) for s, l in pairs])
        ims = [q for (s, l), n in zip(pairs, new) for q in (today(s, l), n)]
        sheet(ims, 2, [q for s, l in pairs for q in ("TODAY  " + places.P[s]["name"], "NEW")], "0-today-vs-new.png")
    if "1" in which:
        sheet(run([(s, SHOW[s], .3) for s in ids]), 2, ["%s  (%s)" % (places.P[s]["name"], SHOW[s]) for s in ids], "1-every-place.png")
    if "2" in which:
        c = [(s, l, .3) for s in ("moored", "coastal", "island", "trade") for l in ("dawn", "day", "dusk", "night")]
        sheet(run(c), 4, ["%s  (%s)" % (places.P[s]["name"], l) for s, l, _ in c], "2-times-of-day.png", 1)
    if "3" in which:
        c = [(s, l, .3, True) for s, l in (("moored", "dusk"), ("coastal", "day"), ("river", "dawn"), ("trade", "dusk"), ("isles", "night"), ("firmament", "night"))]
        sheet(run(c), 6, ["%s" % places.P[s]["name"][:22] for s, *_ in c], "3-phone.png")
    if "4" in which:
        n = 32
        todo = [(s, SHOW[s]) for s in ("moored", "coastal", "trade", "isles", "edge")]
        fr = run([(s, l, i / n) for s, l in todo for i in range(n)])
        for j, (s, l) in enumerate(todo):
            gif(fr[j * n:(j + 1) * n], "moving-%s.gif" % s)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "01234")
