"""Today's loops, kept so they survive a later build: a sheet of all eight, wide and upright, and one frame each."""
import sys
from multiprocessing import Pool

from PIL import Image

import kit  # noqa: F401  (the path to Tools/ArtGen)
from art import living_devotion as old

GODS = ["none", "solenne", "aurel", "meridane", "varkhul", "pellwick", "korrath", "morvaine"]


def one(a):
    return old.frames(*a)[6]


if __name__ == "__main__":
    with Pool() as p:
        for tall in (False, True):
            ims = p.map(one, [(g, tall) for g in GODS])
            w, h = ims[0].size
            s = Image.new("RGBA", (w * len(ims), h))
            for i, im in enumerate(ims):
                s.paste(im.convert("RGBA"), (i * w, 0))
            s.save("today-all%s.png" % ("-tall" if tall else ""))
