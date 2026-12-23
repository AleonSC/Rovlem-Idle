"""The five strips from the art as built (Assets/Resources/Art), laid out as make.py does, with WorkScene's own clips and timings; not a
game capture. Run: python3 mockups/quest-strip/built.py <folder for the pictures>."""
import os
import sys
from functools import lru_cache
from multiprocessing import Pool

from PIL import Image

import make as mk  # (goes to the repo's root)

A = "Assets/Resources/Art/"
wk, IDS = mk.wk, mk.IDS
DAY = {"night": (168, 180, 220), "dawn": (243, 220, 216), "day": (255, 255, 255), "dusk": (230, 184, 176)}


@lru_cache(None)
def op(p):
    return Image.open(A + p).convert("RGBA")


def place(step, look, f):
    im = Image.new("RGBA", (960, 72))
    if step == "quest_follow_feathers":
        for name in ["sky_" + look] + ["stars_0"] * (look == "night"):
            im.alpha_composite(op("FarmStrip/%s.png" % name))
        im.alpha_composite(wk.tinted(op("FarmStrip/clouds_light.png"), DAY[look]))
    mined = step == "quest_mine_starstone"
    if mined:
        im.alpha_composite(op("MineStrip/%s.png" % step))
    for ln in open(A + "BackdropFx/" + ("minestrip_" + step if mined else "farmstrip_%s_living_%s" % (step, look)) + ".txt"):
        q = ln.split()
        if q and q[0] == "loop":
            g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
            w, h, i = g.width // cols, g.height // ((n + cols - 1) // cols), f % n
            im.alpha_composite(g.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h)), (int(q[2]), int(q[3])))
    return im


def frames(name):
    a = op("Anim/%s.png" % name)
    return a.width // a.height


def target(step, cuts, since, at):
    """WorkScene.SetTree: a plant's or the starstone's clip and frame."""
    n = cuts % 5
    if cuts and n and int(since * 14) < frames("%s_shake%d" % (step, n)):
        return "shake%d" % n, int(since * 14)
    if cuts and not n:
        fell = frames(step + "_fell") / 12
        if since < fell:
            return "fell", int(since * 12)
        if since < fell + .5:
            return "stump", 0
        if since < fell + 1.3:
            return "grow", int((since - fell - .5) * 10)
    return "sway%d" % n, int(at * 4) % 8


def lane(step, i, at, look="day", caught=False):
    secs, tint, who = wk.SECS[step], wk.TINT.get(step) or DAY[look], wk.WHO[i]
    cuts, since = int(at / secs), at % secs
    p, im = since / secs, wk.blank()
    tint = tuple(tint)

    def put(name, k, left, lit=True):
        b = wk.blank()
        wk.clip(b, name, k, left)
        im.alpha_composite(wk.tinted(b, tint) if lit else b)
    theft = step in ("quest_slip_past", "quest_stake_out")
    flying = cuts and since * 14 < (16 if theft else 10)
    n = cuts - 1 if flying else cuts
    have = 0 if n == 0 else (n - 1) % 5 + 1
    if theft:
        cast = int((since - .22) * 12)
        f = 24 if since < .1 and cuts else 25 if since < .22 and cuts else 26 + cast if cuts and cast < 14 else min(23, int(p * 24))
        wide = op("Anim/%s_work.png" % step).height > 56
        put(step + ("_caught" if caught else "_work"), 1 if caught else f, -22 if wide else 18, False)
        put(who + "_creep_strip", 16 if caught else f, 0)
        put(step + "_creel", have, -20)
        if flying and not caught:
            put(step + "_find", int(since * 14), -22, False)
        return im, p, since, cuts
    c, k = target(step, cuts, since, at)
    put(step + "_" + c, k, 11, step == "quest_follow_feathers")
    if step != "quest_mine_starstone":
        put(step + "_creel", have, 0)
    put(who + {"quest_wade_reeds": "_quest_wade_reeds_strip_iron", "quest_follow_feathers": "_forage_iron", "quest_mine_starstone": "_mine_iron"}[step], wk.seven(since, p), 0)
    if flying and step != "quest_mine_starstone":
        put(step + ("_coins" if step == "quest_wade_reeds" and cuts % 3 else "_find"), int(since * 14), -24)
    return im, p, since, cuts


mk.pl.frame, wk.lane = place, lane

if __name__ == "__main__":
    out, t = os.path.join(sys.argv[1], ""), wk.SECS
    one = [("bar", 760, s, 1, "day", a) for s, a in zip(IDS, (3 * 5 + 2.6, 2 * 4 + 2.6, 3 * 4 + .32, 3 * 4 + 1.4, 2 * 3.2 + .16))]
    crew = [("bar", 760, s, c, "day", 2 * t[s] + a) for s, c, a in zip(IDS, (3, 2, 3, 4, 3), (1.4, 2.7, .5, 1.2, 1.3))]
    fifth = [("bar", 760, s, 1, l, a) for s, l, a in (("quest_wade_reeds", "day", 25.9), ("quest_slip_past", "day", 8.3), ("quest_follow_feathers", "dusk", 20.5), ("quest_stake_out", "day", 14.6), ("quest_mine_starstone", "day", 16.7))]
    with Pool(4) as pool:
        r = pool.map(mk.call, one + crew + fifth, 1)
        film = pool.map(mk.call, [("moving", f) for f in range(48)], 2)
    mk.HERE = out
    rows = []
    for i, s in enumerate(IDS):
        rows += [(mk.NAMES[s][0], "alone", r[i]), ("", "with hired workers", r[5 + i]), ("", "its story", r[10 + i])]
    mk.titled(rows, "strips-built.png", 3)
    pal = Image.new("RGB", (film[0].width, film[0].height * 2))
    pal.paste(film[3], (0, 0))
    pal.paste(film[30], (0, film[0].height))
    pal = pal.quantize(255)
    film = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in film]
    film[0].save(out + "strips-built.gif", save_all=True, append_images=film[1:], duration=83, loop=0)
