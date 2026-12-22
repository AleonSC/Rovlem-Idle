"""The game's own cat (it walks round on top of the backdrop), stood in for the pictures."""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "Workshop", "cat.png")
CLIPS = {"sleep": (80, 16), "look": (56, 24), "sit": (24, 16)}


def cat(clip, i, fps, x, y, w, h, flip=False):
    """An RGBA array the scene's size: the clip at frame i of the 12 a second loop, its feet at (x, y)."""
    a, n = CLIPS[clip]
    k = a + int(i / 12 * fps) % n
    im = Image.open(SHEET).convert("RGBA").crop((k % 14 * 49, k // 14 * 42, k % 14 * 49 + 49, k // 14 * 42 + 42))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = Image.new("RGBA", (w, h))
    out.paste(im, (x - 24, y - 30))
    return np.asarray(out).astype(float)
