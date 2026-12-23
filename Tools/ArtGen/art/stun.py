"""The work scene's stunned thief (anim.py player_clips, verb "steal"): "<who>_steal_stunned[_<metal>]", 4 frames.
The worker, arm hanging, sways side to side while three stars circle above the head (WorkScene.cs plays it while
a failed theft's stun runs)."""
import math

from PIL import Image, ImageDraw

from artgen import hexc, OUTLINE

FRAMES = 4
SWAY = (-1, 0, 1, 0)  # px the whole worker leans each frame
STAR = hexc("#f6d65a")
# The stars' orbit: an ellipse over the head (the head is at 0.31, 0.46 of the 48px frame, see anim.py player_pose).
CX, CY, RX, RY = 15, 10, 9, 3


def _star(d, x, y):
    """A 5px plus-shaped star with a dark edge."""
    d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=OUTLINE)
    d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=OUTLINE)
    d.line([x, y - 1, x, y + 1], fill=STAR)
    d.line([x - 1, y, x + 1, y], fill=STAR)


def frames(body):
    """body: the rendered idle worker (48x48 RGBA, arm down). Returns the stunned strip's frames."""
    out = []
    for i in range(FRAMES):
        f = Image.new("RGBA", body.size, (0, 0, 0, 0))
        f.alpha_composite(body.crop((max(0, -SWAY[i]), 0) + body.size), (max(0, SWAY[i]), 0))
        d = ImageDraw.Draw(f)
        # Back stars first (upper half of the orbit), so the front ones sit on top.
        spots = []
        for k in range(3):
            a = math.radians(i * 30 + k * 120)
            spots.append((math.sin(a), CX + SWAY[i] + round(math.cos(a) * RX), CY + round(math.sin(a) * RY)))
        for _, x, y in sorted(spots):
            _star(d, x, y)
        out.append(f)
    return out
