"""Fishing's waters in "living light" (Settings → Living light backdrops; mockups/fishing-fancy has the pictures the owner
picked), as detailed as Woodcutting's trees (living_trees.py, on their kit): 432x150, lit per pixel from a surface seen from
below and ordered-dithered (15 levels), a 4 s loop each. backdrops.py writes them as BackdropFx loops
"fishing_living_<scene>" (the scene as Art/Underwater names it: a water, or a node with water of its own) with their blurs
in Art/LivingBackdrops; SkillPanel.LivingSpots plays the spot's loop on the scene layer in place of its still
(underwater.py), under the fish, and the open water (living_backdrops.py) while no spot is worked.

- open: a whale and her calf, a rowing boat overhead with a baited line, a chest of gold, a ball of small fish turning. Also
  drawn upright (144x256) for phones.
- coast: a coral reef between kelp, a wreck in the haze, a turtle, clownfish, a giant clam, an anchor, a crab.
- lake: green and murky: lily pads and their stems, reeds, drowned trees, a duck dabbling, a frog, a newt, a sunken log.
- river: the current streaming past, a fall plunging in, an otter, willow roots, weed on boulders, pebbles, autumn leaves.
- trench (Abyssal Trench): far below the light: living walls, smoking vents, a whale's bones, jellyfish, tube worms, and an
  anglerfish that shows when its lure lights.
- pool (Leviathan's Pool): lower still: a drowned temple, its runes alight, and the Leviathan winding through it.

The waters are drawn in living_fishing_waters.py and living_fishing_deep.py, with living_fishing_kit.py. A new water, or a
spot with water of its own (underwater.SCENES), needs a scene in WATERS and a line in SCENES (CONTENT_RULES.md).
"""

from . import living_fishing_deep as deep, living_fishing_waters as shallow
from .living_trees_kit import FPS, H, N, V, W, feather  # noqa: F401 (FPS: backdrops.py)

WATERS = {"open": shallow.Open, "coast": shallow.Coast, "lake": shallow.Lake, "river": shallow.River,
          "trench": deep.Trench, "pool": deep.Pool}
# Art/Underwater's scene names (underwater.SCENES but the idle water) -> the water drawn for them.
SCENES = {"coast": "coast", "lake": "lake", "river": "river", "spot_anglerfish": "trench", "spot_leviathan_pool": "pool"}


def frames(water, tall=False):
    """The loop's N frames (edges feathered) for a water in WATERS; tall: upright, the open water only."""
    V.use(1, *((144, 256) if tall else (W, H)), 0, 0)
    try:
        s = shallow.OpenTall("open-tall") if tall else WATERS[water](water)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
