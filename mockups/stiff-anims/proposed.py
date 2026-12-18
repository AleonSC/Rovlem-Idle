"""Fishing, Sailing (crew jobs), Cooking and Devotion: work-scene animation rework mockup (current vs proposed).
Poses in Tools/ArtGen/art/stiff_poses.py (same shape as Tools/ArtGen/art/craft_poses.py).
Run: python3 mockups/stiff-anims/proposed.py   (writes PNGs/GIFs next to this file)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image  # noqa: E402

import anim  # noqa: E402
from art import stiff_poses  # noqa: E402
from artgen import hexc  # noqa: E402

A = os.path.join(HERE, "../../Assets/Resources/Art/Anim")
W, X0, OFF = 84, 8, 22
SKILLS = [  # backdrop, verb, node shown
    ("fishing", "fish", "spot_catfish"),
    ("crew_ferry", "sail", "crew_ferry"),
    ("cooking", "cook", "cook_baked_potato"),
    ("devotion", "pray", "pyre_ironwood"),
]
FRONT = {"pray"}  # drawn in front of the target (the censer swings over the pyre's edge)


def strip(n):
    s = Image.open(os.path.join(A, n + ".png")).convert("RGBA")
    h = s.height
    return [s.crop((i * h, 0, i * h + h, h)) for i in range(s.width // h)]


def scene(bg, tgt, wkr, front):
    img = Image.new("RGBA", (W, 48))
    img.alpha_composite(bg.crop((24, 0, 24 + W, 48)))
    if front:
        img.alpha_composite(tgt, (X0 + OFF, 0))
        img.alpha_composite(wkr, (X0, 0))
    else:
        img.alpha_composite(wkr, (X0, 0))
        img.alpha_composite(tgt, (X0 + OFF, 0))
    return img


def worker(verb, i):
    look, steel = anim.LOOKS["player"], hexc(anim.AXE_METALS["bronze"])
    b = stiff_poses.bob(verb, i)
    body = anim.player_pose(0, b, "player", None, "chop", arm=False)
    f = anim.render48(stiff_poses.pose(verb, i, body, look, steel, b))
    return stiff_poses.fx(f, verb, i, steel=steel)


def frames(bgname, verb, node, proposed):
    bg = Image.open(os.path.join(A, "bg_" + bgname + ".png")).convert("RGBA")
    idle, hit = strip(node + "_idle"), strip(node + "_hit")
    out = []
    w = strip("player_" + verb)
    for k in range(9):
        i = k if k < 5 else min(5 + (k - 5), 6)
        tgt = idle[k % len(idle)] if k < 5 else hit[k - 5]
        if proposed:
            out.append(scene(bg, tgt, worker(verb, i), verb in FRONT))
        else:
            out.append(scene(bg, tgt, w[i], False))
    return out


DUR = [380, 380, 380, 380, 380, 110, 110, 160, 300]


def main():
    rows = []
    for bgname, verb, node in SKILLS:
        cur, new = frames(bgname, verb, node, False), frames(bgname, verb, node, True)
        rows.append((cur, new))
        gif = [Image.new("RGBA", (W * 2 + 4, 48), (20, 16, 14, 255)) for _ in cur]
        for g, a, b in zip(gif, cur, new):
            g.alpha_composite(a, (0, 0))
            g.alpha_composite(b, (W + 4, 0))
        big = [g.resize((g.width * 4, g.height * 4), Image.NEAREST).convert("RGB") for g in gif]
        big[0].save(os.path.join(HERE, verb + ".gif"), save_all=True, append_images=big[1:], duration=DUR, loop=0)
    pad = 4
    sheet = Image.new("RGBA", (9 * (W + pad), len(rows) * 2 * (48 + pad)), (20, 16, 14, 255))
    for r, (cur, new) in enumerate(rows):
        for i, f in enumerate(cur):
            sheet.alpha_composite(f, (i * (W + pad), (2 * r) * (48 + pad)))
        for i, f in enumerate(new):
            sheet.alpha_composite(f, (i * (W + pad), (2 * r + 1) * (48 + pad)))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(HERE, "storyboard.png"))


if __name__ == "__main__":
    main()
