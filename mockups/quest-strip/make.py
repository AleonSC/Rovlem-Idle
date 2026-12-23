"""Mockup: the animated strip over the list for the five quest steps that have a place of their own (mockups/quest-backdrops), laid
out with WorkScene.PlaceLanes / PlacePlate's own numbers: you at 3x, hired workers at 2x with a plate each.
Run: python3 mockups/quest-strip/make.py (a few seconds; "quick": without the moving picture)."""
import importlib.util
import math
import os
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import places as pl  # noqa: E402
import work as wk  # noqa: E402

NAMES = {"quest_wade_reeds": ("Wade the Hollow Reeds", "The Lantern in the Reeds"), "quest_slip_past": ("Slip past the Lightkeepers", "The Lantern in the Reeds"),
         "quest_follow_feathers": ("Follow the Feathers", "The Hen Thief"), "quest_stake_out": ("Stake out the Coop", "The Hen Thief"),
         "quest_mine_starstone": ("Dig up Fallen Starstone", "The Hollow Star")}
IDS = list(NAMES)
BG, GOLD, DIM = (18, 16, 14), (243, 205, 117), (164, 148, 128)
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
Z, OFF, HIGH = 3, 17, 144


def font(n):
    return ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)


def item(name, px):
    return Image.open("Assets/Resources/Art/Items/%s.png" % name).convert("RGBA").resize((px, px), Image.NEAREST)


def framed(im):
    o = Image.new("RGB", (im.width + 12, im.height + 12), (28, 24, 21))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 0, o.width - 1, o.height - 1), outline=(217, 173, 85))
    d.rectangle((3, 3, o.width - 4, o.height - 4), outline=(90, 75, 60))
    o.paste(im.convert("RGB"), (6, 6))
    return o


