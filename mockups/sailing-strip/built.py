"""Lays the built art out with WorkScene.PlaceLanes', PlaceAboard's and Boat.cs's own numbers (run from the repo's root:
python3 mockups/sailing-strip/built.py [1-4])."""
import functools
import math
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import sail_poses as P  # noqa: E402

A, OUT = "Assets/Resources/Art/", "mockups/sailing-strip/built-"
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
NODES = [("dock_scrub_deck", "Scrubbing the Deck", "coins", 2.5), ("dock_coil_rope", "Coiling Rope", "coins", 2.6), ("dock_top_off_kegs", "Topping Off the Kegs", "coins", 2.8),
         ("dock_load_ship", "Loading the Ship", "coins", 3.0), ("dock_tar_hull", "Tarring the Hull", "coins", 3.2),
         ("crew_ferry", "Harbour Ferry Shiphand", "coins", 3.5), ("crew_fishing_boat", "Fishing Boat Shiphand", "coins", 3.8), ("crew_merchant_ship", "Merchant Ship Shiphand", "coins", 4.0),
         ("sail_coastal_run", "Coastal Run", "raw_trout", 4.5), ("sail_chart_waters", "Chart the Waters", "coins", 5.0), ("sail_island_hop", "Island Hop", "feather", 5.0),
         ("sail_river_trade", "River Trade", "log_maple", 5.5), ("sail_trade_route", "Trade Route", "raw_salmon", 6.0), ("sail_firmament", "The Firmament", "coins", 8.0),
         ("sail_far_isles", "Far Isles", "ore_duskite", 7.0), ("sail_edge_of_map", "Edge of the Map", "ore_starsteel", 8.0)]
BY = {n[0]: n for n in NODES}


def cell(name, n, cols, i, folder="Anim/"):
    g = op(folder + name + ".png")
    rows = -(-n // cols)
    w, h = g.width // cols, g.height // rows
    return g.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h))


def pose(n, since, p):
    """WorkScene.Pose."""
    if since < .22:
        return 24 if since < .1 else 25
    cast = int((since - .22) * 12)
    return 26 + cast if 26 + cast < n and p < .6 else min(23, int(p * 24))


