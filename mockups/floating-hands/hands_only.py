"""Floating hands only, no arms or wrists: three hand styles. Outfits show as gloves with a rim (C in the stamps).
Run: python3 mockups/floating-hands/hands_only.py   (writes hands-only-*.png and .gif next to this file)
"""
import os

from PIL import Image, ImageDraw

import proposed as p
from art import arms, wardrobe as w
from art.core import font, hexc

# (fist, open) for the 48 px side view and the 32 px portrait. Pointing right: C rim, H hand, h between fingers.
STYLES = {
    "small": {48: (("CHHH", "CHhh", "CHHH", ".Hhh"), (".H...", "CHHHH", "CHHhh", "CHHH.")),
              32: (("CHH", "Chh", "CHH", ".hh"), ("H...", "CHHH", "CHhh", "CHH."))},
    "big": {48: ((".HHH.", "CHHHH", "CHHhh", "CHHHH", ".HHhh"), ("..HH..", "CHHHHH", "CHHHhh", "CHHHHH", ".HHHh.")),
            32: (("CHHH", "CHhh", "CHHH", ".Hhh"), (".HH..", "CHHHH", "CHHhh", "CHHH."))},
    "round": {48: ((".HHH.", "CHHHH", "CHHHH", "CHHHH", ".HHh."),) * 2,
              32: ((".HH.", "CHHH", "CHHH", ".Hh."),) * 2},
}
LEATHER, DARK = hexc("#8a5a32"), hexc("#666d78")
GLOVES = {"ranger": ((LEATHER, 1.0), (LEATHER, 0.6)), "bandit": ((DARK, 1.0), (DARK, 0.6)),
          "pirate": (None, (w.GOLD, 1.0)), "knight": ((w.HAT, 0.85), (w.HAT, 0.55)),
          "circuit": ((w.PLATE, 0.8), (w.GLOW, 1.0)), "sentinel": ((w.PLATE, 1.0), (w.GLOW, 1.0)),
          "robe": (None, (arms.CORD, 1.0)), "wizard": (None, (arms.CORD, 1.0))}
STYLE = ["small"]


def stamp(c, x, y, skin, cloth, far=False, outline=True, way=None):
    own = arms.kit(skin, cloth)[2]
    glove, rim = GLOVES.get(w.current(), (own, own))
    glove = glove or own
    k = 0.75 if far else 1.0
    col = {"H": arms.tone(glove, k), "h": arms.tone(glove, 0.7 * k), "C": arms.tone(rim, k)}
    shape = STYLES[STYLE[0]][c.n][1 if p.OPENED[0] else 0]
    mirror = c.n == 32 and x > 0.5
    cx, cy = int(x * c.n), int(y * c.n)
    cells = {(cx + i, cy + j): ch for (i, j), ch in p.turned(shape, *(way or p.LAST[0]), mirror).items()}
    if outline and not far:
        p.edge(c, cells)
    px = c.img.load()
    for (i, j), ch in cells.items():
        if 0 <= i < c.n and 0 <= j < c.n:
            px[i, j] = col[ch]


def arm(c, pts, skin, cloth, width=arms.W, far=False):
    x, y = pts[-1]
    p.LAST[0] = p.way(pts)
    if width == arms.FRONT_W and (w.WEAPON[0] == "none" or x < 0.5):  # hanging beside the body
        x, p.LAST[0] = x + (0.06 if x > 0.5 else -0.06), (0.0, 1.0)
        y -= 0.02
    elif width != arms.FRONT_W and p.OPENED[0] and pts[0][0] < 0.33:  # side view, empty: both hands, front and back
        swing = (x - 0.32) * 0.5
        stamp(c, 0.14 - swing, y - 0.02, skin, cloth, far=True, way=(0.0, 1.0))
        x, p.LAST[0] = 0.47 + swing, (0.0, 1.0)
        y -= 0.02
    stamp(c, x, y, skin, cloth, far)


