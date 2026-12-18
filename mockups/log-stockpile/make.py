"""Mockup: the Woodcutting backdrop (behind the node list) shows a stockpile of the logs in your bank, one pile per log
type, growing as you chop. Run: python3 mockups/log-stockpile/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw  # noqa: E402

from art.backdrop_kit import H, W, finish  # noqa: E402
from art.core import font, hexc, shade  # noqa: E402

from art import tree_scenes  # noqa: E402

FOREST = tree_scenes.backdrop("woodcutting")  # the game's forest, before the finishing pass

# Same bark/end colours as the log item sprites (art/subjects.py).
LOGS = [("log_normal", "Logs", "#8a5a32", "#dcb47c"), ("log_oak", "Oak", "#6e4a2a", "#c99a5c"),
        ("log_willow", "Willow", "#7a7444", "#d6cc8a"), ("log_maple", "Maple", "#7a4a2a", "#e0b070"),
        ("log_yew", "Yew", "#5a3a28", "#c88a5a"), ("log_ironwood", "Ironwood", "#4f5560", "#a8aeb8"),
        ("log_elderwood", "Elderwood", "#4a3a5a", "#c8a8e0")]

BASE = 6  # logs in a pile's bottom row; a full pile holds 6+5+4+3+2+1 = 21
CAP = BASE * (BASE + 1) // 2
D = 8  # a log end is 8 px across
STEP_X, STEP_Y = 8, 7
GROUND = 134  # bottom of every pile: on the grass line, above the edge fade
PILE_W = BASE * STEP_X
SPACING = 56
X0 = (W - (len(LOGS) - 1) * SPACING - PILE_W) // 2


def shown(count):
    """Logs drawn for a bank count: 1 log at 1, 6 at 10, 11 at 100, 16 at 1k, a full 21 at 10k."""
    if count <= 0:
        return 0
    return min(CAP, 1 + int(5 * math.log10(count)))


def slots():
    """Where the n-th log of a pile sits (dx from pile left, dy up from ground), bottom row first, centre out."""
    out = []
    for row in range(BASE):
        n = BASE - row
        order = sorted(range(n), key=lambda j: (abs(j - (n - 1) / 2), j))
        for j in order:
            out.append((row * STEP_X // 2 + j * STEP_X, row * STEP_Y))
    return out


SLOTS = slots()


def log_end(img, x, y, bark, end, flash=0.0):
    """An 8x8 log seen end-on: bark rim lit top-left, growth rings, a dark heart."""
    bark, end = hexc(bark), hexc(end)
    px = img.load()
    for j in range(D):
        for i in range(D):
            dx, dy = i + 0.5 - D / 2, j + 0.5 - D / 2
            r = math.hypot(dx, dy)
            if r > 4.0:
                continue
            if r > 3.0:
                c = shade(bark, 1.25) if dx + dy < -2 else shade(bark, 0.7) if dx + dy > 2 else bark
            elif 1.6 < r < 2.3:
                c = shade(end, 0.82)
            elif r < 0.8:
                c = shade(end, 0.6)
            else:
                c = end
            if flash:
                c = shade(c, 1 + 0.25 * flash)
            if 0 <= x + i < img.width and 0 <= y + j < img.height:
                px[x + i, y + j] = c


def pile_shadow(d, px0, n):
    if n:
        w = (min(n, BASE) * STEP_X) if n <= BASE else PILE_W
        d.rectangle([px0 - 1, GROUND, px0 + w, GROUND + 1], fill=(14, 12, 8, 255))


def draw_pile(img, i, n, flash_top=0.0):
    key, _, bark, end = LOGS[i]
    px0 = X0 + i * SPACING
    pile_shadow(ImageDraw.Draw(img), px0, n)
    for k in range(n):
        dx, dy = SLOTS[k]
        log_end(img, px0 + dx, GROUND - D - dy, bark, end, flash_top if k == n - 1 else 0.0)


def scene(bank, extra=None):
    """bank: {log key: count}. extra(img) draws moving bits (a falling log, dust) before the finishing pass."""
    img = FOREST.copy()
    for i, (key, _, _, _) in enumerate(LOGS):
        draw_pile(img, i, shown(bank.get(key, 0)))
    if extra:
        extra(img)
    return finish(img)


# ------------------------------------------------------------------ sheets

BG = hexc("#12100e")
GOLD = (236, 214, 160, 255)


def label(dr, xy, text, size=16, col=GOLD, anchor="la"):
    dr.text(xy, text, fill=col, font=font(size), anchor=anchor)


def caption_under(dr, bank, top, s):
    for i, (key, name, _, _) in enumerate(LOGS):
        cx = (X0 + i * SPACING + PILE_W // 2) * s + 20
        c = bank.get(key, 0)
        label(dr, (cx, top), name, 13, anchor="ma")
        label(dr, (cx, top + 16), "{:,}".format(c), 13, col=(200, 190, 170, 255) if c else (110, 100, 90, 255),
              anchor="ma")


SAMPLE = {"log_normal": 3400, "log_oak": 812, "log_willow": 145, "log_maple": 38, "log_yew": 6, "log_ironwood": 1}


def sheet_tiers(s=2):
    """One backdrop where each pile shows a different bank count, so the scale reads at a glance."""
    tiers = [1, 10, 100, 1000, 10000, 100000, 0]
    bank = {LOGS[i][0]: t for i, t in enumerate(tiers)}
    img = scene(bank)
    sheet = Image.new("RGBA", (W * s + 40, H * s + 110), BG)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 12), "How big a pile gets: 1 / 10 / 100 / 1k / 10k (full) / 100k / none", 18)
    sheet.alpha_composite(img.resize((W * s, H * s), Image.NEAREST), (20, 44))
    caption_under(dr, bank, 52 + H * s, s)
    sheet.save(os.path.join(HERE, "1-pile-sizes.png"))


def sheet_sample(s=2):
    img = scene(SAMPLE)
    old = Image.open(os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "Backdrops", "woodcutting.png"))
    sheet = Image.new("RGBA", (W * s + 40, 2 * H * s + 170), BG)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 12), "NOW", 18)
    sheet.alpha_composite(old.convert("RGBA").resize((W * s, H * s), Image.NEAREST), (20, 40))
    label(dr, (20, 56 + H * s), "STOCKPILE: a mid-game bank", 18)
    sheet.alpha_composite(img.resize((W * s, H * s), Image.NEAREST), (20, 84 + H * s))
    caption_under(dr, SAMPLE, 92 + 2 * H * s, s)
    sheet.save(os.path.join(HERE, "2-mid-game-bank.png"))


def growing_gif(s=2):
    """A chopping session on Oak: every log banked drops a log onto the pile. When the count reaches a new step a
    log stays; otherwise it lands on top and the top log flashes, so the pile always reacts to a gain."""
    bank = dict(SAMPLE, log_oak=0)
    oak = 1
    rng = random.Random(3)
    # Gains spread through the loop, quick at first and slowing like a real bank (each new log needs ~1.6x as many).
    gains, c = [], 0
    for f in range(6, 150, 5):
        c = max(c + 1, int(c * 1.22) + rng.randint(0, 2))
        gains.append((f, c))
    frames = []
    falls = []  # [start frame, target slot index, stays]
    dust = []  # [frame, x, y]
    count = 0
    px0 = X0 + oak * SPACING
    for f in range(170):
        for gf, gc in gains:
            if gf == f:
                stays = shown(gc) > shown(count)
                falls.append([f, shown(gc) - 1, stays, gc])
        bank["log_oak"] = count
        settled = shown(count)

        def extra(img, f=f, settled=settled):
            d = ImageDraw.Draw(img)
            for fall in falls:
                t = f - fall[0]
                k = fall[1]
                dx, dy = SLOTS[k]
                ty = GROUND - D - dy
                if t < 7:  # tossed in from the left on an arc
                    u = t / 7
                    x = px0 + dx - int(36 * (1 - u))
                    y = ty - int(34 * u * (1 - u) * 2.2) + int(14 * (1 - u))
                    log_end(img, x, y, LOGS[oak][2], LOGS[oak][3])
            for (df, x, y, vx) in dust:
                a = f - df
                if 0 <= a < 6:
                    d.point((x + vx * a, y - a // 2), fill=(200, 180, 140, 200 - a * 30))

        # land falls
        for fall in list(falls):
            if f - fall[0] == 7:
                count = fall[3]
                dx, dy = SLOTS[fall[1]]
                for vx in (-1, 1):
                    dust.append((f, px0 + dx + (0 if vx < 0 else D), GROUND - D - dy + D - 1, vx))
        bank["log_oak"] = count
        landed_recent = [fl for fl in falls if 0 <= f - fl[0] - 7 < 4]
        flash = 0.0
        if landed_recent and not landed_recent[-1][2]:
            flash = 1 - (f - landed_recent[-1][0] - 7) / 4
        # pile excludes logs still in the air that will stay
        in_air = [fl for fl in falls if f - fl[0] < 7 and fl[2]]
        img = FOREST.copy()
        for i, (key, _, _, _) in enumerate(LOGS):
            n = shown(bank.get(key, 0))
            if i == oak and in_air:
                n = min(n, in_air[0][1])
            draw_pile(img, i, n, flash if i == oak else 0.0)
        extra(img)
        img = finish(img)
        fr = Image.new("RGBA", (W * s, H * s + 34), BG)
        fr.alpha_composite(img.resize((W * s, H * s), Image.NEAREST), (0, 0))
        dr = ImageDraw.Draw(fr)
        label(dr, (W * s // 2, H * s + 8), "Oak Logs in bank: {:,}".format(count), 16, anchor="ma")
        frames.append(fr.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT))
    frames[0].save(os.path.join(HERE, "3-growing.gif"), save_all=True, append_images=frames[1:], duration=70, loop=0)


if __name__ == "__main__":
    sheet_tiers()
    sheet_sample()
    growing_gif()
    print("done")
