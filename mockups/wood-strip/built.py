"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import re
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
TREES = [("tree_normal", "Normal Tree"), ("tree_birch", "Birch Tree"), ("tree_oak", "Oak Tree"), ("tree_royal_oak", "Royal Oak"),
         ("tree_willow", "Willow Tree"), ("tree_silverbark", "Silverbark Tree"), ("tree_maple", "Maple Tree"), ("tree_yew", "Yew Tree"),
         ("tree_old_growth_yew", "Old-Growth Yew"), ("tree_ironwood", "Ironwood Tree"), ("tree_elderwood", "Elderwood Tree")]
SECS = 2.4


def pose(since, p):
    return 5 if since < .1 else 6 if since < .22 else 0 if p < .2 else 1 if p < .4 else 2 if p < .6 else 3 if p < .88 else 4


def tree(tid, cuts, since):
    """The state machine's clip and frame (WorkScene.SetTree)."""
    if cuts and cuts % 5 == 0:
        if since < 14 / 12:
            return "fell", int(since * 12)
        since -= 14 / 12 + .5
        if since < 0:
            return "stump", 0
        if since < .5:
            return "grow", int(since * 10)
    elif cuts and since < 5 / 14:
        return "shake%d" % (cuts % 5), int(since * 14)
    return "tall", cuts % 5


def bar(w, tid, name, crew, look, t):
    H, portrait = 144, w < 700
    im = Image.new("RGBA", (w, H))
    ox = (w - 1920) // 2

    def put(a, x, y):
        a = a.resize((a.width * 2, a.height * 2), 0)
        X = ox + x * 2
        if X < w and X + a.width > 0:
            im.alpha_composite(a, (max(0, X), y * 2), (max(0, -X), 0))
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
    total = 140 * crew
    spare = W - total
    fits = spare >= 0 or crew == 1
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    if crew == 1 and W >= 700:
        x = round(W * .36 - 64)
    step = W if crew == 1 else total / crew + gap
    d = ImageDraw.Draw(im)
    for i in range(crew):
        X, floor = int(pad + x), 144 - 18
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p = since / SECS

        def al(name, k, left):
            a = op("Anim/%s.png" % name)
            s = a.height
            a = m.tinted(a.crop((k * s, 0, k * s + s, s)).resize((s * 2, s * 2), 0), look)
            y, l = floor - s * 2, X + left
            if l < w and l + s * 2 > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        clip, k = tree(tid, cuts, since)
        al("%s_%s" % (tid, clip), k, (43 - 32) * 2)
        al("%s_chop_iron" % m.WHO[i], pose(since, p), 0)
        if cuts and since * 14 < 9:
            al(tid + "_burst", int(since * 14), 44)
        pw = math.floor(min(104 if i == 0 else 72, step - 4))
        px, y = X + 64 - pw // 2, floor - 4
        d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(217, 173, 85) if i == 0 else (138, 106, 44))
        d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
        loot = LOOT[tid]
        ic, bare, tw = m.item(loot, 16), i == 0 and pw < 66, d.textlength("YOU", font=m.font(11)) if i == 0 else 0
        gx = int(px + (pw - tw - (0 if bare else 16 if i else 20)) / 2)
        if not bare:
            im.paste(ic, (gx, y + 2), ic)
            gx += 20
        if i == 0:
            d.text((gx, y + 3), "YOU", font=m.font(11), fill=(239, 227, 204))
        top = floor - 96 - 8 - 44 * since
        if cuts and since < .9 and top > -20:
            g = m.item(loot, 28)
            im.paste(g, (X + 20 + cuts % 3 * 14, int(top)), g)
        x += 140 + gap
    f, tx = m.font(11), name.upper()
    tw = d.textlength(tx, font=f) + 34
    x1 = 8 + tw if portrait else w - 54
    d.rectangle((x1 - tw, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
    gx = x1 - tw + 13
    d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
    d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    src = open("mockups/wood-strip/make.py").read()
    LOOT = dict(re.findall(r'"(tree_\w+)": \("[^"]+", "(\w+)"', src))
    looks = ["day", "dawn", "day", "dusk", "dawn", "night", "day", "day", "dusk", "day", "night"]
    crew = [1, 3, 5, 1, 2, 5, 1, 3, 1, 5, 2]
    rows = [bar(1250, *t, c, l, 5 * SECS + .3 + i * 2.55) for i, (t, l, c) in enumerate(zip(TREES, looks, crew))]
    ph = [bar(374, *TREES[i], n, l, 3 * SECS + .2) for i, n, l in ((0, 1, "day"), (6, 5, "day"), (10, 3, "night"))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 12 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 11 * (rows[0].height + 10)))
    im.save("mockups/wood-strip/7-built.png")
