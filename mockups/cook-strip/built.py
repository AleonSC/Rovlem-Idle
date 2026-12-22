"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import cook_station  # noqa: E402

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
SECS = 4.0
TINTS = {"night": (212, 200, 206), "dawn": (246, 228, 220), "day": (255, 255, 255), "dusk": (238, 208, 192)}  # FarmStripSky.IndoorTints


def tint(im, look):
    r, g, b, a = im.split()
    return Image.merge("RGBA", [c.point(lambda v, k=k: v * k // 255) for c, k in zip((r, g, b), TINTS[look])] + [a])


def bar(w, tid, name, crew, look, t, burn=False, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the place behind at 3x (its top OFF rows cut off)."""
    verb = "cook_" + cook_station.recipe(tid)[0]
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
    put(m.tinted(op("FarmStrip/clouds_light.png"), look), 0, 0)
    for ln in open(A + "BackdropFx/farmstrip_kitchen_living_%s.txt" % look):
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
    total, room = sum(70 * s for s in scales), 0
    spare = W - total
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else (spare - room) / (crew - 1)
    x = gap if fits else room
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
            a = tint(a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0), look)
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        hand, find = int((at + i * .37) * 12) % 12, op("Anim/%s_find.png" % tid)
        flying = cuts and since * 14 < (14 if i == 0 and burn else find.width // find.height)
        burnt = i == 0 and burn  # yours just burnt
        al(tid + "_work", (5 if cuts and since < .35 else min(4, int(p * 5))) * 6 + hand // 2, 22)
        al(m.WHO[i] + "_" + verb, hand, 0)
        n = cuts - 1 if flying else cuts
        if i == 0 or step >= 150:
            al(tid + "_creel", 0 if n == 0 else (n - 1) % 5 + 1, 64)
        if flying:
            al("cook_burnt" if burnt else tid + "_find", int(since * 14), 22)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(cook_station.recipe(tid)[2], 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += 70 * sc + gap
    if portrait:
        return m.frame_card(im.convert("RGB"), 1)
    f, tx = m.font(11), name.upper()
    tw = d.textlength(tx, font=f) + 34
    x1 = w - 54
    d.rectangle((x1 - tw, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
    gx = x1 - tw + 13
    d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
    d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    show = [("cook_trout", "Trout", 1, "day", 2.5), ("cook_vegetable_soup", "Vegetable Soup", 3, "dawn", 2.5),
            ("cook_pumpkin_pie", "Pumpkin Pie", 5, "night", 3.4), ("brew_mint_tea", "Mint Tea", 1, "dusk", 2.7),
            ("butcher_cow", "Butcher Cow", 2, "day", 2.6), ("cook_salmon", "Salmon", 1, "night", .3),
            ("cook_beef_steak", "Beef Steak", 1, "dawn", .35, True), ("cook_starbread", "Starbread", 5, "day", 1.9)]
    rows = [bar(1250, i, n, c, l, 4 * SECS + t, *b) for i, n, c, l, t, *b in show]
    ph = [bar(374, i, n, c, l, 3 * SECS + t) for i, n, c, l, t in show[:3]]
    h = rows[0].height + 10
    im = Image.new("RGB", (rows[0].width + 24, h * 9 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * h))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 8 * h))
    im.save("mockups/cook-strip/8-built.png")
