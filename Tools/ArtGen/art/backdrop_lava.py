"""Smithing's skill backdrop: the lava works under the forge. A lava fall feeds a river along the cavern floor, a
paddle wheel in it drives a chain of iron buckets that rides up a timber-lined shaft and off the top edge, toward the
furnace in the work scene above. Twice the other backdrops' width: SkillPanel.AlignLavaShaft slides it so the shaft sits
under your furnace wherever hired workers' lanes put it, and there is scene to spare on both sides. backdrops.py."""

import math
import random

from PIL import ImageChops, ImageDraw, Image

from .core import hexc
from .backdrop_kit import H, W as KIT_W, finish, glow

W = KIT_W * 2               # wide, so it can slide (keep SkillPanel.LavaShaftX = LIFT_X + 0.5)


def wn(n):
    """Counts picked for a 240-wide canvas: the same density over this one."""
    return n * W // 240

LAVA = ["#6a160a", "#b0301a", "#e0582a", "#f59a2f", "#ffd36a", "#fff2b0"]
GROUND = -12                # the forge's floor sits above the top edge: this scene is what lies under it
RIV_TOP, RIV_BOT = 124, 134  # the lava river
LIFT_X = W // 2             # the shaft's centre: SkillPanel puts it under the work scene's furnace
FALLS = (LIFT_X - 139, LIFT_X + 196)  # lava falls feeding the river
WHEEL_X = LIFT_X - 74
# Animation (BackdropFx "loop"): the scene is drawn once per frame and these boxes cut out of it, so the moving parts
# match the still backdrop exactly. Every part loops on one clock (FRAMES at FPS), so where boxes overlap they agree.
# The falls pour FALL_STEP px a frame; the river's streaks slide right RIVER_STEP px a frame (the way the wheel's
# lower paddles push); the wheel turns and the buckets climb 1 px a frame (BUCKET_GAP frames per bucket). Each
# pattern repeats over FRAMES frames. The river is cut into RIVER_CUTS pieces (one strip would be too wide a texture).
FRAMES, FPS = 48, 8
FALL_STEP, RIVER_STEP, BUCKET_GAP, RIVER_CUTS = 3, 2, 8, 4
FALL_PERIOD, RIVER_PERIOD = FALL_STEP * FRAMES, RIVER_STEP * FRAMES


def lava_band(d, x0, x1, top, bot):
    for y in range(top, bot + 1):
        m = abs(y - (top + bot) / 2) / ((bot - top) / 2)
        d.line([x0, y, x1, y], fill=hexc(LAVA[3] if m < 0.35 else LAVA[2] if m < 0.75 else LAVA[1]))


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


