"""Lays Farming's built art out with WorkScene.PlaceLanes and FarmScene.PlacePlots' own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
VERB = dict(pull_weeds="weed", sift_weeds="sift", till_soil="harvest", gather_water="haul", plant_seeds="sow", mend_fences="build",
            pick_vegetables="pluck")
SECS = 2.4


def pose(n, since, p):
    if n > 7:
        return n - 2 if since < .1 else n - 1 if since < .22 else min(n - 3, int(p * (n - 2)))
    return 5 if since < .1 else 6 if since < .22 else 0 if p < .2 else 1 if p < .4 else 2 if p < .6 else 3 if p < .88 else 4


def bar(w, tid, name, loot, crew, look, t, OFF=17, plots=False):
    """You at 3x in the middle, workers at 2x a little further back, the forest behind at 3x (its top OFF rows cut off)."""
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
    for ln in open(A + "BackdropFx/farmstrip%s_living_%s.txt" % ("" if plots else "_" + tid, look)):
        q = ln.split()
        if q[0] != "loop":
            continue
        g, n, cols = op("BackdropFx/%s.png" % q[1]), int(q[5]), int(q[6])
        rows = (n + cols - 1) // cols
        cw, ch, i = g.width // cols, g.height // rows, int(t * float(q[4])) % n
        put(g.crop((i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch)), int(q[2]), int(q[3]))
    if plots:
        return field(im, w, look, t)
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
            a = m.tinted(a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0), look)
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        v = VERB[tid]
        a = "%s_%s%s" % (m.WHO[i], v, "_iron" if v in ("harvest", "build") else "")
        k = pose(op("Anim/%s.png" % a).width // 48, since, p)
        al(tid + "_work", k, 22)
        al(a, k, 0)
        if cuts and since * 14 < 9:
            al(tid + "_burst", int(since * 14), 22)
        pw = math.floor(min(104 if i == 0 else 72, step - 4))
        px, y = X + 32 * sc - pw // 2, floor - 4
        d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(217, 173, 85) if i == 0 else (138, 106, 44))
        d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
        ic, bare, tw = m.item(loot, 16), i == 0 and pw < 66, d.textlength("YOU", font=m.font(11)) if i == 0 else 0
        gx = int(px + (pw - tw - (0 if bare else 16 if i else 20)) / 2)
        if not bare:
            im.paste(ic, (gx, y + 2), ic)
            gx += 20
        if i == 0:
            d.text((gx, y + 3), "YOU", font=m.font(11), fill=(239, 227, 204))
        if cuts and since < 1:  # the "+n", up off the tree (portrait.uss .close-scene)
            k = 1 - (1 - min(1, since / .9)) ** 2
            top, left = 36 - 44 * k, X + 22 * sc + 20 + cuts % 3 * 14
            g = m.item(loot, 20)
            im.paste(g, (left, int(top)), g)
            d.text((left + 24, int(top)), "+3", font=m.font(18), fill=(243, 205, 117), stroke_width=1, stroke_fill=(0, 0, 0))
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


def field(im, w, look, t):
    """FarmScene: five plots, you at the first, two farmhands at the far end."""
    narrow = w < 900
    ps, lead = (2, 0) if narrow else (3, 60)
    slot = (w - lead) / 5
    X = [round(lead + slot * (i + .5)) - 18 * ps for i in range(5)]
    d = ImageDraw.Draw(im)

    def al(name, k, sc, x, bottom):
        a = op(name + ".png").crop((k * 48, 0, k * 48 + 48, 48)).resize((48 * sc, 48 * sc), 0)
        x, y = int(x), 144 - bottom - 48 * sc
        im.alpha_composite(m.tinted(a, look), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

    def hands():
        for i in (3, 4):
            al("Anim/worker%d_harvest_iron" % (6 - i), 3, 2, max(-4, X[i] - 20) if narrow else X[i] - 44, 34 if narrow else 26)
    you = lambda: al("Anim/player_harvest_iron", 4, 3, max(-20, X[0] - 38) if narrow else X[0] - 66, 28 if narrow else 20)
    hands()
    if narrow:
        you()
    for i, (clip, k, text, fill) in enumerate((("potato_patch_idle", 0, "HARVEST", 0), ("cabbage_patch_grow", 2, "2m 10s", .7),
                                              ("onion_patch_grow", 1, "5m", .3), ("pumpkin_patch_idle", 0, "RIPE", 0), ("potato_patch_untilled", 0, "PLANT", 0))):
        if "idle" in clip:
            al("FarmStrip/ripe_glow", 0, ps, X[i] + (18 - 24) * ps, 20)
        al("Anim/" + clip, k, ps, X[i], 20)
        pw = int(min(104, slot - 4))
        x, y = X[i] + 18 * ps - pw // 2, 144 - 20 - 4
        d.rectangle((x, y, x + pw - 1, y + 19), fill=(217, 173, 85) if "idle" in clip else (13, 11, 9), outline=(138, 106, 44))
        if fill:
            d.rectangle((x + 1, y + 1, x + 1 + int(pw * fill), y + 18), fill=(60, 96, 48))
        text = "RIPE" if narrow and "idle" in clip else text
        d.text((x + (pw - d.textlength(text, font=m.font(11))) / 2, y + 3), text, font=m.font(11), fill=(30, 20, 8) if "idle" in clip else (239, 227, 204))
    if not narrow:
        you()
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    looks = ["day", "day", "dawn", "day", "night", "dusk", "day"]
    rows = [bar(1250, *c, n, l, 2 * SECS + .3 + i * 2.75) for i, (c, l, n) in enumerate(zip(m.CHORES, looks, (1, 5, 1, 3, 1, 5, 2)))]
    rows.append(bar(1250, "", "", "", 1, "day", 0, plots=True))
    ph = [bar(374, *m.CHORES[0], 1, "day", 2 * SECS + .3), bar(374, *m.CHORES[6], 3, "day", 2 * SECS + .3), bar(374, "", "", "", 1, "day", 0, plots=True)]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 9 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 8 * (rows[0].height + 10)))
    im.save("mockups/farm-chores/7-closer.png")
