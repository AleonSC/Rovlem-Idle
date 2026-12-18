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
CH_TOP, CH_BOT = 92, 100  # the channel's lava band
FALL_X = wx(28)
FURN_X = wx(162)


def rock(img, rng):
    """Cavern wall: overlapping basalt chunks, darker up by the ceiling, stalactites."""
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([0, y, W, y], fill=(int(16 + 14 * t), int(12 + 9 * t), int(11 + 7 * t), 255))
    for _ in range(wn(300)):
        x, y, r = rng.randint(-6, W), rng.randint(-6, H), rng.randint(3, 10)
        k = 0.65 + 0.5 * (y / H)
        c = hexc(rng.choice(["#2a201c", "#30251f", "#261d19", "#352820"]))
        c = tuple(int(v * k) for v in c[:3]) + (255,)
        d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=c)
    for x in range(0, W, 7):  # stalactites
        ln = rng.randint(3, 14)
        d.polygon([(x, 0), (x + rng.randint(4, 7), 0), (x + 3, ln)], fill=hexc("#120d0b"))
    for _ in range(wn(5)):  # cracks with lava light in them
        x, y = rng.randint(0, W), rng.randint(14, 80)
        for _ in range(rng.randint(6, 14)):
            d.point((x, y), fill=hexc(rng.choice(["#b0301a", "#e0582a"])))
            x += rng.choice((-1, 0, 1))
            y += 1


def fall(img, rng):
    """Lava pouring from a fissure high in the wall into a rock pool."""
    d = ImageDraw.Draw(img)
    x = FALL_X
    d.polygon([(x - 10, 8), (x + 9, 6), (x + 5, 16), (x - 6, 17)], fill=hexc("#0c0807"))
    for y in range(12, 96):
        half = 2 if y < 30 else 3 if y < 60 else 4
        wob = int(round(math.sin(y * 0.35) * 0.8))
        for k in range(-half, half + 1):
            edge = abs(k) == half
            r = rng.random()
            col = LAVA[1] if edge else LAVA[5] if r < 0.03 else LAVA[4] if r < 0.18 else LAVA[3] if abs(k) < half - 1 else LAVA[2]
            d.point((x + k + (wob if edge else 0), y), fill=hexc(col))
    d.ellipse([x - 22, 86, x + 26, 106], fill=hexc("#3a302a"))  # the pool's rim
    d.ellipse([x - 18, 89, x + 22, 102], fill=hexc(LAVA[2]))
    d.ellipse([x - 12, 91, x + 14, 99], fill=hexc(LAVA[3]))
    for _ in range(12):  # splash
        d.point((x + rng.randint(-14, 14), rng.randint(82, 92)), fill=hexc(rng.choice(LAVA[3:])))


def channel(img, rng):
    """Stone channel from the pool to the furnace; the flow streaks run toward the furnace."""
    d = ImageDraw.Draw(img)
    x0, x1 = FALL_X + 18, FURN_X - 28
    bricks(d, x0, CH_TOP - 4, x1, CH_BOT + 6, ["#4a3e36", "#423830", "#4e423a"], "#1a1614", rng, 10, 4)
    d.line([x0, CH_TOP - 4, x1, CH_TOP - 4], fill=hexc("#6a5a4e"))
    for y in range(CH_TOP, CH_BOT + 1):
        m = abs(y - (CH_TOP + CH_BOT) / 2) / ((CH_BOT - CH_TOP) / 2)
        d.line([x0, y, x1, y], fill=hexc(LAVA[3] if m < 0.35 else LAVA[2] if m < 0.75 else LAVA[1]))
    for _ in range(wn(14)):
        sx, sy, ln = rng.randint(x0, x1 - 8), rng.randint(CH_TOP + 1, CH_BOT - 1), rng.randint(3, 9)
        d.line([sx, sy, sx + ln, sy], fill=hexc(LAVA[4]))
        d.point((sx + ln, sy), fill=hexc(LAVA[5]))
    for _ in range(wn(8)):  # crust plates
        sx = rng.randint(x0, x1 - 4)
        d.line([sx, rng.choice((CH_TOP, CH_BOT)), sx + 3, CH_TOP], fill=hexc("#4a1a10"))
    return x0, x1


