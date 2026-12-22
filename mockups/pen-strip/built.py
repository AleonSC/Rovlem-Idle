"""Lays the built art (Art/PenStrip, BackdropFx) out with PenScene.cs's own numbers.
Run: python3 mockups/pen-strip/built.py"""
import make as m
from PIL import Image, ImageDraw

A, FT = 48, 15
FROM = dict(stand=0, walk=4, eat=10, sleep=18, sad=20)


def op(n):
    return m.art("PenStrip/" + n)


def land(pen, look, i):
    im = Image.new("RGBA", (960, 72))
    im.alpha_composite(m.art("FarmStrip/sky_" + look))
    if look == "night":
        im.alpha_composite(m.art("FarmStrip/stars_0"))
    im.alpha_composite(m.art("FarmStrip/clouds_light"))
    for ln in open("%s/BackdropFx/farmstrip_pen_%s_living_%s.txt" % (m.ART, pen, look)):
        q = ln.split()
        if q[0] == "loop":
            g, n, cols = m.art("BackdropFx/" + q[1]), int(q[5]), int(q[6])
            w, h, k = g.width // cols, g.height // ((n + cols - 1) // cols), i % n
            im.alpha_composite(g.crop((k % cols * w, k // cols * h, k % cols * w + w, k // cols * h + h)), (int(q[2]), int(q[3])))
    return im


def bar(w, pen, slots, look):
    """slots: (kind, needs, act, dx, flip, tend) or None."""
    aw, narrow = w // 2, w < 700
    lead, n = 0 if narrow else 6, len(slots)
    sw = (aw - lead) / n
    im = land(pen, look, 7).crop(((960 - aw) // 2, 0, (960 - aw) // 2 + aw, 72))

    def put(s, x, y, tint=True):
        s = m.tinted(s, look) if tint else s
        x, y = round(x), round(y)
        im.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    over = []
    for i, s in enumerate(slots):
        x0 = lead + sw * i
        mid = x0 + round(sw / 2)
        if i and n > 2:
            put(op("divider"), x0 - 2, 34)
            if look != "day":
                put(op("lantern"), x0 - 25, 19, False)
        put(op("straw_small" if narrow else "straw"), mid - (20 if narrow else 44), 52)
        kind, needs, act, dx, flip, tend = s or (None, (0, 0, 0), None, 0, False, None)
        feed = m.FEED.get({"ram": "sheep"}.get((kind or "hen").split("_")[-1], (kind or "hen").split("_")[-1]))
        if not narrow:
            f = 1 + round(needs[0] / 100 * 3) if kind and needs[0] >= 5 else 0
            put(op("trough_" + feed).crop((f * 26, 0, f * 26 + 26, 14)), mid + min(34, int(sw / 2 - 28)), 46)
        if not kind:
            continue
        if tend:
            put(m.art("Anim/player_" + tend).crop((96, 0, 144, 48)), mid - 40, FT)
        k = FROM[act] + 1
        a = op(kind).crop((k * A, 0, k * A + A, A))
        d = op(kind + "_dirt").crop((k * A, 0, k * A + A, A))
        op_ = max(0, min(1, (60 - needs[2]) / 60 * 1.4))
        d.putalpha(d.getchannel("A").point(lambda v: int(v * op_)))
        a = a.copy()
        a.alpha_composite(d)
        if flip:
            b = Image.new("RGBA", (A, A))
            b.paste(a.transpose(Image.FLIP_LEFT_RIGHT), (-11, 0))
            a = b
        put(a, mid + dx - 18, FT)
        fx = "zzz" if act == "sleep" else "flies" if needs[2] < 30 else "hearts" if min(needs) >= 85 and not tend else None
        if fx:
            put(op(fx).crop((9 * A, 0, 10 * A, A)), mid + dx - 18, FT, False)
        low = min(range(3), key=lambda q: needs[q])
        if needs[low] < 35 and not tend:
            over.append(((mid + dx - 9) * 2 - 13, low, feed))
    if n == 2:
        c = round(lead + sw)
        put(op("nest"), c - 17, 50)
        put(op("heart"), c - 4.5, 36, False)
        put(op("nest_front"), c - 15, 52)
    im = im.convert("RGB").resize((w, 144), Image.NEAREST)
    for x, low, feed in over:
        im.paste(op("bubble"), (round(x), 31), op("bubble"))
        ic = m.care_icon(low, feed, 20) if low == 0 else op(("", "play", "groom")[low]).resize((20, 20), Image.NEAREST)
        im.paste(ic, (round(x) + 3, 33), ic)
    big = im.resize((w * 2, 288), Image.NEAREST)
    d = ImageDraw.Draw(big, "RGBA")
    for i, s in enumerate(slots):
        cx = (lead + sw * i + round(sw / 2)) * 2
        m.plate(big, d, cx, min(116, sw * 2 - 4), m.A(s[0].replace("golden_ram", "sheep"), *s[1], tend=s[5]) if s else "empty", 2, 0, narrow)
    return m.framed(big, 2)


if __name__ == "__main__":
    small = [("hen", (58, 72, 80), "eat", 0, False, "feed"), ("duck", (90, 88, 92), "walk", -10, True, None),
             ("rabbit", (74, 22, 70), "sad", -6, False, None), ("golden_hen", (100, 100, 100), "eat", 16, True, None)]
    medium = [("goat", (82, 76, 64), "eat", 16, True, None), ("pig", (70, 66, 14), "sad", -6, False, None),
              ("golden_ram", (78, 52, 60), "walk", -20, False, None), None]
    large = [(k, v, "sleep", -8, False, None) for k, v in (("cow", (95, 90, 88)), ("yak", (66, 60, 74)), ("bison", (80, 74, 66)), ("starry_cow", (72, 60, 55)))]
    breed = [("rabbit", (92, 90, 88), "stand", -10, False, None), ("moon_rabbit", (95, 86, 90), "walk", -6, True, None)]
    m.sheet([("Small pen", bar(1250, "small", small, "day")), ("Medium pen", bar(1250, "medium", medium, "dawn")),
             ("Large pen", bar(1250, "large", large, "night")), ("Breeding pen", bar(1250, "breeding", breed, "dusk"))], "6-built.png")
