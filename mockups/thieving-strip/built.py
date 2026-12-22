"""Lays the built art out with WorkScene.PlaceLanes / PlacePlate's own numbers (run from the repo's root)."""
import math
import re
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores"]
import make as m  # noqa: E402  the farm chores' sheet helpers

A = "Assets/Resources/Art/"
op = lambda p: Image.open(A + p).convert("RGBA")
JOBS = [
    ("npc_farmer", "Farmer"), ("chest_tackle_box", "Tackle Box"), ("npc_guard", "Guard"), ("breakin_jeweller", "Jeweller"),
    ("breakin_warehouse", "Warehouse"), ("npc_noble", "Noble"), ("heist_bank_vault", "Bank Vault"), ("npc_knight", "Knight"),
    ("heist_wizard_tower", "Wizard's Tower"), ("chest_royal_strongbox", "Royal Strongbox"), ("breakin_townhouse", "Townhouse"),
    ("npc_archmage", "Archmage"), ("breakin_estate", "Estate"), ("heist_royal_treasury", "Royal Treasury"),
]
SECS = 4.0
MOTION = {"npc": "creep", "che": "pick", "bre": "pry", "hei": "wheel"}


def pose(since, p, round_):
    """WorkScene.Pose (a pocket) or RoundPose, with thief_poses.py's 40 frames."""
    if since < .22:
        return 24 if since < .1 else 25
    cast = int((since - .22) * 12)
    if round_:
        return 26 + cast if cast < 14 else (cast - 14) % 24
    return 26 + cast if cast < 14 and p < .6 else min(23, int(p * 24))


def bar(w, tid, name, crew, look, t, OFF=17):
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
    total, room = sum(70 * s for s in scales), 38  # TheftSackRoom
    spare = W - total
    fits = crew == 1 or spare >= room * (crew + 1)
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
            a = m.tinted(a.crop((k * s, 0, k * s + s, s)).resize((s * sc, s * sc), 0), look)
            y, l = floor - s * sc, X + left * sc
            if l < w and l + s * sc > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        k, flying = pose(since, p, tid[:3] != "npc"), cuts and since * 14 < 16
        al(tid + "_work", k, 18)
        al(m.WHO[i] + "_" + MOTION[tid[:3]] + "_strip", k, 0)
        n = cuts - 1 if flying else cuts
        if i == 0 or step >= 150:
            al(tid + "_creel", 0 if n == 0 else (n - 1) % 5 + 1, -20)
        if flying:
            al(tid + "_find", int(since * 14), -22)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item("coins", 16)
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
    looks = ["day", "dawn", "night", "dusk", "day", "dusk", "day", "night", "day", "dusk", "dawn", "night", "night", "day"]
    crew = [3, 2, 1, 3, 5, 2, 1, 3, 2, 3, 1, 5, 2, 3]
    ts = [.3, 1.1, 2.4, .5, 2.0, 2.6, .3, 3.6, .4, .35, 1.5, 2.3, .4, .5]
    rows = [bar(1250, *s, c, l, 4 * SECS + t) for s, l, c, t in zip(JOBS, looks, crew, ts)]
    ph = [bar(374, *JOBS[i], n, l, 3 * SECS + .4) for i, n, l in ((0, 1, "day"), (5, 5, "dusk"), (6, 3, "night"))]
    im = Image.new("RGB", (rows[0].width + 24, (rows[0].height + 10) * 15 + 14), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (12, 12 + i * (r.height + 10)))
    for i, r in enumerate(ph):
        im.paste(r, (12 + i * (r.width + 40), 12 + 14 * (rows[0].height + 10)))
    im.save("mockups/thieving-strip/7-built.png")
