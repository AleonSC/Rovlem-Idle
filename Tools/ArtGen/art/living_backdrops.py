""""Living light" backdrops (Settings → Living light backdrops; mockups/woodcutting-detailed, mockups/foraging-detailed):
a skill's base scene redrawn so the whole of it is lit and moving, as one 4 s loop. Light and fog are summed in colour
and ordered-dithered per channel, so the colours keep their hue, the light comes from a source you can point to, and
something always moves.

- woodcutting: a clearing in the pines, as detailed as each tree's own place (living_forest.py; no round trees, no
  foreground trunks: the owner's call): a brook falling into a pool, a fox asleep by a felled pine, beams in the haze.
- foraging: the forager's tent, as detailed as the trees' places (living_tent.py; mockups/forage-tent-detailed): a low sun
  through the open flap, a swinging lantern, a few baskets of finds, herbs drying, shelves, glowcaps, a robin.
- fishing: the open water you see while you aren't fishing, as detailed as the trees' places (living_spots.py "open";
  mockups/fishing-fancy): sun shafts through a rippling surface, a whale and her calf, a rowing boat overhead, a turning
  shoal, a chest of gold in the seagrass. Each spot's own water fades in over it (living_spots.py too).
- mining: a great cavern (living_cavern.py; mockups/mining-cavern): a shaft of light on giant crystals in a lake that
  mirrors them, far galleries in the haze, ore carts on a trestle, a hoist, lanterns, a canary and a mole. The ore cart
  still rolls past in front (fx(): BackdropFx's cart, in front of the loop).
- fletching: the bowyer's workshop, as detailed as the trees' places (living_workshop.py; mockups/fletching-fancy): sun
  through the window, coals under the glue pot, a swinging lantern, feathers drying on a cord, dust in the light.
- thieving: the alley at night, as detailed as the trees' places (living_alley.py; mockups/thieving-fancy): a clock
  tower under the moon, a swinging lantern, washing and sign swaying, a lookout with a rope, a cat on the eaves, eyes at
  the peephole, the watch passing. Each job's place has its own loop, as detailed (living_thieving.py).
- arcana: the sanctum, as detailed as the trees' places (living_arcana.py; mockups/arcana-fancy): a vaulted hall with a
  great window on the night, a library and a stillroom, a mirrored floor, the rune circle's pillar of light, an orrery.

Each is drawn wide (432x150) and tall for portrait (144x256). backdrops.py writes the frames as BackdropFx loops
("<skill>_living", "<skill>_living_portrait") and the cards' blurs (Art/LivingBackdrops); the still scenes stay as
they are. Drawn with only + - * / sqrt floor on numpy (backdrop_styles' dsin and friends), so the art check matches
on any CPU.
"""

import numpy as np
from PIL import Image

from . import living_alley
from . import living_arcana
from . import living_cavern
from . import living_forest
from . import living_herblore
from . import living_smithing
from . import living_spots
from . import living_tent
from . import living_workshop
from .backdrop_styles import BAYER
from .core import hexc

FPS = 12
SKILLS = ("woodcutting", "foraging", "fishing", "mining", "fletching", "thieving", "arcana", "herblore", "smithing")


def fx(sid, tall=False):
    """Extra BackdropFx lines for a skill's living spec (the mine's cart and lamps), or {}."""
    return living_cavern.fx(tall) if sid == "mining" else {}


def frames(sid, tall=False):
    """The loop's 48 frames (edges feathered) for a skill in SKILLS, wide or tall."""
    if sid == "woodcutting":
        return living_forest.frames(tall)
    if sid == "foraging":
        return living_tent.frames(tall)
    if sid == "fishing":
        return living_spots.frames("open", tall)
    if sid == "mining":
        return living_cavern.frames(tall)
    if sid == "fletching":
        return living_workshop.frames(tall)
    if sid == "arcana":
        return living_arcana.frames(tall)
    if sid == "thieving":
        return living_alley.frames(tall)
    if sid == "smithing":
        return living_smithing.frames(tall)  # 864 wide, as the still
    if sid == "herblore":
        return living_herblore.frames(tall)  # idle; the brewing loop is backdrops.py's
    raise KeyError(sid)


# ------------------------------------------------------------------ for the older mockups' make.py (fishing-detailed, ...)

def _rgb(c):
    return np.array(hexc(c)[:3], np.float64)


class _Grid:
    """The canvas size and its per-pixel coordinate and dither grids."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float64)
        self.dither = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]

    def feather(self, img):
        """Edges fade out (alpha), as backdrop_kit.finish (18 px)."""
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(self.w - 1 - self.xx, self.h - 1 - self.yy)) / 18, 0, 1)
        e = e * e * (3 - 2 * e)
        out = img.convert("RGBA")
        out.putalpha(Image.fromarray((e * 255).astype(np.uint8), "L"))
        return out
