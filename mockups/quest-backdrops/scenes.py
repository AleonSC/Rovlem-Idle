"""The scenes by quest node, and their frames (as living_forage.frames makes them)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art.living_trees_kit import H, N, V, W, feather  # noqa: E402,F401
from hen import Coop, Feathers  # noqa: E402
from marsh import Lighthouse, Reeds  # noqa: E402
from star import Starstone  # noqa: E402

SCENES = {
    "quest_wade_reeds": ("Wade the Hollow Reeds", Reeds),
    "quest_slip_past": ("Slip past the Lightkeepers", Lighthouse),
    "quest_follow_feathers": ("Follow the Feathers", Feathers),
    "quest_stake_out": ("Stake out the Coop", Coop),
    "quest_mine_starstone": ("Dig up Fallen Starstone", Starstone),
}
STILL = 12


def frames(key, only=None):
    V.use(1, W, H, 0, 0)
    try:
        s = SCENES[key][1](key)
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()
