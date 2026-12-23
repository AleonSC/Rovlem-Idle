"""Draws every creature's clips and portrait once, in parallel: <id>_<clip>.png strips and <id>.png."""
import os
from multiprocessing import Pool

from PIL import Image

import beasts1, beasts2, beasts3, beasts4  # noqa: F401 (they register themselves)
from kit import CX, GROUND, Creature, clips

ORDER = ["straw_dummy", "wooden_dummy", "armoured_dummy", "chicken", "goblin", "bandit", "skeleton", "troll", "wyvern", "stone_golem", "wraith",
         "frost_giant", "elder_drake", "rift_stalker", "astral_titan", "grubb", "drowned_lamplighter", "hollow_star", "threshold_titan"]


def bake(job):
    i, out = job
    w = Creature.all[i]
    w.portrait().save(os.path.join(out, i + ".png"))
    boxes = {}
    for name, frames in clips(w).items():
        bb = [f.getbbox() for f in frames if f.getbbox()]
        x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
        s = Image.new("RGBA", ((x1 - x0) * len(frames), y1 - y0))
        for k, f in enumerate(frames):
            s.paste(f.crop((x0, y0, x1, y1)), (k * (x1 - x0), 0))
        s.save(os.path.join(out, "%s_%s.png" % (i, name)), optimize=True)
        boxes[name] = [x0 - CX, y0 - GROUND, x1 - x0, y1 - y0, len(frames)]  # left and top from the feet
    return i, boxes


def bake_all(out):
    with Pool() as p:
        done = dict(p.imap_unordered(bake, [(i, out) for i in ORDER]))
    return {i: done[i] for i in ORDER}