def river(img, rng, t=0):
    """Lava falls from the cave wall into the river that runs along the cavern floor."""
    d = ImageDraw.Draw(img)
    for x in FALLS:
        fall(d, x, rng, t)
    d.rectangle([0, RIV_TOP - 3, W, RIV_TOP - 1], fill=hexc("#3a302a"))  # far bank
    d.line([0, RIV_TOP - 3, W, RIV_TOP - 3], fill=hexc("#5a4c40"))
    lava_band(d, 0, W, RIV_TOP, RIV_BOT)
    for _ in range(wn(16)):  # (kept so the rest of the scene draws the same; the streaks are below)
        rng.randint(0, W - 8), rng.randint(RIV_TOP + 1, RIV_BOT - 1), rng.randint(3, 9)
    srng = random.Random("lava_river")  # bright streaks, a pattern RIVER_PERIOD px wide, sliding right
    shift = t * RIVER_STEP
    for _ in range(wn(16) * RIVER_PERIOD // W):
        sx, sy, ln = srng.randrange(RIVER_PERIOD), srng.randint(RIV_TOP + 1, RIV_BOT - 1), srng.randint(3, 9)
        for x in range(sx + shift - RIVER_PERIOD * 2, W + RIVER_PERIOD, RIVER_PERIOD):
            d.line([x, sy, x + ln, sy], fill=hexc(LAVA[4]))
            d.point((x + ln, sy), fill=hexc(LAVA[5]))
    for x in FALLS:
        for _ in range(12):
            d.point((x + rng.randint(-10, 10), rng.randint(RIV_TOP - 6, RIV_TOP)), fill=hexc(rng.choice(LAVA[3:])))
    d.rectangle([0, RIV_BOT + 1, W, H], fill=hexc("#241c18"))  # near bank
    d.line([0, RIV_BOT + 1, W, RIV_BOT + 1], fill=hexc("#4a3e34"))
    for _ in range(wn(20)):
        d.point((rng.randint(0, W), rng.randint(RIV_BOT + 3, H - 1)), fill=hexc(rng.choice(["#3a2e26", "#8a2a14"])))


def fall(d, x, rng, t=0):
    """One lava fall pouring from a fissure high in the wall; frame t of its pour."""
    d.polygon([(x - 8, GROUND + 18), (x + 8, GROUND + 17), (x + 4, GROUND + 25), (x - 5, GROUND + 25)],
              fill=hexc("#0c0807"))
    for y in range(GROUND + 21, RIV_TOP + 2):
        half = 2 if y < 100 else 3
        for k in range(-half, half + 1):
            edge = abs(k) == half
            rng.random()  # (kept so the rest of the scene draws the same)
            ys = (y - t * FALL_STEP) % FALL_PERIOD  # the pattern slides down, repeating
            hot = ((ys * 73856093) ^ ((k + 3) * 19349663) ^ (x * 83492791)) % 1000 < 80
            col = LAVA[1] if edge else LAVA[4] if hot else LAVA[3] if k == 0 else LAVA[2]
            wob = int(round(math.sin(ys * 2 * math.pi / 16))) if edge else 0  # 16 divides FALL_PERIOD
            d.point((x + k + wob, y), fill=hexc(col))


def wheel(img, cx, t=0):
    """Iron paddle wheel turned by the river; its axle's chain drives the lift's bottom sprocket."""
    d = ImageDraw.Draw(img)
    cy, r = RIV_TOP - 6, 13
    d.line([cx, cy, LIFT_X, RIV_TOP - 10], fill=hexc("#3e424a"), width=2)  # drive chain to the lift
    d.line([cx, cy - 2, LIFT_X, RIV_TOP - 12], fill=hexc("#5c616b"))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hexc("#3e424a"), width=2)
    for k in range(10):
        a = k * math.pi / 5 + 0.2 - t * (math.pi / 5) / BUCKET_GAP  # turns one paddle per bucket
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([cx, cy, ex, ey], fill=hexc("#4a4e56"))
        qx, qy = cx + (r + 3) * math.cos(a), cy + (r + 3) * math.sin(a)
        d.line([ex, ey, qx, qy], fill=hexc("#6a707a"), width=3)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=hexc("#8c929c"))
    lava_band(d, cx - r - 4, cx + r + 4, RIV_TOP + 2, RIV_BOT)  # the river over the lower paddles
    for k in range(9):
        d.point((cx - r + k * 3, RIV_TOP + 1 - k % 2), fill=hexc(LAVA[4]))


def lift(img, rng, t=0):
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
        for y in range(top + (t if x < cx else -t) % 2, bot, 2):
            d.point((x, y), fill=hexc("#6a707a"))
    for y, (px, py) in ((top, (cx, top)), (bot, (cx, bot))):  # sprockets
        d.ellipse([cx - 7, y - 7, cx + 7, y + 7], outline=hexc("#5c616b"), width=2)
        d.ellipse([cx - 2, y - 2, cx + 2, y + 2], fill=hexc("#8c929c"))
        for k in range(8):
            a = k * math.pi / 4 + t * (math.pi / 4) / BUCKET_GAP
            d.point((cx + 8 * math.cos(a), y + 8 * math.sin(a)), fill=hexc("#6a707a"))
    for y in range(top + 2 + (BUCKET_GAP - t) % BUCKET_GAP, bot - 6, BUCKET_GAP):  # full buckets going up (left run)
        d.rectangle([cx - 10, y, cx - 5, y + 4], fill=hexc("#3e424a"))
        d.line([cx - 9, y, cx - 6, y], fill=hexc(LAVA[4]))
        d.point((cx - 8, y + 1), fill=hexc(LAVA[3]))
    for y in range(top + 2 + t % BUCKET_GAP, bot - 6, BUCKET_GAP):  # empty ones coming back down (right run)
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


