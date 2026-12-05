#!/usr/bin/env python3
"""Animation strips for the work scene (woodcutting), built from the same shapes as artgen.py.

Each clip is one horizontal PNG strip of square frames in Assets/Resources/Art/Anim/:
  <tree>_idle (4)  <tree>_chop (4)  <tree>_fall (8)  <tree>_stump (1)  <tree>_grow (4)   48x48 frames
  player_chop (7)  player_idle (2)                                                        48x48 frames
  bg_woodcutting (1)                                                                      128x48, tiles horizontally
Frame count = strip width / strip height (backgrounds are a single frame of any width).

Usage: python3 Tools/ArtGen/anim.py [preview]   (artgen.py build also runs this)
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

import artgen
from artgen import Canvas, hexc, shade, render, STYLES, OUTLINE

F = 48  # frame size
ANIM = os.path.join(artgen.ART, "Anim")

# Trees in the scene: (leaf colour, chip colour = cut wood)
TREES = {
    "tree_normal": ("#5f9a43", "#dcb47c"),
    "tree_oak": ("#4a7d34", "#c99a5c"),
    "tree_willow": ("#9aab4a", "#d6cc8a"),
}

# Where the tree's trunk base sits inside a 48x48 frame (left of centre so a fall to the right fits).
PIVOT = (18, 44)
# Tree frame x relative to the player frame so the axe at impact meets the trunk (WorkScene.cs uses the same).
TREE_OFFSET = 48 - 26
# The 32x32 tree sprite's trunk base is at about (16, 29).
BASE32 = (16, 29)


def tree_layer(tree_id):
    return render(artgen.SUBJECTS[tree_id][1], STYLES["pixel"])


def frame():
    return Image.new("RGBA", (F, F), (0, 0, 0, 0))


def place(layer, dx=0, dy=0):
    """Paste the 32x32 tree so its trunk base lands on PIVOT."""
    f = frame()
    f.alpha_composite(layer, (PIVOT[0] - BASE32[0] + dx, PIVOT[1] - BASE32[1] + dy))
    return f


def sway(layer, dx):
    """Shift the canopy (top 60%) sideways by dx pixels, trunk stays put."""
    split = int(32 * 0.6)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    top = layer.crop((0, 0, 32, split))
    bottom = layer.crop((0, split, 32, 32))
    out.alpha_composite(bottom, (0, split))
    out.alpha_composite(top, (dx, 0))
    return out


def rotate_about(img, angle_deg, pivot):
    """Rotate clockwise around pivot (PIL rotates counter-clockwise)."""
    return img.rotate(-angle_deg, resample=Image.NEAREST, center=pivot)


def scale_from_base(layer, s):
    w = max(1, round(32 * s))
    small = layer.resize((w, w), Image.NEAREST)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    out.alpha_composite(small, (BASE32[0] - round(BASE32[0] * s), BASE32[1] - round(BASE32[1] * s)))
    return out


def dots(f, pts, color):
    d = ImageDraw.Draw(f)
    for x, y, size in pts:
        x, y = int(round(x)), int(round(y))
        d.rectangle([x, y, x + size - 1, y + size - 1], fill=color)
        if size > 1:
            d.point((x + size, y + size - 1), fill=OUTLINE)


def stump_layer(layer, chip):
    """Bottom of the trunk plus a cut ring on top."""
    cut = int(32 * 0.80)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    out.alpha_composite(layer.crop((0, cut, 32, 32)), (0, cut))
    d = ImageDraw.Draw(out)
    d.rectangle([13, cut - 2, 19, cut], fill=OUTLINE)
    d.rectangle([14, cut - 1, 18, cut - 1], fill=hexc(chip))
    d.point((16, cut - 1), fill=shade(hexc(chip), 0.7))
    return out


def tree_clips(tree_id):
    leaf, chip = TREES[tree_id]
    leaf_c, chip_c = hexc(leaf), hexc(chip)
    layer = tree_layer(tree_id)
    clips = {}

    clips["idle"] = [place(sway(layer, dx)) for dx in (0, 1, 0, -1)]

    # Hit from the left: shake, chips fly up-left, a few leaves drift down.
    hx, hy = PIVOT[0] - 3, PIVOT[1] - 6
    chop = []
    for i, shake in enumerate((-1, 1, 0, 0)):
        f = place(sway(layer, shake), dx=shake)
        t = i + 1
        dots(f, [(hx - 2 * t, hy - 3 * t + t * t * 0.6, 2), (hx - 3 * t, hy - 1 * t + t * t * 0.5, 2),
                 (hx - 1 * t, hy - 4 * t + t * t * 0.8, 1), (hx - 4 * t, hy - 2 * t + t * t * 0.7, 1)], shade(chip_c, 1.2))
        dots(f, [(PIVOT[0] + 6 - t, 10 + 4 * t, 2), (PIVOT[0] - 8 + t, 6 + 5 * t, 1)], shade(leaf_c, 1.15))
        chop.append(f)
    clips["chop"] = chop

    # Fall to the right, hinged at the cut; roots and shadow stay as the stump. Dust puff on landing.
    cut = int(32 * 0.80)
    upper = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    upper.alpha_composite(layer.crop((0, 0, 32, cut)), (0, 0))
    hinge = (PIVOT[0], PIVOT[1] - BASE32[1] + cut)
    fall = []
    angles = (4, 10, 20, 34, 52, 72, 88, 90)
    for i, a in enumerate(angles):
        f = rotate_about(place(upper), a, hinge)
        if a >= 88:
            dots(f, [(PIVOT[0] + 10, PIVOT[1] - 4, 3), (PIVOT[0] + 18, PIVOT[1] - 5, 2), (PIVOT[0] + 25, PIVOT[1] - 3, 3)],
                 (170, 160, 140, 220 if i == 6 else 140))
        fall.append(f)
    stump = place(stump_layer(layer, chip))
    for f in fall:  # the stump stays behind as the tree tips over
        under = stump.copy()
        under.alpha_composite(f)
        f.paste(under)
    clips["fall"] = fall
    clips["stump"] = [stump]
    clips["grow"] = [place(scale_from_base(layer, s)) for s in (0.3, 0.55, 0.8, 1.0)]
    return clips


# ---------------------------------------------------------------- player

# Who works in the scene: the player plus hired workers (WorkScene.cs: "<who>_<clip>[_<material>]").
LOOKS = {
    "player": dict(cloth="#7a2f2a", hat="#a9b0ba", skin="#e0b48e", helmet=True),
    "worker2": dict(cloth="#3f6b3a", hat="#8a6a3a", skin="#d9a878", helmet=False),
    "worker3": dict(cloth="#34507a", hat="#5a5048", skin="#c48e64", helmet=False),
}
# Axe head per shop tool tier; None = the starting axe (dull grey).
AXE_METALS = {None: "#8c8a86", "bronze": "#c58a45", "iron": "#9aa0a8", "steel": "#c9d6e4"}


def player_pose(axe_deg, bob=0, who="player", metal=None):
    """Worker facing right, holding an axe. axe_deg: 0 = straight forward, 90 = straight up."""
    look = LOOKS[who]
    hat, cloth, skin = hexc(look["hat"]), hexc(look["cloth"]), hexc(look["skin"])
    steel = hexc(AXE_METALS[metal])
    b = bob / F

    def draw(c):
        c.ellipse(0.10, 0.90, 0.52, 0.98, (0, 0, 0, 70))
        c.rect(0.22, 0.80, 0.29, 0.94, hexc("#4a3423"))  # legs
        c.rect(0.33, 0.80, 0.40, 0.94, shade(hexc("#4a3423"), 0.8))
        c.poly([(0.16, 0.82 + b), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b)], cloth)  # tunic
        c.poly([(0.32, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b), (0.32, 0.82 + b)], shade(cloth, 0.75))
        c.rect(0.18, 0.70 + b, 0.44, 0.74 + b, hexc("#5a3b1f"))  # belt
        c.circle(0.31, 0.46 + b, 0.10, skin)  # head
        if look["helmet"]:
            c.poly([(0.20, 0.46 + b), (0.22, 0.36 + b), (0.31, 0.32 + b), (0.40, 0.36 + b), (0.42, 0.44 + b)], hat)  # helmet
            c.poly([(0.31, 0.32 + b), (0.40, 0.36 + b), (0.42, 0.44 + b), (0.34, 0.44 + b)], shade(hat, 0.75))
        else:
            c.poly([(0.21, 0.42 + b), (0.24, 0.34 + b), (0.31, 0.31 + b), (0.38, 0.34 + b), (0.41, 0.42 + b)], hat)  # cap
            c.rect(0.20, 0.41 + b, 0.47, 0.44 + b, shade(hat, 0.75))  # brim
        c.circle(0.36, 0.48 + b, 0.015, (20, 14, 10, 255))
        # Arm + axe swing around the shoulder.
        sx, sy = 0.36, 0.60 + b
        a = math.radians(axe_deg)
        hx, hy = sx + math.cos(a) * 0.14, sy - math.sin(a) * 0.14
        tx, ty = sx + math.cos(a) * 0.50, sy - math.sin(a) * 0.50
        c.line([(sx, sy), (hx, hy)], skin, 0.06)
        c.line([(hx - math.cos(a) * 0.04, hy + math.sin(a) * 0.04), (tx, ty)], hexc("#7a5130"), 0.045)
        # Axe head: a blade perpendicular to the handle at its tip, pointing "down" relative to the swing.
        px, py = math.sin(a), math.cos(a)  # perpendicular (towards the ground when the axe points forward)
        bx, by = tx - math.cos(a) * 0.10, ty + math.sin(a) * 0.10
        c.poly([(tx, ty), (bx, by), (bx + px * 0.13, by + py * 0.13), (tx + px * 0.15, ty + py * 0.15)], steel)
        c.line([(tx + px * 0.02, ty + py * 0.02), (tx + px * 0.15, ty + py * 0.15)], shade(steel, 1.45), 0.02)
        c.circle(hx, hy, 0.03, skin)
    return draw


def render48(fn):
    style = artgen.Style("pixel48", F, 1, 1, False)
    return render(fn, style)


# Wind-up over the action, swing and impact on completion (UI maps progress -> frame, see WorkScene.cs).
PLAYER_CHOP = (-25, 20, 70, 115, 45, -12, -30)  # ready, raise, raise, high, swing, impact, recover
PLAYER_IDLE = ((-60, 0), (-60, 1))


def player_clips(who="player", metal=None):
    return {
        "chop": [render48(player_pose(a, 0, who, metal)) for a in PLAYER_CHOP],
        "idle": [render48(player_pose(a, bob, who, metal)) for a, bob in PLAYER_IDLE],
    }


def worker_clip_name(who, clip, metal):
    return "%s_%s" % (who, clip) + ("_" + metal if metal else "")


# ---------------------------------------------------------------- background

def background_woodcutting(w=128, h=48):
    """Dusk forest clearing, seamless left-right."""
    img = Image.new("RGBA", (w, h), hexc("#232b38"))
    d = ImageDraw.Draw(img)
    bands = ["#232b38", "#28323f", "#2e3946", "#35404b"]
    for i, c in enumerate(bands):
        d.rectangle([0, i * 6, w, h], fill=hexc(c))
    tau = 2 * math.pi / w
    # Far hills.
    for x in range(w):
        y = int(26 + 3 * math.sin(x * tau * 2) + 2 * math.sin(x * tau * 5 + 1))
        d.line([(x, y), (x, h)], fill=hexc("#2a3a34"))
    # Pine silhouettes (repeat every 32 px so the strip tiles).
    rnd = random.Random(4)
    for base in range(0, w, 16):
        x0 = base + rnd.randint(0, 8)
        top = rnd.randint(14, 22)
        for k in range(3):
            for xx in (x0, x0 - w, x0 + w):
                d.polygon([(xx, top + k * 4), (xx - 4 - k * 2, top + 8 + k * 5), (xx + 4 + k * 2, top + 8 + k * 5)], fill=hexc("#1f2e29"))
    # Ground.
    d.rectangle([0, h - 8, w, h], fill=hexc("#3b5a2c"))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc("#57803d"))
    d.rectangle([0, h - 3, w, h], fill=hexc("#33261b"))
    for x in range(0, w, 3):
        blade = 1 + (x * 7) % 3
        d.line([(x, h - 8), (x, h - 8 - blade)], fill=hexc("#57803d"))
    for x in range(5, w, 19):  # little flowers
        d.point((x, h - 6), fill=hexc("#e8d47a"))
    return img


# ---------------------------------------------------------------- output

def strip(frames):
    s = Image.new("RGBA", (F * len(frames), F), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * F, 0))
    return s


def build():
    os.makedirs(ANIM, exist_ok=True)
    n = 0
    for tree_id in TREES:
        for name, frames in tree_clips(tree_id).items():
            strip(frames).save(os.path.join(ANIM, "%s_%s.png" % (tree_id, name)))
            n += 1
    for who in LOOKS:
        for metal in AXE_METALS:
            for name, frames in player_clips(who, metal).items():
                strip(frames).save(os.path.join(ANIM, worker_clip_name(who, name, metal) + ".png"))
                n += 1
    background_woodcutting().save(os.path.join(ANIM, "bg_woodcutting.png"))
    print("built %d animation strips + 1 background" % n)


def workers_preview(tree_id="tree_normal", out_name="workers_preview.png"):
    """WorkScene with 1/2/3 workers for each axe tier, laid out as WorkScene.cs does (main 3x, helpers 2x)."""
    bg = background_woodcutting()
    tree = tree_clips(tree_id)["idle"][0]
    rows = []
    for workers, metal in ((1, None), (2, "bronze"), (3, "iron"), (3, "steel")):
        w, h = 680, 144
        img = Image.new("RGBA", (w, h))
        for x in range(0, w, bg.width * 3):
            img.alpha_composite(bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST), (x, 0))
        x = 40
        for i in range(workers):
            who = "player" if i == 0 else ("worker2", "worker3")[(i - 1) % 2]
            sc = 3 if i == 0 else 2
            lift = 0 if i == 0 else 14
            if i > 0:
                x += 18
            pose = player_clips(who, metal)["chop"][3 if i % 2 == 0 else 5]
            fr = 48 * sc
            y = h - fr - lift
            img.alpha_composite(pose.resize((fr, fr), Image.NEAREST), (x, y))
            img.alpha_composite(tree.resize((fr, fr), Image.NEAREST), (x + TREE_OFFSET * sc, y))
            x += TREE_OFFSET * sc + fr
        rows.append(img)
    sheet = Image.new("RGBA", (rows[0].width, sum(r.height + 6 for r in rows)), (18, 16, 14, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 6
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)


def preview(tree_id="tree_normal", action_s=3.0, fps=12, actions=6, scale=3):
    """GIF of the scene as WorkScene.cs plays it: wind-up, impact + chips, a fall every 5th log, regrow."""
    os.makedirs(artgen.OUT, exist_ok=True)
    clips = tree_clips(tree_id)
    player = player_clips()["chop"]
    bg = background_woodcutting()
    logs_icon = render(artgen.SUBJECTS["log_normal"][1], STYLES["pixel"]).resize((12, 12), Image.NEAREST)

    width = 112
    frames, dt = [], 1.0 / fps
    t, done = 0.0, 0
    tree_clip, tree_t, after = "idle", 0.0, None
    impact_t = -1.0
    popups = []
    total = action_s * actions
    while t < total:
        progress = (t % action_s) / action_s
        if int(t / action_s) > done:
            done += 1
            impact_t = t
            popups.append(t)
            if done % 5 == 0:
                tree_clip, tree_t = "fall", 0.0
            elif tree_clip == "idle":
                tree_clip, tree_t = "chop", 0.0

        # Player frame from progress (same mapping as WorkScene.cs).
        since = t - impact_t
        if 0 <= since < 0.10:
            pf = 5
        elif 0 <= since < 0.22:
            pf = 6
        else:
            pf = 0 if progress < 0.2 else 1 if progress < 0.4 else 2 if progress < 0.6 else 3 if progress < 0.88 else 4

        # Tree clip playback (fps per clip as in WorkScene.cs).
        rates = {"idle": 3, "chop": 14, "fall": 12, "stump": 1, "grow": 8}
        seq = clips[tree_clip]
        idx = int(tree_t * rates[tree_clip])
        if tree_clip == "idle":
            idx %= len(seq)
        elif idx >= len(seq) or (tree_clip == "stump" and tree_t > 0.5):
            nxt = {"chop": "idle", "fall": "stump", "stump": "grow", "grow": "idle"}[tree_clip]
            tree_clip, tree_t, idx = nxt, 0.0, 0
            seq = clips[tree_clip]
        tf = seq[min(idx, len(seq) - 1)]

        f = Image.new("RGBA", (width, 48))
        for x in range(0, width, bg.width):
            f.alpha_composite(bg, (x, 0))
        f.alpha_composite(player[pf], (14, 0))
        f.alpha_composite(tf, (14 + TREE_OFFSET, 0))
        for p0 in popups:
            age = t - p0
            if 0 <= age < 0.9:
                y = int(18 - age * 14)
                f.alpha_composite(logs_icon, (62, y))
                ImageDraw.Draw(f).text((75, y), "+1", fill=hexc("#f3cd75"))
        frames.append(f.resize((width * scale, 48 * scale), Image.NEAREST))
        t += dt
        tree_t += dt

    path = os.path.join(artgen.OUT, "chop_preview.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0, disposal=2)
    sheet = Image.new("RGBA", (F * 8 * 2, F * 6 * 2), hexc("#12100e"))
    rows = [clips["idle"], clips["chop"], clips["fall"], clips["stump"] + clips["grow"], player_clips()["chop"], player_clips()["idle"]]
    for r, row in enumerate(rows):
        for i, fr in enumerate(row):
            sheet.alpha_composite(fr.resize((F * 2, F * 2), Image.NEAREST), (i * F * 2, r * F * 2))
    sheet.save(os.path.join(artgen.OUT, "chop_frames.png"))
    print(path)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview()
    elif len(sys.argv) > 1 and sys.argv[1] == "workers":
        workers_preview()
    else:
        build()
