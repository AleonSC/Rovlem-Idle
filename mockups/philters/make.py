"""Placeholder art for the mockup, into art/: the six philters, the casting scene, the sanctum behind the cards. python3 mockups/philters/make.py [sheet.png]"""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [os.path.join(ROOT, "Tools", "ArtGen")]
from PIL import Image, ImageDraw  # noqa: E402

from art import arcana_poses as P  # noqa: E402
from art.core import STYLES, hexc, render, shade  # noqa: E402

A = os.path.join(ROOT, "Assets", "Resources", "Art")
OUT = os.path.join(HERE, "art")
op = lambda p: Image.open(os.path.join(A, p)).convert("RGBA")
save = lambda im, n: im.save(os.path.join(OUT, n + ".png"), optimize=True)

# id: the potion it starts from, its glyph, how many, the brew's dark / mid / light, the sign in it ("#" bright, "+" half)
PHILTERS = {
    "storm": ("lavender_focus", "storm", 4, ("#1d2f6e", "#3a62c8", "#7fb0ff"), "#fff3a0", ["....##.", "...##..", "..##...", ".#####.", "...##..", "..##...", ".##....", ".#....."]),
    "mist": ("barkskin_tonic", "steam", 4, ("#5c7488", "#94b2c4", "#cfe2ea"), "#ffffff", [".......", ".###..#", "#..##+.", ".......", ".+##..#", "#...##.", ".......", "..###+."]),
    "mirror": ("thyme_haste", "smoke", 5, ("#5a2f86", "#9a5ecb", "#d9b2f6"), "#ffffff", ["...+...", "#..+..#", "##.+.##", "###+###", "###+###", "##.+.##", "#..+..#", "...+..."]),
    "midas": ("moonleaf_fortune", "magma", 5, ("#8a4a10", "#d98a1e", "#f8c84a"), "#fff4b8", ["..###..", ".#+++#.", "#+###+#", "#+#..+#", "#+#..+#", "#+###+#", ".#+++#.", "..###.."]),
    "void": ("glowcap_fury", "void", 4, ("#120a20", "#2c1650", "#5a2f98"), "#d68cff", ["..###..", ".#...#.", "#..+..#", "#.+.+.#", "#.+.+.#", "#..+..#", ".#...#.", "..###.."]),
    "star": ("starfruit_swiftness", "soul", 4, ("#0e4a5c", "#1f93a0", "#6fe0d0"), "#fffbe0", ["...#...", "...#...", "..+#+..", "#######", ".+###+.", ".##.##.", ".#...#.", "......."]),
}
BODY = [4, 5, 7, 8, 9, 10, 10, 11, 11, 10, 10, 9, 8, 7, 6, 5]  # half widths, rows 12 to 27: a cut-glass decanter
GOLD, GLASS = [hexc(c) for c in ("#8a5a20", "#d9a03c", "#ffe08a")], hexc("#d4e8f0")


def philter(pid):
    """Cut glass on a gold foot with a jewelled stopper, a sign alight in the brew (Herblore's flasks are round or tall, corked)."""
    dark, mid, light = (hexc(c) for c in PHILTERS[pid][3])
    glow, sign = hexc(PHILTERS[pid][4]), PHILTERS[pid][5]

    def draw(c):
        d = c.d
        row = lambda y, h, col: d.line((16 - h, y, 15 + h, y), fill=col)
        for i, h in enumerate((1, 2, 3, 3, 2)):  # the stopper's jewel
            row(1 + i, h, mid)
            d.point((16 - h, 1 + i), fill=light)
            d.point((15 + h, 1 + i), fill=dark)
        d.point([(15, 2), (14, 3)], fill=(255, 255, 255))
        row(6, 3, GOLD[2]), row(7, 4, GOLD[1])
        for y in (8, 9, 10):  # the neck
            row(y, 3, shade(GLASS, .62)), row(y, 2, GLASS)
        row(11, 5, GOLD[1]), d.line((11, 11, 15, 11), fill=GOLD[2])
        for i, h in enumerate(BODY):
            y = 12 + i
            row(y, h, shade(GLASS, .6)), row(y, h - 1, GLASS)
            for x in range(17 - h, 15 + h):
                if y >= 15:
                    v = math.sin(x * .55 + y * .8) + .5 * math.sin(x * .3 - y * .6)
                    d.point((x, y), fill=light if y == 15 or v > 1.05 else mid if v > -.35 else dark)
        for y, x in enumerate((9, 8, 7, 7, 7)):  # a glint down the left facet
            d.point((x, 16 + y), fill=(255, 255, 255, 230))
        for i, line in enumerate(sign):
            for j, ch in enumerate(line):
                if ch != ".":
                    d.point((12 + j, 17 + i), fill=glow if ch == "#" else tuple((a + b) // 2 for a, b in zip(glow, light)))
        for s in (0, 1):  # gold claws up the sides
            for k, (x, y) in enumerate(((10, 27), (9, 26), (8, 25), (7, 24))):
                d.point((x if not s else 31 - x, y), fill=GOLD[2 - (k + s) % 2])
        row(28, 5, GOLD[0]), row(29, 7, GOLD[1]), row(30, 8, GOLD[0])
        d.line((9, 29, 14, 29), fill=GOLD[2])
    return draw


sprite = functools.lru_cache(None)(lambda pid: render(philter(pid), STYLES["pixel"]))


@functools.lru_cache(None)
def small(item, px):
    """arcana_poses.small for a file or a philter: cut to what's drawn, shrunk to px, outlined."""
    im = sprite(item[1:]) if item[0] == "@" else op("Items/%s.png" % item)
    im = im.crop(im.getbbox())
    k = px / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a > 110 else 0))
    out = Image.new("RGBA", (im.width + 2, im.height + 2))
    out.paste(im, (1, 1), im)
    return P.outline(out)


