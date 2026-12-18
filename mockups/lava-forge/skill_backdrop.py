"""Mockup: Smithing's skill backdrop (the scene behind the node list, Art/Backdrops/smithing, 432x150) as an
underground forge powered by a lava stream. The work-scene strip above the list stays as it is.
Lava falls from a fissure into a pool, runs along a stone channel past a sluice gate, turns an iron paddle wheel
(its shaft works the bellows) and pours into the great furnace through an iron inlet. Anvil, quench trough and bars
in front. Uses the real backdrop kit, so it matches the other skills' backdrops. Run: python3 skill_backdrop.py"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.core import hexc  # noqa: E402
from art.backdrop_kit import H, W, finish, glow, bricks, wx, wn  # noqa: E402
from art.backdrop_workshops import _floor, _fire  # noqa: E402

LAVA = ["#6a160a", "#b0301a", "#e0582a", "#f59a2f", "#ffd36a", "#fff2b0"]
GROUND = -12                # the forge's floor sits above the top edge: this scene is only what lies under it
RIV_TOP, RIV_BOT = 124, 134  # the underground lava river
FALL_X = wx(52)
LIFT_X = W // 2 + 16        # the bucket lift: under the furnace in the work scene above (solo, its lane is centred)
WHEEL_X = wx(88)


def lava_band(d, x0, x1, top, bot):
    for y in range(top, bot + 1):
        m = abs(y - (top + bot) / 2) / ((bot - top) / 2)
        d.line([x0, y, x1, y], fill=hexc(LAVA[3] if m < 0.35 else LAVA[2] if m < 0.75 else LAVA[1]))


def forge_above(img, rng):
    """The forge on the surface: brick walls, the furnace standing on the floor, tools, anvil, bars."""
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, GROUND - 1, ["#3a3430", "#342e2a", "#2e2926", "#3e3632"], "#1a1614", rng, 14, 6)
    fx = LIFT_X
    d.rectangle([fx - 8, 0, fx + 8, 16], fill=hexc("#2e2724"))  # chimney
    bricks(d, fx - 7, 0, fx + 7, 16, ["#3e3430", "#443a34"], "#1a1614", rng, 6, 4)
    d.polygon([(fx - 24, 28), (fx + 24, 28), (fx + 10, 16), (fx - 10, 16)], fill=hexc("#3a302a"))
    d.line([fx - 24, 28, fx + 24, 28], fill=hexc("#6a5a4e"))
    bricks(d, fx - 22, 29, fx + 22, GROUND - 1, ["#4e423a", "#463a34", "#544840"], "#1a1614", rng, 9, 4)
    d.rectangle([fx - 12, 40, fx + 12, GROUND - 4], fill=hexc("#1a0c06"))
    d.pieslice([fx - 12, 34, fx + 12, 46], 180, 360, fill=hexc("#1a0c06"))
    lava_band(d, fx - 11, fx + 11, GROUND - 10, GROUND - 5)  # the furnace's bed of lava, fed from below
    _fire(img, fx, GROUND - 9, 10, rng)
    d = ImageDraw.Draw(img)
    for k in range(-10, 11, 3):
        d.point((fx + k, GROUND - 8), fill=hexc(LAVA[4]))
    # tools on the wall
    for tx, kind in ((wx(40), "tongs"), (wx(48), "hammer"), (wx(56), "tongs")):
        d.point((tx, 14), fill=hexc("#8a8a8a"))
        if kind == "tongs":
            d.line([tx - 1, 15, tx - 2, 34], fill=hexc("#3a3e44"))
            d.line([tx + 1, 15, tx + 2, 34], fill=hexc("#4a4e54"))
        else:
            d.line([tx, 15, tx, 32], fill=hexc("#6a4426"), width=2)
            d.rectangle([tx - 4, 29, tx + 4, 33], fill=hexc("#4a4e54"))
    ax = wx(200)  # anvil on a stump with a glowing bar
    d.rectangle([ax - 6, 46, ax + 6, GROUND - 1], fill=hexc("#4a3420"))
    d.polygon([(ax - 13, 40), (ax + 11, 40), (ax + 16, 37), (ax + 11, 43), (ax + 5, 44), (ax + 5, 46),
               (ax - 6, 46), (ax - 6, 44), (ax - 11, 43)], fill=hexc("#3e4248"))
    d.line([ax - 13, 40, ax + 11, 40], fill=hexc("#8a9098"))
    d.rectangle([ax - 6, 37, ax + 4, 39], fill=hexc("#e8702a"))
    d.line([ax - 6, 37, ax + 4, 37], fill=hexc("#ffd060"))
    glow(img, ax, 37, (255, 140, 60), 0.4)
    d = ImageDraw.Draw(img)
    for _ in range(10):
        d.point((ax + rng.randint(-10, 10), 36 - rng.randint(1, 12)), fill=hexc(rng.choice(LAVA[3:])))
    for row, n_ in enumerate((4, 3, 2)):  # bars
        for k in range(n_):
            x0, y0 = wx(14) + k * 8 + row * 4, GROUND - 2 - row * 3
            d.polygon([(x0, y0), (x0 + 7, y0), (x0 + 6, y0 - 3), (x0 + 1, y0 - 3)], fill=hexc("#b87a44"))
            d.line([x0 + 1, y0 - 3, x0 + 6, y0 - 3], fill=hexc("#e0a870"))
    qx = wx(222)  # quench barrel
    d.rounded_rectangle([qx - 7, 44, qx + 7, GROUND - 1], radius=2, fill=hexc("#5a3a20"))
    d.line([qx - 7, 48, qx + 7, 48], fill=hexc("#3a3a3e"))
    d.ellipse([qx - 6, 42, qx + 6, 46], fill=hexc("#2a4a5a"))
    glow(img, fx, GROUND - 14, (255, 130, 50), 1.1)


def ground(d, rng):
    """The forge's flagstone floor, cut through: earth and stone strata down to the cavern roof."""
    d.rectangle([0, GROUND, W, GROUND + 3], fill=hexc("#4a403a"))
    d.line([0, GROUND, W, GROUND], fill=hexc("#6a5e54"))
    for x in range(0, W, 16):
        d.line([x, GROUND + 1, x, GROUND + 3], fill=hexc("#2a2422"))
    for y, col in ((GROUND + 4, "#3a2a1e"), (GROUND + 8, "#30241a"), (GROUND + 12, "#282018")):
        d.rectangle([0, y, W, y + 3], fill=hexc(col))
    for _ in range(wn(40)):  # pebbles in the strata
        x, y = rng.randint(0, W), rng.randint(GROUND + 5, GROUND + 15)
        d.point((x, y), fill=hexc(rng.choice(["#5a4a3a", "#4a3e32", "#1e1712"])))
    for x in range(0, W, 6):  # the cavern roof: rough teeth hanging down
        ln = rng.randint(2, 9)
        d.polygon([(x, GROUND + 16), (x + rng.randint(4, 7), GROUND + 16), (x + 3, GROUND + 16 + ln)],
                  fill=hexc("#1c1512"))


