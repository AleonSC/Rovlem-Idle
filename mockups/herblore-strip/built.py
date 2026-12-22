"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
ROWS = {"nettle_draught": 1, "ashen_draught": 6, "berry_brawn": 12, "sage_focus": 27, "mint_mending": 34, "mushroom_might": 41, "lavender_focus": 55,
        "moonleaf_fortune": 62, "sunfruit_vigor": 70, "glowcap_fury": 78, "starfruit_swiftness": 86, "starbloom_elixir": 95}  # potion: about its level


def pose(n, since, p):
    """WorkScene.Pose."""
    if since < .22:
        return 24 if since < .1 else 25
    cast = int((since - .22) * 12)
    return 26 + cast if 26 + cast < n and p < .6 else min(23, int(p * 24))


def bar(w, loot, crew, look, t, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the place behind at 3x (its top OFF rows cut off)."""
    H, portrait, Z = 144, w < 700, 3
    tid, name, SECS = "brew_" + loot, loot.replace("_", " "), 3 + ROWS[loot] / 25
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
    for ln in open(A + "BackdropFx/farmstrip_%s_living_%s.txt" % (tid, look)):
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
    units = 98 if sum(98 * k for k in scales) <= W else 70  # RackRoom, LaneUnits
    total = sum(units * k for k in scales)
    fits = crew == 1 or W >= total
    gap = (W - total) / (crew + 1) if fits else (W - total) / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        goes, since = int(at / SECS), at % SECS
        p = since / SECS

        def al(what, f, left, tint=True):
            a = op("Anim/%s.png" % what)
            z = a.height
            a = a.crop((f * z, 0, f * z + z, z)).resize((z * sc, z * sc), 0)
            a = m.tinted(a, look) if tint else a
            y, l = floor - a.height, X + left * sc
            if l < w and l + a.width > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        f, racked = pose(26, since, p), i == 0 or units == 98
        al(tid + "_work", f, 22)
        al(m.WHO[i] + "_brew_strip_iron", f, 0)
        if racked:
            al("brew_rack", 0, 52)
        al(tid + "_glow", f, 22, False)
        al(tid + "_simmer", int(t * 8) % 16, 22, False)
        if racked:  # WorkScene.Shelve
            slot, fly = (goes - 1) % 5, int(since * 14)
            flying = goes > 0 and fly * 64 < op("Anim/%s_find%d.png" % (tid, slot)).width
            al(tid + "_creel", slot if flying else goes % 5, 52, False)
            if flying:
                al("%s_find%d" % (tid, slot), fly, 36, False)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(loot, 16)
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
    at = lambda b, goes, p: (goes + p) * (3 + ROWS[b] / 25)
    shots = [("nettle_draught", 1, "day", 2, .12), ("berry_brawn", 5, "dawn", 3, .5), ("ashen_draught", 1, "dusk", 3, .02), ("mushroom_might", 4, "day", 2, .4),
             ("glowcap_fury", 5, "night", 4, .1), ("lavender_focus", 1, "day", 3, .92), ("mint_mending", 3, "dawn", 4, .6), ("sunfruit_vigor", 5, "dusk", 2, .3),
             ("starfruit_swiftness", 1, "day", 5, .1), ("moonleaf_fortune", 4, "night", 3, .7), ("starbloom_elixir", 1, "dusk", 4, .45)]
    rows = [bar(1250, b, k, l, at(b, g, p)) for b, k, l, g, p in shots]
    ph = [bar(374, b, n, l, at(b, g, p)) for b, n, l, g, p in (("sage_focus", 1, "day", 3, .4), ("ashen_draught", 3, "day", 2, .7), ("starfruit_swiftness", 5, "dawn", 4, .3))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * (len(rows) + 1) + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + len(rows) * (rows[0].height + 10)))
    im.save("mockups/herblore-strip/7-built.png")