def cast(pid, im, li, n, t, since):
    """arcana_poses.alchemy with a potion over the plinth and its glyphs circling it, until the light makes them one."""
    base, glyph, count, cols, _, _ = PHILTERS[pid]
    col = hexc(cols[2])[:3]
    u = 0 if since is not None else (t % 7) / .2 / P.IMPACT
    P.shadow(im, 53, 112)
    flying = since is not None and since < .7
    for i in range(n - flying):
        P.put(im, small("@" + pid, 12), *P.CRATE[i])

    def crate(d):
        d.rectangle((90, 34, 111, 46), fill=(168, 116, 72))
        for y in (34, 38, 42):
            d.line((90, y, 111, y), fill=(210, 154, 100) if y == 34 else (122, 80, 52))
        for x in (90, 109):
            d.rectangle((x, 34, x + 2, 46), fill=(196, 146, 76))

    def plinth(d):
        d.rectangle((58, 40, 82, 46), fill=(116, 100, 140))
        for box, c in (((53, 34, 87, 43), (148, 130, 176)), ((53, 33, 87, 41), (186, 170, 214)), ((56, 34, 84, 40), (72, 54, 100))):
            d.ellipse(box, fill=c)
    im.alpha_composite(P.lay(crate)), im.alpha_composite(P.lay(plinth))
    d = ImageDraw.Draw(li)
    d.ellipse((57, 34, 83, 40), outline=col)
    if flying:
        for w, a in ((9, 90), (6, 140), (3, 220)):
            d.rectangle((70 - w * (1 - since), 0, 70 + w * (1 - since), 37), fill=(col if w > 3 else P.WHITE) + (int(a * (1 - since / .7)),))
        P.put(li, small("@" + pid, 17), 70, 21)
        return
    ph, rad = u * 4 + u * u * 5, 14 * (1 - u ** 3)
    its = sorted((math.sin(ph + k * P.TAU / count), 70 + rad * math.cos(ph + k * P.TAU / count)) for k in range(count))
    for s, x in [i for i in its if i[0] <= 0] + [(None, 70)] + [i for i in its if i[0] > 0]:
        if s is None:
            for r, a in ((11, 60), (8, 90)):
                d2 = Image.new("RGBA", im.size)
                ImageDraw.Draw(d2).ellipse((70 - r, 18 - r, 70 + r, 18 + r), fill=col + (int(a * (.5 + u)),))
                im.alpha_composite(d2)
            P.put(im, small(base, 16), 70, 18)
        else:
            P.put(im, small("glyph_" + glyph, 8), x, 26 + 4 * s)


def place(look):
    """The alchemy laboratory as WorkScene lays it (mockups/arcana-strip/built.py), 960 x 65, one still."""
    im = Image.new("RGBA", (960, 65))
    put = lambda a, x, y: im.alpha_composite(a.crop((max(0, -x), max(0, -y), a.width, a.height)), (max(0, x), max(0, y)))
    put(op("FarmStrip/sky_%s.png" % look), 0, 0)
    for ln in open(os.path.join(A, "BackdropFx", "farmstrip_transmute_silver_gold_living_%s.txt" % look)):
        q = ln.split()
        if q[0] == "loop":
            g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
            put(g.crop((0, 0, g.width // cols, g.height // ((n + cols - 1) // cols))), int(q[2]), int(q[3]))
    return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for pid, (_, glyph, _, cols, _, _) in PHILTERS.items():
        save(sprite(pid), pid)
        P.SPELLS[pid] = (glyph, hexc(cols[2])[:3], None)
        P.RUNES.setdefault(glyph, [(1, 1), (3, 1), (2, 2), (2, 3), (1, 4), (3, 4)])
        P.TARGET[pid] = functools.partial(cast, pid)
    for name, pid, stage, k in (("job_void", "void", 3, 11), ("job_storm", "storm", 4, P.RECOVER)):  # circling; the light
        save(P.frame(pid, stage, k), name)
        f = op("Anim/player_cast_strip_iron.png")
        save(f.crop((k * 48, 0, k * 48 + 48, 48)), name + "_you")
    save(place("dusk"), "place")
    for n, w, h in (("living_arcana", 432, 150), ("living_arcana_tall", 144, 256)):
        save(op("BackdropFx/%s.png" % n).crop((0, 0, w, h)), n)
    if len(sys.argv) > 1:  # a contact sheet: beside Herblore's flasks, and small as on a card's list
        sh = Image.new("RGBA", (6 * 170, 400), hexc("#1c1815"))
        for i, pid in enumerate(PHILTERS):
            for im, y, z in ((sprite(pid), 6, 5), (op("Items/%s.png" % PHILTERS[pid][0]), 180, 4), (sprite(pid), 330, 1), (sprite(pid), 320, 2)):
                sh.alpha_composite(im.resize((32 * z, 32 * z), 0), (i * 170 + (5 if z > 1 else 120) + (0 if z != 2 else 20), y))
        sh.save(sys.argv[1])