def hand(c, x, y, skin, cloth, far=False, width=arms.W):
    stamp(c, x, y, skin, cloth, far, outline=False)


def all_styles(f):
    out = []
    arms.arm, arms.hand = arm, hand
    for s in STYLES:
        STYLE[0] = s
        out.append(f())
    arms.arm, arms.hand = p.ARM, p.HAND
    return out


def sheet(out, shots, per_row):
    cw, ch, left = 224, 216, 90
    S = Image.new("RGBA", (left + per_row * cw, -(-len(shots) // per_row) * (3 * ch + 40)), hexc("#3a3f4a"))
    d = ImageDraw.Draw(S)
    for i, (label, f) in enumerate(shots):
        top, x = i // per_row * (3 * ch + 40) + 32, left + i % per_row * cw
        if i % per_row == 0:
            d.rectangle([0, top + ch, S.width, top + 2 * ch - 1], fill=hexc("#454b58"))
            for r, s in enumerate(STYLES):
                d.text((10, top + r * ch + ch // 2), s, fill="white", font=font(18, True), anchor="lm")
        d.text((x + 100, top - 14), label, fill="white", font=font(16, True), anchor="mm")
        for r, im in enumerate(all_styles(f)):
            k = 6
            if im.width == 48:
                im, k = im.crop((2, 6, 46, 48)), 5
            S.alpha_composite(im.resize((im.width * k, im.height * k), Image.NEAREST), (x, top + (r + 1) * ch - im.height * k - 4))
    S.save(os.path.join(p.HERE, out))


def walk_gif():
    show = ("adventurer", "knight", "pirate", "ranger", "circuit")
    got = [all_styles(lambda o=o: [p.side(o, "walk", i) for i in range(4)]) for o in show]
    frames = []
    for i in range(4):
        S = Image.new("RGBA", (90 + 210 * len(show), 3 * 210), hexc("#3a3f4a"))
        d = ImageDraw.Draw(S)
        for r, s in enumerate(STYLES):
            d.text((10, r * 210 + 110), s, fill="white", font=font(18, True), anchor="lm")
            for x, g in enumerate(got):
                S.alpha_composite(g[r][i].crop((0, 7, 40, 48)).resize((200, 205), Image.NEAREST), (90 + x * 210, r * 210))
        frames.append(S.convert("RGB"))
    frames[0].save(os.path.join(p.HERE, "hands-only-walk.gif"), save_all=True, append_images=frames[1:], duration=170, loop=0)


if __name__ == "__main__":
    names = [o for o in w.IDS if o not in ("hooded", "robe", "circuit")]
    sheet("hands-only-portraits.png", [(o.capitalize(), lambda o=o: p.portrait(o, "none")) for o in names]
          + [(k.capitalize(), lambda k=k: p.portrait("adventurer", k)) for k in w.WEAPONS if k != "none"]
          + [("Knight, sword", lambda: p.portrait("knight", "sword")), ("Ranger, bow", lambda: p.portrait("ranger", "bow"))], 8)
    sheet("hands-only-poses.png", [(t, lambda o=o, v=v, i=i: p.side(o, v, i)) for t, o, v, i in (
        ("Idle", "adventurer", "none", 0), ("Walk", "adventurer", "walk", 0), ("Guard", "adventurer", "sword", 0),
        ("Chop", "adventurer", "chop", 1), ("Mine", "adventurer", "mine", 0), ("Steal", "adventurer", "steal", 5),
        ("Cook", "adventurer", "cook", 2), ("Brew", "adventurer", "brew", 1),
        ("Knight", "knight", "none", 0), ("Pirate", "pirate", "none", 0), ("Ranger", "ranger", "bow", 0),
        ("Bandit", "bandit", "steal", 5), ("Sentinel", "sentinel", "none", 0), ("Knight chop", "knight", "chop", 1),
        ("Fish", "adventurer", "fish", 0), ("Fletch", "adventurer", "fletch", 0))], 8)
    walk_gif()
