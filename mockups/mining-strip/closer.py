"""Lays the built mine out zoomed in, with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
SECS = 2.4


def pose(since, p):
    return 5 if since < .1 else 6 if since < .22 else 0 if p < .2 else 1 if p < .4 else 2 if p < .6 else 3 if p < .88 else 4


def bar(w, tid, loot, crew, t, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the forest behind at 3x (its top OFF rows cut off)."""
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    ox = (w - 960 * Z) // 2

    def put(a, x, y):
        a = a.resize((a.width * Z, a.height * Z), 0)
        X, Y = ox + x * Z, (y - OFF) * Z
        if X < w and X + a.width > 0 and Y < H and Y + a.height > 0:
            im.alpha_composite(a, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
    put(op("MineStrip/%s.png" % tid), 0, 0)
    for spec in ("minestrip", "minestrip_" + tid):
        for ln in open(A + "BackdropFx/%s.txt" % spec):
            q = ln.split()
            if q[0] != "loop":
                continue
            g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
            rows = (n + cols - 1) // cols
            cw, ch, i = g.width // cols, g.height // rows, int(t * float(q[4])) % n
            put(g.crop((i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch)), int(q[2]), int(q[3]))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    total = sum(70 * s for s in scales)
    spare = W - total
    fits = spare >= 0 or crew == 1
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p = since / SECS

        def al(name, k, left):
            a = op("Anim/%s.png" % name)
            s = a.height
            a = m.tinted(a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0), "day")
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        hit = cuts and since < 4 / 14
        al(tid + ("_hit" if hit else "_idle"), int(since * 14) if hit else int(t * 4) % 4, 22)
        al("%s_mine_iron" % m.WHO[i], pose(since, p), 0)
        if i:
            pw = math.floor(min(92, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic, tx = m.item(loot, 16), "%.1fs" % (SECS - since) if pw >= 60 else ""
            gx = int(px + (pw - 16 - (4 + d.textlength(tx, font=m.font(11)) if tx else 0)) / 2)
            im.paste(ic, (gx, y + 2), ic)
            d.text((gx + 20, y + 3), tx, font=m.font(11), fill=(239, 227, 204))
        if cuts and since < 1:  # the "+n", up off the tree (portrait.uss .close-scene)
            k = 1 - (1 - min(1, since / .9)) ** 2
            top, left = 36 - 44 * k, X + 22 * sc + 20 + cuts % 3 * 14
            g = m.item(loot, 20)
            im.paste(g, (left, int(top)), g)
            d.text((left + 24, int(top)), "+3", font=m.font(18), fill=(243, 205, 117), stroke_width=1, stroke_fill=(0, 0, 0))
        x += 70 * sc + gap
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    rows = [bar(1250, "rock_" + r, l, c, 5 * SECS + .3 + i * 2.6) for i, (r, l, c) in enumerate(
        (("copper", "ore_copper", 1), ("coal", "coal", 2), ("ruby", "ruby", 3), ("aurorite", "ore_aurorite", 5)))]
    ph = [bar(374, "rock_" + r, l, c, 3 * SECS + .3) for r, l, c in (("copper", "ore_copper", 1), ("coal", "coal", 2), ("ruby", "ruby", 5))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 5 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 4 * (rows[0].height + 10)))
    im.save("mockups/mining-strip/6-closer.png")
