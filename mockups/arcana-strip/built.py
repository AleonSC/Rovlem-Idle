"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
CHORES = [("cast_hydrate_plots", "Hydrate Plots", "glyph_water", 3.0), ("cast_kindle_forge", "Kindle the Forge", "glyph_fire", 3.5),
          ("cast_quicken_roots", "Quicken Roots", "glyph_mud", 4.0), ("cast_fair_winds", "Fair Winds", "glyph_air", 4.2),
          ("cast_scrying", "Scrying", "glyph_storm", 5.0), ("transmute_silver_gold", "Silver to Gold", "ore_gold", 7.5),
          ("transmute_logs_coal", "Logs to Coal", "coal", 4.5)]
AT, WIDE = -2, 104  # WorkScene.JobAt, JobWide


def pose(n, since, p):
    """WorkScene.Pose."""
    if since < .22:
        return 24 if since < .1 else 25
    cast = int((since - .22) * 12)
    return 26 + cast if 26 + cast < n and p < .6 else min(23, int(p * 24))


def bar(w, tid, name, loot, SECS, crew, look, t, OFF=17):
    """You at 3x in the middle, workers at 2x a little further back, the place behind at 3x (its top OFF rows cut off)."""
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
    units = 96 if sum(96 * k for k in scales) <= W else 70  # JobRoom, LaneUnits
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

        def al(a, left, half=False):
            a = a.resize((a.width * sc, a.height * sc), 0)
            a = Image.blend(a, m.tinted(a, look), 0.5) if half else m.tinted(a, look)  # TargetTint
            y, l = floor - a.height, X + left * sc
            if l < w and l + a.width > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        k = pose(40, since, p)  # WorkScene.JobFrame
        q = (goes - 1 if k >= 24 else goes) % 5 * 40 + k
        al(op("Anim/%s_job.png" % tid).crop((q % 20 * WIDE, q // 20 * 48, q % 20 * WIDE + WIDE, q // 20 * 48 + 48)), AT, True)
        f = pose(26, since, p)
        al(op("Anim/%s_cast_strip_iron.png" % m.WHO[i]).crop((f * 48, 0, f * 48 + 48, 48)), 0)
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
    rows = [bar(1250, *CHORES[i], k, l, CHORES[i][3] * (g + u)) for i, k, l, g, u in (
        (0, 1, "day", 3, .2), (1, 1, "dusk", 4, .8), (2, 1, "dawn", 4, .7), (3, 1, "day", 4, .1), (4, 1, "night", 4, .7), (5, 1, "day", 3, .04),
        (0, 5, "dusk", 3, .5), (1, 4, "night", 3, .5), (4, 5, "day", 3, .8), (6, 5, "night", 3, .5))]
    ph = [bar(374, *CHORES[i], n, "day", CHORES[i][3] * 3.6) for i, n in ((2, 1), (1, 3), (5, 5))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 11 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 10 * (rows[0].height + 10)))
    im.save("mockups/arcana-strip/7-built.png")