def sluice(d, gx):
    """Iron sluice gate in the channel, raised on its rack."""
    for x in (gx - 7, gx + 6):
        d.rectangle([x, CH_TOP - 26, x + 1, CH_BOT + 6], fill=hexc("#24262b"))
    d.rectangle([gx - 9, CH_TOP - 28, gx + 9, CH_TOP - 26], fill=hexc("#3e424a"))
    d.line([gx - 9, CH_TOP - 28, gx + 9, CH_TOP - 28], fill=hexc("#6a707a"))
    d.rectangle([gx - 5, CH_TOP - 22, gx + 4, CH_TOP - 6], fill=hexc("#5c616b"))  # the raised plate
    d.line([gx - 5, CH_TOP - 6, gx + 4, CH_TOP - 6], fill=hexc("#b0301a"))
    for y in (CH_TOP - 19, CH_TOP - 12):
        d.point((gx - 3, y), fill=hexc("#8c929c"))
        d.point((gx + 2, y), fill=hexc("#8c929c"))
    d.line([gx, CH_TOP - 40, gx, CH_TOP - 28], fill=hexc("#4a4e56"))  # rack
    d.ellipse([gx + 3, CH_TOP - 42, gx + 11, CH_TOP - 34], outline=hexc("#6a707a"))  # crank wheel
    d.line([gx + 7, CH_TOP - 41, gx + 7, CH_TOP - 35], fill=hexc("#4a4e56"))
    d.line([gx + 4, CH_TOP - 38, gx + 10, CH_TOP - 38], fill=hexc("#4a4e56"))


def wheel(img, cx, shaft_to):
    """Iron paddle wheel dipping into the flow; a belt up to the overhead shaft that works the bellows."""
    d = ImageDraw.Draw(img)
    cy, r = CH_TOP - 8, 14
    d.line([cx, cy, cx, 30], fill=hexc("#5a3b25"), width=2)  # belt
    d.ellipse([cx - 4, 26, cx + 4, 34], fill=hexc("#4a4e56"))
    d.line([cx, 30, shaft_to, 30], fill=hexc("#24262b"), width=2)  # overhead shaft
    for bx in range(cx + 20, shaft_to, 28):
        d.line([bx, 0, bx, 29], fill=hexc("#24262b"))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hexc("#3e424a"), width=2)
    for k in range(10):
        a = k * math.pi / 5 + 0.2
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([cx, cy, ex, ey], fill=hexc("#4a4e56"))
        qx, qy = cx + (r + 3) * math.cos(a), cy + (r + 3) * math.sin(a)
        d.line([ex, ey, qx, qy], fill=hexc("#6a707a"), width=3)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=hexc("#8c929c"))
    d.point((cx, cy), fill=hexc("#24262b"))
    for y in range(CH_TOP + 2, CH_BOT + 1):  # the flow closes over the lower paddles
        m = abs(y - (CH_TOP + CH_BOT) / 2) / ((CH_BOT - CH_TOP) / 2)
        d.line([cx - r - 4, y, cx + r + 4, y], fill=hexc(LAVA[3] if m < 0.35 else LAVA[2] if m < 0.75 else LAVA[1]))
    for k in range(9):
        d.point((cx - r + k * 3, CH_TOP + 1 - k % 2), fill=hexc(LAVA[4]))


def furnace(img, rng, x1):
    """The great furnace built into the rock: stone body, a chimney up into the ceiling, a glowing mouth, the lava
    inlet at its side and big bellows worked by the shaft."""
    d = ImageDraw.Draw(img)
    fx = FURN_X
    d.rectangle([fx - 10, 0, fx + 10, 50], fill=hexc("#2e2724"))  # chimney
    bricks(d, fx - 9, 0, fx + 9, 50, ["#3e3430", "#38302c", "#443a34"], "#1a1614", rng, 6, 4)
    d.polygon([(fx - 30, 70), (fx + 30, 70), (fx + 12, 48), (fx - 12, 48)], fill=hexc("#3a302a"))  # hood
    d.line([fx - 30, 70, fx + 30, 70], fill=hexc("#6a5a4e"))
    bricks(d, fx - 28, 71, fx + 28, 128, ["#4e423a", "#463a34", "#544840", "#3e342e"], "#1a1614", rng, 9, 5)
    d.rectangle([fx - 14, 98, fx + 14, 122], fill=hexc("#1a0c06"))  # mouth
    d.pieslice([fx - 14, 90, fx + 14, 106], 180, 360, fill=hexc("#1a0c06"))
    _fire(img, fx, 121, 12, rng)
    d = ImageDraw.Draw(img)
    d.line([fx - 16, 122, fx + 16, 122], fill=hexc("#24262b"), width=2)  # grate
    # inlet: an iron sluice from the channel into the furnace's side
    d.rectangle([x1, CH_TOP - 2, fx - 26, CH_BOT + 2], fill=hexc("#3e424a"))
    d.line([x1, CH_TOP - 2, fx - 26, CH_TOP - 2], fill=hexc("#6a707a"))
    d.rectangle([x1 + 1, CH_TOP + 1, fx - 26, CH_BOT - 1], fill=hexc(LAVA[3]))
    for k in range(0, fx - 26 - x1, 4):
        d.point((x1 + k + 1, CH_TOP + 3), fill=hexc(LAVA[4]))
    for bx in (x1 + 2, fx - 28):
        d.rectangle([bx - 1, CH_TOP - 4, bx + 1, CH_BOT + 4], fill=hexc("#24262b"))
    # bellows on the furnace's far side, worked from the shaft
    bx = fx + 40
    d.line([fx + 4, 30, bx + 8, 30], fill=hexc("#24262b"), width=2)
    d.line([bx + 8, 30, bx + 4, 92], fill=hexc("#3e424a"), width=2)  # rod down to the bellows
    d.polygon([(bx - 10, 92), (bx + 12, 96), (bx + 12, 98), (bx - 10, 96)], fill=hexc("#6a4426"))
    d.polygon([(bx - 10, 112), (bx + 12, 104), (bx + 12, 106), (bx - 10, 114)], fill=hexc("#5a3a20"))
    d.polygon([(bx - 9, 96), (bx + 12, 98), (bx + 12, 104), (bx - 9, 112)], fill=hexc("#3a2414"))
    for k in range(4):
        d.line([bx - 6 + k * 4, 97, bx - 6 + k * 4, 110 - k], fill=hexc("#24170c"))
    d.rectangle([fx + 22, 99, bx - 9, 102], fill=hexc("#4a4e54"))  # nozzle into the furnace
    return fx