def cavern(img, rng):
    """The cave below: basalt chunks, lava light in the cracks."""
    d = ImageDraw.Draw(img)
    top = GROUND + 16
    for y in range(top, H):
        t = (y - top) / (H - top)
        d.line([0, y, W, y], fill=(int(18 + 14 * t), int(13 + 8 * t), int(11 + 6 * t), 255))
    for _ in range(wn(180)):
        x, y, r = rng.randint(-6, W), rng.randint(top, H), rng.randint(3, 9)
        c = hexc(rng.choice(["#2a201c", "#30251f", "#261d19", "#352820"]))
        d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=c)
    for _ in range(wn(4)):
        x, y = rng.randint(0, W), rng.randint(top + 6, RIV_TOP - 10)
        for _ in range(rng.randint(5, 10)):
            d.point((x, y), fill=hexc(rng.choice(["#b0301a", "#e0582a"])))
            x += rng.choice((-1, 0, 1))
            y += 1


def river(img, rng):
    """A lava fall from the cave wall into the river that runs along the cavern floor."""
    d = ImageDraw.Draw(img)
    x = FALL_X
    d.polygon([(x - 8, GROUND + 18), (x + 8, GROUND + 17), (x + 4, GROUND + 25), (x - 5, GROUND + 25)],
              fill=hexc("#0c0807"))
    for y in range(GROUND + 21, RIV_TOP + 2):
        half = 2 if y < 100 else 3
        for k in range(-half, half + 1):
            edge = abs(k) == half
            r = rng.random()
            col = LAVA[1] if edge else LAVA[4] if r < 0.08 else LAVA[3] if k == 0 else LAVA[2]
            d.point((x + k + (int(round(math.sin(y * 0.4))) if edge else 0), y), fill=hexc(col))
    d.rectangle([0, RIV_TOP - 3, W, RIV_TOP - 1], fill=hexc("#3a302a"))  # far bank
    d.line([0, RIV_TOP - 3, W, RIV_TOP - 3], fill=hexc("#5a4c40"))
    lava_band(d, 0, W, RIV_TOP, RIV_BOT)
    for _ in range(wn(16)):
        sx, sy, ln = rng.randint(0, W - 8), rng.randint(RIV_TOP + 1, RIV_BOT - 1), rng.randint(3, 9)
        d.line([sx, sy, sx + ln, sy], fill=hexc(LAVA[4]))
        d.point((sx + ln, sy), fill=hexc(LAVA[5]))
    for _ in range(12):
        d.point((x + rng.randint(-10, 10), rng.randint(RIV_TOP - 6, RIV_TOP)), fill=hexc(rng.choice(LAVA[3:])))
    d.rectangle([0, RIV_BOT + 1, W, H], fill=hexc("#241c18"))  # near bank
    d.line([0, RIV_BOT + 1, W, RIV_BOT + 1], fill=hexc("#4a3e34"))
    for _ in range(wn(20)):
        d.point((rng.randint(0, W), rng.randint(RIV_BOT + 3, H - 1)), fill=hexc(rng.choice(["#3a2e26", "#8a2a14"])))


