"""Art and data for index.html (parts.py does the cutting), and work.gif."""
import json
import os
import re

import parts as P
from PIL import Image

import anim
from art import wardrobe

HERE = P.HERE
ART = os.path.join(HERE, "art")
M = P.M
# head, body, legs, hands, weapon
MIXES = [
    (M + "melee", "pirate", M + "mining", M + "melee", "axe"),
    (M + "cooking", "knight", "knight", M + "cooking", "sword"),
    ("wizard", M + "sailing", "pirate", "ranger", "staff"),
    (M + "thieving", M + "questing", "circuit", "circuit", "blade"),
    (M + "mining", M + "arcana", None, M + "arcana", "tool"),
    (M + "woodcutting", M + "husbandry", M + "fletching", M + "woodcutting", "spear"),
    (M + "questing", M + "hitpoints", M + "hitpoints", M + "questing", "none"),
    ("gravecloth", M + "devotion", None, "gravecloth", "staff"),
    ("circuit", M + "ranged", "sentinel", "circuit", "bow"),
    ("pirate", M + "smithing", M + "farming", M + "smithing", "axe"),
    (M + "magic", M + "cooking", M + "crafting", M + "magic", "staff"),
    (M + "inscription", "sentinel", "circuit", "sentinel", "blade"),
]
WORN = (M + "woodcutting", "pirate", M + "mining", M + "melee", "sword")  # the Appearance page's
WORK = [(0, "chop"), (4, "mine"), (9, "smith"), (10, "cook"), (5, "harvest"), (3, "mine")]


def names():
    src = open(os.path.join(HERE, "..", "..", "Assets", "Scripts", "Core", "Cosmetics", "CharacterLook.cs"), encoding="utf-8").read()
    out = dict(re.findall(r'new Outfit\("(\w+)", "([^"]+)"', src))
    out.update((M + s, n) for s, n in re.findall(r'Mastery\("(\w+)", "([^"]+)"', src))
    assert set(out) == set(wardrobe.IDS), set(out) ^ set(wardrobe.IDS)
    return out


def tight(im):
    return im.crop(im.getbbox())


def tile(part, oid):
    im = P.piece(part, oid)
    if part != "hands":
        return tight(im)
    a, b = tight(im.crop((0, 0, 16, 32))), tight(im.crop((16, 0, 32, 32)))  # the pair, side by side
    out = Image.new("RGBA", (a.width + b.width + 1, max(a.height, b.height)))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 1, 0))
    return out


def portrait(m):
    return P.portrait(m[0], m[1], m[2] or "adventurer", m[3], m[4], tool=m[0])


if __name__ == "__main__":
    for i, m in enumerate(MIXES):
        portrait(m).save(os.path.join(ART, "mix%d.png" % i))
    portrait(WORN).save(os.path.join(ART, "worn.png"))
    for oid in wardrobe.IDS:
        if oid.startswith(M):
            tile("head", oid).save(os.path.join(ART, "head_%s.png" % oid))
    for part, oid in zip(P.PARTS[1:], WORN[1:]):
        tile(part, oid).save(os.path.join(ART, "%s_%s.png" % (part, oid)))
    name = names()
    with open(os.path.join(HERE, "data.js"), "w") as f:
        f.write("const NAME=%s;\nconst MIX=%s;\nconst WORN=%s;\n" % (json.dumps(name, indent=1), json.dumps(MIXES), json.dumps(WORN)))

    clips = []
    for i, verb in WORK:
        h, b, l, g, _ = MIXES[i]
        with P.side_mix(h, b, l or "adventurer", g):
            clips.append(anim.player_clips("player", "starsteel", verb)[verb])
    print([(len(c), c[0].size) for c in clips])
    z, frames = 5, []
    for i in range(7):
        sh = Image.new("RGBA", (len(clips) * 50, 50), (38, 32, 27, 255))
        for k, fr in enumerate(clips):
            sh.alpha_composite(fr[i % len(fr)], (k * 50 + 1, 1))
        frames.append(sh.resize((sh.width * z, sh.height * z), 0).convert("RGB"))
    frames[0].save(os.path.join(HERE, "work.gif"), save_all=True, append_images=frames[1:], duration=[260, 120, 120, 200, 70, 200, 160], loop=0)
    if os.environ.get("SHEET"):
        sh = Image.new("RGB", (frames[0].width, 750))
        for r, i in enumerate((0, 3, 5)):
            sh.paste(frames[i], (0, 250 * r))
        sh.save(os.environ["SHEET"])