def place(im, tid, look, t, sailed, Z=3, OFF=17):
    """BackdropFx over FarmStripSky."""
    w, ox = im.width, (im.width - 960 * Z) / 2

    def put(a, x, y):
        a, X, Y = a.resize((a.width * Z, a.height * Z), 0), round(ox + x * Z), (y - OFF) * Z
        if X < w and X + a.width > 0 and Y < im.height and Y + a.height > 0:
            im.alpha_composite(a, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
    put(op("FarmStrip/sky_%s.png" % look), 0, 0)
    if look == "night":
        put(op("FarmStrip/stars_0.png"), 0, 0)
    put(m.tinted(op("FarmStrip/clouds_light.png"), look), 0, 0)
    for ln in open(A + "BackdropFx/farmstrip_%s_living_%s.txt" % (tid, look)):
        q = ln.split()
        if q[0] not in ("loop", "slide"):
            continue
        n = int(q[5])
        a, x, y = cell(q[1], n, int(q[6]), int(t * float(q[4])) % n, "BackdropFx/"), int(q[2]), int(q[3])
        if q[0] == "loop":
            put(a, x, y)
        else:
            for i in range(3):
                put(a, (x - sailed * float(q[7])) % 640 - 640 + i * 640, y)


class Boat:
    """Boat.cs: kind -> canvas w, h, waterline, hold x, y, bow, pitch px at rest and in a gust."""
    KINDS = {"skiff": (112, 48, 42) + P.SKIFF_HOLD[:2] + (103,), "ship": (332, 72, 66) + P.SHIP_HOLD[:2] + (300,), "shipsmall": (204, 72, 66) + P.SHIP_HOLD[:2] + (172,)}

    def __init__(self, node, kind, s, t, since, p, kept):
        self.node, self.kind, self.s, self.t, self.since, self.p, self.kept = node, kind, s, t, since, p, kept
        self.w, self.h, self.wl, self.hx, self.hy, self.bow = self.KINDS[kind]
        gust = max(0, 1 - since / .9)
        self.pitch = (1.2 + math.sin(t * 2.1) + 2.2 * gust) * s
        self.bob = round(.7 * s * math.sin(t * 2.1 + 1))
        self.fill = max(gust, min(1, p))

    def heave(self, x):
        """How far down the deck is at x units."""
        return round(self.bob - self.pitch * (x - self.w / 2) / (self.w / 2))

    def draw(self, put, left, bottom):
        """put(image, left, top) with bottom the canvas's."""
        s, top, look = self.s, bottom - self.h * self.s, None
        lvl = min(7, int(self.fill * 7.99))
        if self.fill < .8 and int(self.t * 6) % 2:
            lvl ^= 1
        a = cell("%s_%s" % (self.node, self.kind), 8, 4, lvl)
        full = Image.new("RGBA", (self.w * s, self.h * s))
        full.alpha_composite(a.resize(full.size, 0))
        flying = self.since < .5 and self.kept
        n = self.kept - 1 if flying else self.kept
        n = 0 if self.kept == 0 or n == 0 else (n - 1) % 5 + 1
        h = cell(self.node + "_hold", 6, 6, n)
        full.alpha_composite(h.resize((h.width * s, h.height * s), 0), (self.hx * s, self.hy * s))
        full = full.rotate(math.degrees(math.atan2(self.pitch, self.w * s / 2)), Image.NEAREST, center=(self.w * s / 2, self.wl * s))
        box = Image.new("RGBA", (self.w * s, self.wl * s + s))
        box.alpha_composite(full, (0, max(0, self.bob)), (0, max(0, -self.bob)))
        put(box, left, top)
        self.lamp = None
        if self.kind != "skiff":
            l = Image.new("RGBA", (self.w * s, self.h * s))
            k = op("Anim/ship_lamps.png")
            l.alpha_composite(k.resize((k.width * s, k.height * s), 0))
            l = l.rotate(math.degrees(math.atan2(self.pitch, self.w * s / 2)), Image.NEAREST, center=(self.w * s / 2, self.wl * s))
            put(l, left, top + self.bob, True)

    def front(self, put, left, bottom):
        s, top = self.s, bottom - self.h * self.s
        f = cell(self.kind + "_wake", 14, 4, int(self.t * 14) % 14)
        put(f.resize((f.width * s, f.height * s), 0), left - 28 * s, top + (self.wl - 5) * s)
        k = int(self.since * 12)
        if k < 10:
            a = cell("boat_spray", 10, 10, k)
            put(a.resize((a.width * s, a.height * s), 0), left + (self.bow - 20) * s, top + (self.wl - 24) * s)
        if self.since < .5 and self.kept:
            u, n = self.since / .5, (self.kept - 1) % 5
            x, y = P.lerp(self.bow - 6, self.hx + 4 + n % 4 * 9, u), P.lerp(self.wl - 14, self.hy + 12, u) - 20 * math.sin(math.pi * u)
            a = op("Anim/%s_cargo.png" % self.node)
            put(a.resize((16 * s, 16 * s), 0), left + round(x * s), top + round(y * s))


# WorkScene: where you and the crew stand aboard, px from her canvas's left (Boat.Spots)
SPOTS = {"ship": (22, 192, 316, 434, 522), "shipsmall": (22, 156, 200, 244, 286)}


def bar(w, node, crew, look, t, plates=True):
    _, name, loot, SECS = BY[node]
    H, portrait = 144, w < 700
    im = Image.new("RGBA", (w, H))
    place(im, node, look, t, t * 14 if not node.startswith("dock") else 0)
    pad = 4 if portrait else 12
    W, d = w - 2 * pad, ImageDraw.Draw(im)

    def put(a, x, y, lit=False):
        x += pad
        if x >= w or x + a.width <= 0 or y >= H or y + a.height <= 0:
            return
        im.alpha_composite(a if lit else m.tinted(a, look), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

    def plate(cx, y, step, p):
        pw = math.floor(min(72, step - 4))
        px = pad + cx - pw // 2
        d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
        d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
        ic = m.item(loot, 16)
        im.paste(ic, (px + pw // 2 - 8, y + 2), ic)

    def at(i):
        a = t + i * 1.7 * SECS
        return int(a / SECS), a % SECS, a % SECS / SECS
    scales = [3] + [2] * (crew - 1)
    if node in P.SHIPS:
        kind = "ship" if W >= 620 else "shipsmall"
        goes, since, p = at(0)
        b = Boat(node, kind, 2, t, since, p, goes)
        X = (W - b.w * 2) // 2
        b.draw(put, X, H)
        for i, s in enumerate(scales):
            g, si, p = at(i)
            left, bottom = X + SPOTS[kind][i], 30 if i == 0 else 26
            verb = "ship_strip" if i == 0 else P.CREW[i - 1] + "_strip"
            f = pose(26, si, p)
            a = op("Anim/%s_%s.png" % (m.WHO[i], verb)).crop((f * 64, 0, f * 64 + 64, 64))
            dy = b.heave((SPOTS[kind][i] + 18 * s) / 2)
            put(a.resize((64 * s, 64 * s), 0), left, H - bottom - 64 * s + dy)
            if i:
                plate(left + 36, H - bottom - 4 + dy, 76 if kind == "ship" else 44, p)
        b.front(put, X, H)
    else:
        room = 98 if node in P.SKIFFS else 92
        units = room if sum(room * k for k in scales) <= W else 70
        total = sum(units * k for k in scales)
        fits = crew == 1 or W >= total
        first = 0 if fits else 24 if node in P.SKIFFS else 0
        gap = (W - total) / (crew + 1) if fits else (W - total - first) / (crew - 1)
        x = gap if fits else first
        for i, s in enumerate(scales):
            X, g = int(x), at(i)
            goes, since, p = g
            step = W if crew == 1 else units * s + gap - 32 * (s - 2)
            if node in P.SKIFFS:
                bottom = 0 if i == 0 else 16
                b = Boat(node, "skiff", s, t + i * 1.3, since, p, goes)
                left = X - 12 * s
                b.draw(put, left, H - bottom)
                f = pose(26, since, p)
                a = op("Anim/%s_steer_strip.png" % m.WHO[i]).crop((f * 64, 0, f * 64 + 64, 64))
                put(a.resize((64 * s, 64 * s), 0), X, H - bottom - 64 * s + b.heave(26))
                b.front(put, left, H - bottom)
                if i:
                    plate(X + 44 * s, H - bottom - 16, step, p)
            else:
                floor = H - (18 if i == 0 else 26)
                k = pose(40, since, p)  # WorkScene.JobFrame
                n = (goes - 1 if k >= 24 else goes) % 5
                q = n * 40 + k
                a = op("Anim/%s_job.png" % node).crop((q % 20 * 90, q // 20 * 48, q % 20 * 90 + 90, q // 20 * 48 + 48))
                put(a.resize((90 * s, 48 * s), 0), X + 8 * s, floor - 48 * s)
                size = P.WIDTH[node]
                f = pose(26, since, p) + (((goes - 1) if since < .22 else goes) % 5 * 26 if node in P.STAGED else 0)
                a = op("Anim/%s_%s_sailor.png" % (m.WHO[i], node)).crop((f % 20 * size, f // 20 * size, f % 20 * size + size, f // 20 * size + size))
                put(a.resize((size * s, size * s), 0), X, floor - size * s)
                if i:
                    plate(X + 32 * s, floor - 4, step, p)
            x += units * s + gap
    if not portrait:
        fo, tx = m.font(11), name.upper()
        x1 = w - 54
        x0 = x1 - d.textlength(tx, font=fo) - 34
        d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + 13
        d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
        d.text((gx + 11, 21), tx, font=fo, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


def stack(rows, cols=1):
    w, h = max(r.width for r in rows), rows[0].height + 6
    o = Image.new("RGB", (cols * (w + 8), -(-len(rows) // cols) * h), (18, 16, 14))
    for i, r in enumerate(rows):
        o.paste(r, (i % cols * (w + 8), i // cols * h))
    return o


if __name__ == "__main__":
    what, looks = sys.argv[1:] or list("1234"), ("day", "dawn", "dusk", "day", "night")
    if "1" in what:
        stack([bar(700, n[0], 1 if n[0] not in P.SHIPS else 3, looks[i % 5], n[3] * (2 + i % 4) + .3 + i * .37 % 1 * n[3]) for i, n in enumerate(NODES)], 2).save(OUT + "1-every-job.png")
    if "2" in what:
        stack([bar(1180, n, 5, looks[i], BY[n][3] * 3.45) for i, n in enumerate(("dock_tar_hull", "crew_ferry", "sail_island_hop", "sail_trade_route", "sail_edge_of_map"))]).save(OUT + "2-crews.png")
    if "3" in what:
        stack([bar(382, n, c, looks[i % 5], BY[n][3] * 3.6) for i, (n, c) in enumerate((("dock_scrub_deck", 1), ("dock_load_ship", 5), ("crew_fishing_boat", 2), ("sail_coastal_run", 1), ("sail_river_trade", 5), ("sail_far_isles", 5)))], 2).save(OUT + "3-phone.png")
    if "4" in what:
        ns = ["dock_scrub_deck", "crew_fishing_boat", "sail_coastal_run", "sail_trade_route"]
        fr = [stack([bar(700, n, 1 if n not in P.SHIPS else 4, "day", BY[n][3] * 3 + k * .125) for n in ns]) for k in range(80)]
        pal = fr[3].quantize(255, dither=0)
        fr = [f.quantize(palette=pal, dither=0) for f in fr]
        fr[0].save(OUT + "4-moving.gif", save_all=True, append_images=fr[1:], duration=125, loop=0)