# Embers rising off the river, played by BackdropFx ("embers" line), not drawn into the scene: how many are in the air
# at once, the x range they start in, the heights they rise from and fade out by, and their colours.
EMBERS = {"count": 36, "x0": 8, "x1": W - 8, "y_from": RIV_TOP - 4, "y_to": GROUND + 30, "colours": LAVA[2:5]}


def smithing(rng, t=0):
    """The cavern, the river and the bucket lift (see the module's note); frame t of its moving parts."""
    img = Image.new("RGBA", (W, H))
    cavern(img, rng)
    ground(ImageDraw.Draw(img), rng)
    river(img, rng, t)
    wheel(img, WHEEL_X, t)
    lift(img, rng, t)
    for x in FALLS:
        glow(img, x, 100, (245, 110, 40), 1.4)
    for x in range(LIFT_X - 330, W, 165):
        glow(img, x, RIV_TOP + 4, (235, 95, 30), 1.4)
    glow(img, LIFT_X, 20, (240, 100, 35), 1.0)
    return img


def loop_boxes():
    """Where each moving part sits in the scene, in drawing order: name -> (x0, y0, x1, y1)."""
    boxes = {}
    cut = W // RIVER_CUTS
    for i in range(RIVER_CUTS):  # first, so the parts standing in the river draw over it
        boxes["lava_river_%d" % i] = (i * cut, RIV_TOP - 3, (i + 1) * cut, RIV_BOT + 1)
    for i, x in enumerate(FALLS):
        boxes["lava_fall_%d" % i] = (x - 8, 0, x + 9, RIV_TOP + 1)
    boxes["lava_wheel"] = (WHEEL_X - 21, RIV_TOP - 27, WHEEL_X + 22, RIV_BOT + 1)
    boxes["lava_lift"] = (LIFT_X - 18, 0, LIFT_X + 19, RIV_BOT + 1)
    return boxes


_SHOTS = []


def _shots():
    """Every frame of the finished scene (same seed as backdrops.py, so frame 0 is the still)."""
    if not _SHOTS:
        _SHOTS.extend(finish(smithing(random.Random("smithing"), t)) for t in range(FRAMES))
    return _SHOTS


def moving():
    """A mask (L, 255 = moves) of the pixels that change in any frame. The backdrop draws at low opacity and BackdropFx
    draws the loops on top of it, so a pixel shown by both reads as a ghost of the still: the still leaves these out
    (still()) and the loops show only these (fx())."""
    shots = [s.convert("RGBA") for s in _shots()]
    mask = Image.new("L", (W, H), 0)
    for shot in shots[1:]:
        for band in ImageChops.difference(shot, shots[0]).split():
            mask = ImageChops.lighter(mask, band.point(lambda v: 255 if v else 0))
    inside = Image.new("L", (W, H), 0)  # only where a loop can fill the gap
    for box in loop_boxes().values():
        inside.paste(255, box)
    mask = ImageChops.multiply(mask, inside)
    return mask


def still(img):
    """The saved backdrop: the scene with the moving pixels cut out (the loops fill them)."""
    out = img.convert("RGBA")
    a = out.getchannel("A")
    a.paste(0, mask=moving())
    out.putalpha(a)
    return out


def fx():
    """The moving parts for BackdropFx: name -> (x, y, fps, frames), each frame cut from the finished scene with its
    top-left at (x, y). Each shows only the moving pixels it owns: where boxes overlap, the one drawn last (so no
    pixel draws twice, which would read brighter)."""
    clear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shots = [s.convert("RGBA") for s in _shots()]
    boxes = list(loop_boxes().items())
    out = []
    for i, (name, (x0, y0, x1, y1)) in enumerate(boxes):
        own = Image.new("L", (W, H), 0)
        own.paste(255, (x0, y0, x1, y1))
        for _, later in boxes[i + 1:]:
            own.paste(0, later)
        mask = ImageChops.multiply(moving(), own)
        out.append((name, x0, y0, FPS, [Image.composite(s, clear, mask).crop((x0, y0, x1, y1)) for s in shots]))
    return out
