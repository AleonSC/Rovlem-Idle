"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
PLANTS = [
    ("flax_patch", "Flax Patch", "flax"), ("henhouse", "Henhouse", "feather"), ("berry_bush", "Berry Bush", "wild_berries"),
    ("cotton_bush", "Cotton Bush", "cotton"), ("nesting_hedge", "Nesting Hedge", "feather"), ("marsh_herb_beds", "Marsh Herb Beds", "mint"),
    ("mushroom_ring", "Mushroom Ring", "mushroom"), ("flax_field", "Flax Field", "flax"), ("sunfruit_bush", "Sunfruit Bush", "sunfruit"),
    ("cliffside_nests", "Cliffside Nests", "bird_nest"), ("glowcap_hollow", "Glowcap Hollow", "glowcap"),
    ("silverbark_thicket", "Silverbark Thicket", "bark_silver"), ("starbloom_glade", "Starbloom Glade", "starbloom"),
]
SECS = 5.0


def pose(since, p):
    """WorkScene.Pose, a 7-frame clip."""
    if since < .22:
        return 5 if since < .1 else 6
    return 0 if p < .2 else 1 if p < .4 else 2 if p < .6 else 3 if p < .88 else 4


def plant(tid, cuts, since):
    """WorkScene.SetTree: the plant's clip and frame."""
    n = cuts % 5
    if cuts and since < 5 / 14 and n:
        return "shake%d" % n, int(since * 14)
    if cuts and not n and since < 2.1:
        if since < .5:
            return "fell", int(since * 12)
        return ("stump", 0) if since < 1 else ("grow", int((since - 1) * 10))
    return "sway%d" % n, int(since * 4) % 8


def bar(w, tid, name, loot, crew, look, t, OFF=17):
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

        def al(name, k, left, own=0.0):
            a = op("Anim/%s.png" % name)
            s = a.height
            a = a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0)
            a = Image.blend(m.tinted(a, look), a, own)
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        flying = cuts and since * 14 < 10
        n = cuts - 1 if flying else cuts
        al(tid + "_creel", 0 if n == 0 else (n - 1) % 5 + 1, 0)
        clip, k = plant(tid, cuts, since)
        al(tid + "_" + clip, k, 11, .5 if tid in ("glowcap_hollow", "starbloom_glade") else 0.0)
        al(m.WHO[i] + "_forage_iron", pose(since, p), 0)
        if flying:
            al(tid + "_find", int(since * 14), -24)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(loot, 16)
            im.paste(ic, (int(px + (pw - 16) / 2), y + 2), ic)
        if cuts and since < 1:  # the "+n", up off the tree (portrait.uss .close-scene)
            k = 1 - (1 - min(1, since / .9)) ** 2
            top, left = 36 - 44 * k, X + 22 * sc + 20 + cuts % 3 * 14
            g = m.item(loot, 20)
            im.paste(g, (left, int(top)), g)
            d.text((left + 24, int(top)), "+1", font=m.font(18), fill=(243, 205, 117), stroke_width=1, stroke_fill=(0, 0, 0))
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
    looks = ["day", "dawn", "day", "day", "dusk", "dawn", "day", "dusk", "day", "day", "night", "day", "night"]
    crew = [3, 1, 5, 2, 3, 1, 1, 5, 2, 3, 5, 1, 2]
    rows = [bar(1250, *s, c, l, 3 * SECS + .3 + i * .77) for i, (s, l, c) in enumerate(zip(PLANTS, looks, crew))]
    ph = [bar(374, *PLANTS[i], n, l, 3 * SECS + .4) for i, n, l in ((2, 1, "day"), (8, 5, "day"), (10, 3, "night"))]
    n = len(PLANTS)
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * (n + 1) + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + n * (rows[0].height + 10)))
    im.save("mockups/forage-strip/7-built.png")