def bar(w, step, crew=1, look="day", at=0.0, caught=False, f=None):
    portrait = w < 700
    f = int(at * 6) % 24 if f is None else f
    ox = (w - pl.W * Z) // 2
    im = pl.frame(step, look, f).crop((0, OFF, pl.W, OFF + HIGH // Z)).resize((pl.W * Z, HIGH), 0).crop((-ox, 0, -ox + w, HIGH))
    thief = step in ("quest_slip_past", "quest_stake_out")
    pad = 4 if portrait else 12
    inner = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    room = 38 if thief else 0
    spare = inner - sum(70 * s for s in scales)
    fits = crew == 1 or spare >= room * (crew + 1)
    gap = spare / (crew + 1) if fits else (spare - room) / (crew - 1)
    x, d = gap if fits else room, ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), HIGH - (18 if i == 0 else 26)
        width = inner if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        a, p, since, cuts = wk.lane(step, i, at + i * 1.7 * wk.SECS[step], look, caught and i == 0)
        a = a.resize((a.width * sc, a.height * sc), 0)
        l, t = X - wk.OX * sc, floor - wk.FL * sc
        im.alpha_composite(a.crop((max(0, -l), max(0, -t), min(a.width, w - l), min(a.height, HIGH - t))), (max(0, l), max(0, t)))
        loot = wk.LOOT[step]
        if i:
            pw = math.floor(min(72, width - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = item(loot, 16)
            im.paste(ic, (int(px + (pw - 16) / 2), y + 2), ic)
        if cuts and since < 1 and not caught:
            k = 1 - (1 - min(1, since / .9)) ** 2
            top, left = 36 - 44 * k, X + 22 * sc + 20 + cuts % 3 * 14
            g = item(loot, 20)
            im.alpha_composite(g.crop((0, max(0, -int(top)), 20, 20)), (left, max(0, int(top))))
            d.text((left + 24, int(top)), "+1", font=font(18), fill=GOLD, stroke_width=1, stroke_fill=(0, 0, 0))
        x += 70 * sc + gap
    return framed(im)


def today(w, step, at):
    """What shows now: the last thing worked on; the first time, the skill's first."""
    def load(name, path):
        s = importlib.util.spec_from_file_location(name, path)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m
    if step in ("quest_wade_reeds", "quest_follow_feathers"):
        return load("fb", "mockups/forage-strip/built.py").bar(w, "flax_patch", "", "flax", 1, "day", at)
    if step == "quest_mine_starstone":
        return load("mb", "mockups/mining-strip/closer.py").bar(w, "rock_copper", "ore_copper", 1, at)
    return load("tb", "mockups/thieving-strip/built.py").bar(w, "npc_farmer", "", 1, "day", at)


def call(j):
    return {"bar": bar, "today": today, "moving": moving}[j[0]](*j[1:])


def moving(f):
    at = f / 12
    o = Image.new("RGB", (772, 5 * 164 - 8), BG)
    for i, s in enumerate(IDS):  # a whole theft; the others from just before the fifth go lands
        start = wk.SECS[s] * 2 if s in ("quest_slip_past", "quest_stake_out") else wk.SECS[s] * 5 - 1.2
        o.paste(bar(760, s, 1, "day", start + at, f=f // 2 % 24), (0, i * 164))
    return o


def titled(rows, path, cols=1):
    """rows: (title, small print, picture)."""
    cw, ch = rows[0][2].size
    n = (len(rows) + cols - 1) // cols
    o = Image.new("RGB", (24 + cols * (cw + 16) - 16, 12 + n * (ch + 38)), BG)
    d = ImageDraw.Draw(o)
    for i, (a, b, im) in enumerate(rows):
        x, y = 12 + i % cols * (cw + 16), 10 + i // cols * (ch + 38)
        d.text((x + 2, y), a.upper(), font=font(16), fill=DIM if a.startswith("Today") else GOLD)
        d.text((x + cw - 2, y + 3), b.upper(), font=font(11), fill=DIM, anchor="ra")
        o.paste(im, (x, y + 24))
    o.save(os.path.join(HERE, path), optimize=True)


def main(quick):
    t = wk.SECS
    show = {"quest_wade_reeds": 3 * t["quest_wade_reeds"] + 2.6, "quest_slip_past": 2 * 4 + 2.6, "quest_follow_feathers": 3 * 4 + .32, "quest_stake_out": 3 * 4 + 1.4, "quest_mine_starstone": 2 * 3.2 + .16}
    jobs = [j for s in IDS for j in (("today", 690, s, show[s] % 4 + 8), ("bar", 690, s, 1, "day", show[s]))]
    crew = [("bar", 1250, s, c, "day", 2 * t[s] + a) for s, c, a in zip(IDS, (3, 2, 3, 5, 3), (1.4, 2.7, .5, 1.2, 1.3))]
    phone = [("bar", 374, s, c, "day", 2 * t[s] + a) for s, c, a in zip(IDS, (1, 1, 1, 3, 1), (.3, 2.6, 1.8, 1.5, .1))]
    w = t["quest_wade_reeds"]
    story = [("Cut the reeds", ("quest_wade_reeds", w * 3 + 2)), ("The fifth: it floats away", ("quest_wade_reeds", w * 5 + .8)), ("They close again", ("quest_wade_reeds", w * 5 + 2.2)),
             ("Hide", ("quest_slip_past", 9.35)), ("Its lamp comes round: freeze", ("quest_slip_past", 10.6)), ("Caught", ("quest_slip_past", 10.6, True)),
             ("Pick up the trail", ("quest_follow_feathers", 12.3)), ("The fifth: eyes in the burrow", ("quest_follow_feathers", 20.5)), ("More feathers drift down", ("quest_follow_feathers", 21.75)),
             ("Grubb tiptoes by", ("quest_stake_out", 13.5)), ("He looks round", ("quest_stake_out", 14.6)), ("Off with the coin", ("quest_stake_out", 12.6)),
             ("Break off a splinter", ("quest_mine_starstone", 9.7)), ("The fifth: its light goes home", ("quest_mine_starstone", 16.5)), ("Another comes down", ("quest_mine_starstone", 17.35))]
    steps = [("bar", 374, a[0], 1, "day", a[1], len(a) > 2) for _, a in story]
    hours = [("bar", 760, "quest_follow_feathers", 1, l, 12.32) for l in ("dawn", "dusk", "night")]
    with Pool(4) as pool:
        r = pool.map(call, jobs + crew + phone + steps + hours, 1)
        frames = [] if quick else pool.map(call, [("moving", f) for f in range(0, 48)], 2)
    cut = lambda n: [r.pop(0) for _ in range(n)]
    a = cut(10)
    titled([("Today" if i % 2 == 0 else NAMES[IDS[i // 2]][0], NAMES[IDS[i // 2]][0] if i % 2 == 0 else NAMES[IDS[i // 2]][1], im) for i, im in enumerate(a)], "1-today-vs-new.png", 2)
    titled([(NAMES[s][0], "you and %d hired" % (j[3] - 1), im) for s, j, im in zip(IDS, crew, cut(5))], "2-with-workers.png")
    titled([(NAMES[s][0], "", im) for s, im in zip(IDS, cut(5))], "3-phone.png", 3)
    titled([(a, "", im) for (a, _), im in zip(story, cut(15))], "4-what-happens.png", 3)
    titled([("Follow the Feathers", l, im) for l, im in zip(("dawn", "dusk", "night"), cut(3))], "5-by-the-hour.png")
    if frames:
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 2))
        pal.paste(frames[3], (0, 0))
        pal.paste(frames[30], (0, frames[0].height))
        pal = pal.quantize(255)
        out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
        out[0].save(os.path.join(HERE, "6-moving.gif"), save_all=True, append_images=out[1:], duration=83, loop=0)


if __name__ == "__main__":
    main("quick" in sys.argv)