def foreground(img, rng):
    """Flagstone floor with glowing cooled-lava seams, the anvil, quench trough and a stack of bars."""
    d = ImageDraw.Draw(img)
    _floor(d, 128, ("#2a2220", "#1c1614"), rng, 18)
    for _ in range(wn(6)):
        x, y = rng.randint(0, W), rng.randint(131, H - 2)
        for _ in range(rng.randint(5, 12)):
            d.point((x, y), fill=hexc("#8a2a14" if rng.random() < 0.7 else "#d0461e"))
            x += 1
            y = max(130, min(H - 1, y + rng.choice((-1, 0, 1))))
    ax = wx(198)  # anvil on a stone block
    d.rectangle([ax - 8, 116, ax + 8, 136], fill=hexc("#3a3532"))
    d.line([ax - 8, 116, ax + 8, 116], fill=hexc("#5a524a"))
    d.polygon([(ax - 14, 104), (ax + 12, 104), (ax + 18, 101), (ax + 12, 108), (ax + 5, 109), (ax + 5, 116),
               (ax - 6, 116), (ax - 6, 109), (ax - 12, 108)], fill=hexc("#3e4248"))
    d.line([ax - 14, 104, ax + 12, 104], fill=hexc("#8a9098"))
    d.rectangle([ax - 6, 101, ax + 4, 103], fill=hexc("#e8702a"))
    d.line([ax - 6, 101, ax + 4, 101], fill=hexc("#ffd060"))
    glow(img, ax, 100, (255, 140, 60), 0.5)
    d = ImageDraw.Draw(img)
    for _ in range(12):
        d.point((ax + rng.randint(-12, 12), 100 - rng.randint(2, 16)), fill=hexc(rng.choice(LAVA[3:])))
    qx = wx(220)  # quench trough
    d.rectangle([qx - 10, 120, qx + 10, 134], fill=hexc("#3a3532"))
    d.rectangle([qx - 8, 121, qx + 8, 124], fill=hexc("#2a4a5a"))
    d.line([qx - 5, 121, qx + 1, 121], fill=hexc("#6a9aaa"))
    for k in range(5):  # steam
        d.point((qx - 6 + k * 3, 116 - k % 3 * 3), fill=hexc("#8a8a8a"))
    for row, n_ in enumerate((4, 3, 2)):  # bars
        for k in range(n_):
            x0 = wx(8) + k * 8 + row * 4
            y0 = 134 - row * 3
            d.polygon([(x0, y0), (x0 + 7, y0), (x0 + 6, y0 - 3), (x0 + 1, y0 - 3)], fill=hexc("#b87a44"))
            d.line([x0 + 1, y0 - 3, x0 + 6, y0 - 3], fill=hexc("#e0a870"))


def embers(img, rng):
    d = ImageDraw.Draw(img)
    for _ in range(wn(30)):
        x, y = rng.randint(0, W), rng.randint(10, 120)
        d.point((x, y), fill=hexc(rng.choice(LAVA[3:]) if rng.random() < 0.7 else LAVA[2]))


def smithing(rng):
    img = Image.new("RGBA", (W, H))
    rock(img, rng)
    fall(img, rng)
    x0, x1 = channel(img, rng)
    d = ImageDraw.Draw(img)
    sluice(d, x0 + 22)
    wheel(img, wx(100), FURN_X)
    furnace(img, rng, x1)
    foreground(img, rng)
    embers(img, rng)
    glow(img, FALL_X, 60, (245, 110, 40), 1.6)
    glow(img, FALL_X, 96, (245, 110, 40), 1.2)
    glow(img, (x0 + x1) // 2, CH_TOP + 4, (235, 95, 30), 1.4)
    glow(img, FURN_X, 112, (255, 130, 50), 1.6)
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
