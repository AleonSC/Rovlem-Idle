"""The monsters: each drawn from solid parts lit per pixel and posed by its joints, so it moves for real.

  clay     the drawing kit (Clay), a creature's key poses (Creature) and the clips made from them
  parts    arms, legs, wings, swords, dust: pieces the creatures share
  brutes   goblin, troll
  roads    the three dummies, chicken, bandit, skeleton
  wilds    wyvern, stone golem, wraith, frost giant
  realms   elder drake, rift stalker, astral titan, and the quests' bosses
  cave     the Troll Cave's: cave hound, troll digger, Old Mossback
  hides    the animals leather comes from: cow, wild ox, barrow viper, snow wolf
  silks    the creatures fabrics come from: giant spider, harpy, gem moth, will-o'-wisp, phoenix

A new monster: a draw function and its Creature(...) in one of these, and `"<id>": ("Monsters", beast("<id>"))` in subjects.py.
Its Monsters/<id>.png is a head-and-shoulders portrait. In the fight (Beast.cs) it is drawn at 2x from its clips,
Anim/<id>_idle (8 frames), _attack (7: ready, raise, raise, high, swing, impact, recover), _hit (3) and _death (7, the last
empty), each cut to its own size; Anim/monsters.txt says where a clip sits, from the point between the monster's feet.
"""
import os

from PIL import Image, ImageDraw

from .. import jobs
from ..core import font, hexc
from . import brutes, cave, hides, realms, roads, silks, wilds  # noqa: F401 (the creatures register themselves)
from .clay import CX, GROUND, Creature, clips

CLIPS = ("idle", "attack", "hit", "death")


class beast:
    """A monster's entry in SUBJECTS: its icon is a finished picture (core.render), looked up only when it is drawn."""

    def __init__(self, mid):
        self.mid = mid

    def picture(self):
        return Creature.all[self.mid].portrait()


def cut(frames):
    """A clip's frames side by side, cut to what they cover, and [left, top (from the feet), width, height, frames]."""
    boxes = [f.getbbox() for f in frames if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    w, h = x1 - x0, y1 - y0
    strip = Image.new("RGBA", (w * len(frames), h))
    for k, f in enumerate(frames):
        strip.paste(f.crop((x0, y0, x1, y1)), (k * w, 0))
    return strip, [x0 - CX, y0 - GROUND, w, h, len(frames)]


def _bake(mid, folder):
    """Writes one monster's strips; its line of monsters.txt."""
    who = Creature.all[mid]
    made = clips(who)
    line = [mid, round(who.wide * who.scale / 2)]
    for name in CLIPS:
        strip, box = cut(made[name])
        strip.save(os.path.join(folder, "%s_%s.png" % (mid, name)), optimize=True)
        line += box
    return " ".join(map(str, line))


def build(ids, folder):
    """Every monster's clips and monsters.txt; how many strips."""
    lines = jobs.run([(_bake, mid, folder) for mid in ids])
    with open(os.path.join(folder, "monsters.txt"), "w", newline="\n") as f:
        f.write("# id, half its body's width, then for %s: left, top, width, height, frames (from between its feet; art/beasts)\n" % ", ".join(CLIPS))
        f.write("\n".join(lines) + "\n")
    return len(ids) * len(CLIPS)


def _row(mid):
    who = Creature.all[mid]
    made = clips(who)
    return who.portrait(), [made["idle"][0], made["attack"][3], made["attack"][5], made["hit"][0], made["death"][2], made["death"][4]]


def sheet(ids, path, cols=2, scale=2):
    """The owner's contact sheet: every monster's portrait, stance, wind-up, blow, flinch and fall."""
    rows = jobs.run([(_row, mid) for mid in ids])
    pad, port, high = 10, 96, 88
    boxes = [[f.getbbox() for f in frames] for _, frames in rows]
    wide = max(sum(b[2] - b[0] + 6 for b in bb) for bb in boxes) * scale + port + pad * 3
    tall = high * scale + pad * 2 + 18
    out = Image.new("RGBA", (wide * cols, tall * -(-len(ids) // cols)), hexc("#12100e"))
    d = ImageDraw.Draw(out)
    for n, (mid, (face, frames)) in enumerate(zip(ids, rows)):
        x, y = n % cols * wide, n // cols * tall
        d.rectangle((x + 3, y + 3, x + wide - 4, y + tall - 4), fill=hexc("#2e2a24"))
        d.text((x + pad, y + pad), mid, font=font(14, True), fill=hexc("#d9ad55"))
        base, x = y + tall - pad - 6, x + pad
        out.alpha_composite(face.resize((port, port), Image.NEAREST), (x, base - port))
        x += port + pad
        for f, b in zip(frames, boxes[n]):
            f = f.crop(b)
            out.alpha_composite(f.resize((f.width * scale, f.height * scale), Image.NEAREST), (x, base - (GROUND - b[1]) * scale))
            x += (f.width + 6) * scale
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print(path)
