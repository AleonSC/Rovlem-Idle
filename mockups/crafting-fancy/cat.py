"""The game's own cat (it walks round on top of the backdrop), stood in for the pictures."""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "Workshop", "cat.png")
CLIPS = {"sleep": (80, 16), "look": (56, 24)}
TINT = {"night": (.5, .55, .72), "dawn": (.95, .82, .8), "day": (1, 1, 1), "dusk": (1, .76, .64)}  # DayLight.Tint


def cat(im, look, clip, i, fps, x, y, flip=False):
    """Draws it on a frame of the scene: the clip at frame i of the 12 a second loop, its feet at (x, y)."""
    a, n = CLIPS[clip]
    k = a + int(i / 12 * fps) % n
    c = Image.open(SHEET).convert("RGBA").crop((k % 14 * 49, k // 14 * 42, k % 14 * 49 + 49, k // 14 * 42 + 42))
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    r = [b.point(lambda v, q=q: int(v * q)) for b, q in zip(c.split(), TINT[look] + (1,))]
    im.alpha_composite(Image.merge("RGBA", r), (x - 24, y - 30))
