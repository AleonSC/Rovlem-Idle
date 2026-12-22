"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
SECS, STAGES = 4.0, (1, 10, 20, 35, 50, 65, 80, 99)  # Home.BuildStages
TINTS = {"night": (168, 180, 220), "dawn": (243, 220, 216), "day": (255, 255, 255), "dusk": (230, 184, 176)}  # FarmStripSky.Tints
MOVES, ROOM, UNITS = ("mould", "glass", "paint"), 94, 70  # WorkScene BuildRoom, LaneUnits


def tint(im, look, glows=False):
    r, g, b, a = im.split()
    t = [(v + 255) // 2 for v in TINTS[look]] if glows else TINTS[look]
    return Image.merge("RGBA", [c.point(lambda v, k=k: v * k // 255) for c, k in zip((r, g, b), t)] + [a])


def bar(w, nid, verb, name, crew, look, t, level, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the yard behind at 3x (its top OFF rows cut off)."""
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    ox = (w - 960 * Z) // 2

    def put(a, x, y):
        a = a.resize((a.width * Z, a.height * Z), 0)
        X, Y = ox + x * Z, (y - OFF) * Z
        if X < w and X + a.width > 0 and Y < H and Y + a.height > 0:
            im.alpha_composite(a, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
    put(op("FarmStrip/sky_%s.png" % look), 0, 0)
    if look == "night":
        put(op("FarmStrip/stars_0.png"), 0, 0)
    put(m.tinted(op("FarmStrip/clouds_light.png"), look), 0, 8)
    stage = sum(level >= v for v in STAGES) - 1
    for ln in open(A + "BackdropFx/farmstrip_yard%d_living_%s.txt" % (stage, look)):
        q = ln.split()
        if q[0] != "loop":
            continue
        g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
        rows = (n + cols - 1) // cols
        cw, ch, i = g.width // cols, g.height // rows, int(t * float(q[4])) % n
        put(g.crop((i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch)), int(q[2]), int(q[3]))
    tag = 0
    if portrait and crew > 2 and (UNITS * (3 + 2 * (crew - 1))) > w - 8:
        crew, tag = 2, crew - 2
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = ROOM if ROOM * sum(scales) <= W else UNITS
    spare = W - units * sum(scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    repair = nid.startswith("repair_")
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p = since / SECS

        def al(clip, k, left, glows=False):
            a = op("Anim/%s.png" % clip)
            s = a.height
            a = tint(a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0), look, glows)
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        hand, done = int((at + i * .37) * 12) % 12, nid + ("_burst" if repair else "_find")
        flying = cuts and since * 14 < op("Anim/%s.png" % done).width // op("Anim/%s.png" % done).height
        spin = 12 if verb in MOVES else 1
        al(nid + "_work", min(4, int(p * 5)) * spin + hand % spin, 22, nid == "build_window_pane")
        al(m.WHO[i] + "_build_" + verb, min(4, int(p * 5)) * 12 + hand, 0)
        n = cuts - 1 if flying else cuts
        if not repair and (crew == 1 or units == ROOM):
            al(nid + "_creel", 0 if n == 0 else (n - 1) % 5 + 1, 64)
        if flying:
            al(done, int(since * 14), 22)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item("plank" if repair else nid[6:], 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += units * sc + gap
    tx = "+%d WORKERS" % tag if tag else name.upper()
    if portrait and not tag:
        return m.frame_card(im.convert("RGB"), 1)
    f = m.font(11)
    tw = d.textlength(tx, font=f) + 34
    x1 = w - (8 if portrait else 54)
    d.rectangle((x1 - tw, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
    gx = x1 - tw + 13
    d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
    d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    show = [("build_plank_oak", "saw", "Oak Plank", 1, "day", 1.4, 1), ("build_brick", "mould", "Brick", 3, "dawn", 3.4, 12),
            ("build_oak_bookshelf", "join", "Oak Bookshelf", 5, "day", 2.45, 38), ("build_window_pane", "glass", "Window Pane", 1, "night", 1.45, 22),
            ("build_great_hearth", "lay", "Great Hearth", 1, "dusk", 2.6, 68), ("build_hill_painting", "paint", "Hill Painting", 5, "night", .45, 85),
            ("build_four_poster_bed", "join", "Four-Poster Bed", 2, "dusk", 3.3, 55), ("build_golden_statue", "paint", "Golden Statue", 1, "dawn", 3.0, 99)]
    rows = [bar(1250, i, v, n, c, l, 4 * SECS + t, k) for i, v, n, c, l, t, k in show]
    ph = [bar(374, i, v, n, c, l, 3 * SECS + t, k) for i, v, n, c, l, t, k in (show[0], ("repair_roof", "join", "Fix the roof", 1, "dusk", 2.2, 6), show[2])]
    h = rows[0].height + 10
    im = Image.new("RGB", (rows[0].width + 24, h * 9 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * h))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 8 * h))
    im.save(sys.argv[1] if len(sys.argv) > 1 else "mockups/construction-strip/8-built.png")