def wheel(img, cx):
    """Iron paddle wheel turned by the river; its axle's chain drives the lift's bottom sprocket."""
    d = ImageDraw.Draw(img)
    cy, r = RIV_TOP - 6, 13
    d.line([cx, cy, LIFT_X, RIV_TOP - 10], fill=hexc("#3e424a"), width=2)  # drive chain to the lift
    d.line([cx, cy - 2, LIFT_X, RIV_TOP - 12], fill=hexc("#5c616b"))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hexc("#3e424a"), width=2)
    for k in range(10):
        a = k * math.pi / 5 + 0.2
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([cx, cy, ex, ey], fill=hexc("#4a4e56"))
        qx, qy = cx + (r + 3) * math.cos(a), cy + (r + 3) * math.sin(a)
        d.line([ex, ey, qx, qy], fill=hexc("#6a707a"), width=3)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=hexc("#8c929c"))
    lava_band(d, cx - r - 4, cx + r + 4, RIV_TOP + 2, RIV_BOT)  # the river over the lower paddles
    for k in range(9):
        d.point((cx - r + k * 3, RIV_TOP + 1 - k % 2), fill=hexc(LAVA[4]))


def lift(img, rng):
    """The machine: a chain of iron buckets dipping into the river, carried up a shaft through the rock and tipped
    into the furnace's bed above. Full buckets glow going up, empty ones come back down."""
    d = ImageDraw.Draw(img)
    cx, top, bot = LIFT_X, GROUND + 2, RIV_TOP + 4
    d.rectangle([cx - 14, GROUND, cx + 14, bot - 10], fill=hexc("#120d0b"))  # the shaft cut through the rock
    for x in (cx - 15, cx + 14):  # iron-banded timber lining
        d.rectangle([x, GROUND, x + 1, bot - 10], fill=hexc("#3e2a19"))
        for y in range(GROUND + 4, bot - 10, 8):
            d.line([x - 1, y, x + 2, y], fill=hexc("#4a4e56"))
    for x in (cx - 5, cx + 5):  # the two runs of chain
        for y in range(top, bot, 2):
            d.point((x, y), fill=hexc("#6a707a"))
    for y, (px, py) in ((top, (cx, top)), (bot, (cx, bot))):  # sprockets
        d.ellipse([cx - 7, y - 7, cx + 7, y + 7], outline=hexc("#5c616b"), width=2)
        d.ellipse([cx - 2, y - 2, cx + 2, y + 2], fill=hexc("#8c929c"))
        for k in range(8):
            a = k * math.pi / 4
            d.point((cx + 8 * math.cos(a), y + 8 * math.sin(a)), fill=hexc("#6a707a"))
    for y in range(top + 8, bot - 6, 9):  # full buckets going up (left run)
        d.rectangle([cx - 10, y, cx - 5, y + 4], fill=hexc("#3e424a"))
        d.line([cx - 9, y, cx - 6, y], fill=hexc(LAVA[4]))
        d.point((cx - 8, y + 1), fill=hexc(LAVA[3]))
    for y in range(top + 12, bot - 6, 9):  # empty ones coming back down (right run)
        d.rectangle([cx + 5, y, cx + 10, y + 4], fill=hexc("#3e424a"))
        d.line([cx + 6, y + 4, cx + 9, y + 4], fill=hexc("#24262b"))
    for _ in range(8):  # drips
        d.point((cx - 7 + rng.randint(-1, 1), rng.randint(top + 10, bot - 10)), fill=hexc(LAVA[2]))
    # the tipping chute through the floor into the furnace bed
    d.rectangle([cx - 4, GROUND - 4, cx + 4, GROUND + 3], fill=hexc("#3e424a"))
    d.rectangle([cx - 2, GROUND - 5, cx + 2, GROUND + 2], fill=hexc(LAVA[3]))
    d.point((cx, GROUND - 5), fill=hexc(LAVA[5]))
    glow(img, cx, (top + bot) // 2, (240, 100, 35), 1.0)
    d = ImageDraw.Draw(img)
    lava_band(d, cx - 12, cx + 12, RIV_TOP + 6, RIV_BOT)


def embers(img, rng):
    d = ImageDraw.Draw(img)
    for _ in range(wn(18)):
        d.point((rng.randint(0, W), rng.randint(GROUND + 20, RIV_TOP - 4)),
                fill=hexc(rng.choice(LAVA[3:]) if rng.random() < 0.7 else LAVA[2]))


def smithing(rng):
    img = Image.new("RGBA", (W, H))
    cavern(img, rng)
    ground(ImageDraw.Draw(img), rng)
    river(img, rng)
    wheel(img, WHEEL_X)
    lift(img, rng)
    embers(img, rng)
    glow(img, FALL_X, 100, (245, 110, 40), 1.4)
    glow(img, W // 2, RIV_TOP + 4, (235, 95, 30), 1.6)
    glow(img, wx(200), RIV_TOP + 4, (235, 95, 30), 1.2)
    glow(img, LIFT_X, 20, (240, 100, 35), 1.0)
    return img


def panel(bg, w=900, h=330, opacity=0.2):
    """Roughly how the node area shows it: covers the area's height, centred, at the panel's 20% opacity."""
    s = h / bg.height
    big = bg.resize((int(bg.width * s), h), Image.NEAREST)
    out = Image.new("RGBA", (w, h), hexc("#1c1815"))
    lay = Image.new("RGBA", (w, h))
    lay.alpha_composite(big, ((w - big.width) // 2, 0) if big.width <= w else (0, 0),
                        source=(0, 0) if big.width <= w else ((big.width - w) // 2, 0))
    a = lay.split()[3].point(lambda v: int(v * opacity))
    lay.putalpha(a)
    out.alpha_composite(lay)
    return out


def with_strip(bg, width=1000, area_h=420, opacity=0.2):
    """The Smithing panel's top: the work-scene strip as it is (furnace and smith, one centred lane), then the node
    area with this scene behind it, so the lift's shaft runs up toward the furnace."""
    a = os.path.join(ROOT, "Assets", "Resources", "Art")
    strip_bg = Image.open(os.path.join(a, "Anim", "bg_smithing.png")).convert("RGBA").resize((384, 144), Image.NEAREST)
    out = Image.new("RGBA", (width, 144 + 12 + area_h), hexc("#1c1815"))
    strip = Image.new("RGBA", (width, 144))
    for x in range(0, width, 384):
        strip.alpha_composite(strip_bg, (x, 0))
    lane = Image.new("RGBA", (70, 48))
    lane.alpha_composite(Image.open(os.path.join(a, "Anim", "smelt_bronze_idle.png")).convert("RGBA").crop((0, 0, 48, 48)), (22, 0))
    lane.alpha_composite(Image.open(os.path.join(a, "Outfits", "knight", "Anim", "player_smith_idle.png")).convert("RGBA").crop((0, 0, 48, 48)), (0, 0))
    strip.alpha_composite(lane.resize((210, 144), Image.NEAREST), ((width - 210) // 2, 0))
    out.alpha_composite(strip, (0, 0))
    out.alpha_composite(panel(bg, width, area_h - 14, opacity), (0, 156))
    return out


if __name__ == "__main__":
    new = finish(smithing(random.Random("smithing")))
    new.save(os.path.join(HERE, "skill_bg_smithing.png"))
    shown = Image.new("RGBA", (W, H), hexc("#1c1815"))  # on the panel colour, as the feathered edges meet it
    shown.alpha_composite(new)
    shown.resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(HERE, "skill_bg.png"))
    old = Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "smithing.png")).convert("RGBA")
    pair = Image.new("RGBA", (W * 2, H * 4 + 16), hexc("#12100e"))
    old = Image.alpha_composite(Image.new("RGBA", old.size, hexc("#1c1815")), old)
    new = shown
    pair.alpha_composite(old.resize((W * 2, H * 2), Image.NEAREST), (0, 0))
    pair.alpha_composite(new.resize((W * 2, H * 2), Image.NEAREST), (0, H * 2 + 16))
    pair.save(os.path.join(HERE, "skill_bg_before_after.png"))
    raw = finish(smithing(random.Random("smithing")))
    with_strip(raw, opacity=1.0).save(os.path.join(HERE, "panel_full.png"))
    with_strip(raw).save(os.path.join(HERE, "panel_ingame.png"))
