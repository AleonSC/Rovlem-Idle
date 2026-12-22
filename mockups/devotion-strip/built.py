"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's and RiteFx's own numbers (run from the repo's root)."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
FLASH = {"solenne": (255, 214, 96), "aurel": (255, 236, 150), "meridane": (84, 214, 226), "varkhul": (255, 92, 40),
         "pellwick": (150, 240, 110), "korrath": (255, 70, 58), "morvaine": (186, 150, 255)}
FIRES = {"night": 1, "dawn": .5, "day": .3, "dusk": .7}  # FarmStripSky.Fires


def cell(name, w, i, h=48):
    g = op("Anim/%s.png" % name)
    cols = g.width // w
    return g.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h))


def bar(w, tid, god, offer, name, crew, look, goes, since, SECS=3.2, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the shrine behind at 3x (its top OFF rows cut off)."""
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    ox, t0 = (w - 960 * Z) // 2, goes * SECS + since

    def put(a, x, y):
        a = a.resize((a.width * Z, a.height * Z), 0)
        X, Y = ox + x * Z, (y - OFF) * Z
        if X < w and X + a.width > 0 and Y < H and Y + a.height > 0:
            im.alpha_composite(a, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
    put(op("FarmStrip/sky_%s.png" % look), 0, 0)
    if look == "night":
        put(op("FarmStrip/stars_0.png"), 0, 0)
    put(m.tinted(op("FarmStrip/clouds_light.png"), look), 0, 0)
    for ln in open(A + "BackdropFx/farmstrip_shrine_%s_living_%s.txt" % (god or "none", look)):
        q = ln.split()
        if q[0] != "loop":
            continue
        g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
        rows = (n + cols - 1) // cols
        cw, ch, i = g.width // cols, g.height // rows, int(t0 * float(q[4])) % n
        put(g.crop((i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch)), int(q[2]), int(q[3]))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = 92 if sum(92 * k for k in scales) <= W else 70  # JobRoom, LaneUnits
    total = sum(units * k for k in scales)
    fits = crew == 1 or W >= total
    gap = (W - total) / (crew + 1) if fits else (W - total) / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    pyre = tid.startswith("pyre_")
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        at = t0 + i * 1.7 * SECS
        n, s = int(at / SECS), at % SECS
        p = s / SECS

        def al(a, left, lit=True, up=0):
            a = a.resize((a.width * sc, a.height * sc), 0)
            a = m.tinted(a, look) if lit else a
            y, l = floor - a.height - up * sc, X + left * sc
            if l < w and l + a.width > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        hand = 24 if s < .1 else 25 if s < .22 else min(23, int(p * 24))  # WorkScene.Pose
        stage = 5 if n and n % 5 == 0 and s < 1.75 else n % 5  # RiteFx.Stage
        k = int(s * 12)
        flare = max(0, 1 - abs(s - .5) * 2) if pyre else 0
        strong = (.35 + stage * .13 + flare * .3) if pyre else .12 + stage * .05
        a = np.asarray(op("Anim/rite_light.png")).astype(float).copy()
        a[..., :3] = [p0 + (q0 - p0) * flare for p0, q0 in zip((255, 138, 50), FLASH.get(god, (255, 138, 50)))]
        a[..., 3] *= strong * FIRES[look] * .5
        al(Image.fromarray(a.astype("uint8"), "RGBA"), 70 - 77, False, 14 - 62)
        al(cell(tid + "_job", 90, stage * 26 + hand), 8)
        verb = "pyre_iron" if pyre else "incense"
        al(op("Anim/%s_%s.png" % (m.WHO[i], verb)).crop((hand * 64, 0, hand * 64 + 64, 64)), 0)
        al(cell(tid + "_fire", 56, 60 + min(k, 23) if stage == 5 else stage * 12 + int(t0 * 12) % 12), 44, False)
        if pyre and stage and k < (24 if stage == 5 else 12):
            al(cell("answer_" + god, 56, (stage - 1) * 12 + k), 44, False)
        if pyre and n and k < 4:
            al(cell("offer_" + offer, 112, 9 + k), -12)
        elif pyre and 15 <= hand < 24:
            al(cell("offer_" + offer, 112, hand - 15), -12)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item("ash" if pyre else tid[5:], 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += units * sc + gap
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
    rows = [bar(1250, *r) for r in (
        ("pyre_normal", "solenne", "wheat", "Kindling Pyre", 1, "day", 7, .5), ("pyre_oak", "aurel", "bar_gold", "Oak Pyre", 1, "dawn", 8, 2.6),
        ("pyre_willow", "meridane", "raw_salmon", "Willow Pyre", 3, "day", 9, .1), ("pyre_ironwood", "varkhul", "bar_iron", "Ironwood Pyre", 1, "dusk", 9, 1.0),
        ("pyre_maple", "pellwick", "ruby", "Maple Pyre", 4, "night", 8, 2.9), ("pyre_yew", "korrath", "iron_sword", "Yew Pyre", 1, "night", 10, .9),
        ("pyre_elderwood", "morvaine", "bones", "Elderwood Pyre", 5, "night", 10, .8), ("make_incense_ash", None, None, "Ash Cone", 1, "day", 8, .8),
        ("make_incense_starbloom", "korrath", None, "Starbloom Incense", 2, "dusk", 9, 2.9))]
    ph = [bar(374, *r) for r in (("pyre_oak", "solenne", "apple", "", 1, "day", 10, .9), ("pyre_yew", "korrath", "steel_sword", "", 3, "dusk", 8, 2.7),
                                 ("make_incense_sage", "aurel", None, "", 5, "day", 9, 1.8))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 10 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 9 * (rows[0].height + 10)))
    im.save("mockups/devotion-strip/7-built.png")
