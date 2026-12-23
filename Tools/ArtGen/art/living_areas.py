"""The combat areas and the dungeons behind the Combat page in living light (CombatBackdrop.cs): a scene each, 432x150, and an upright
144x256 view of it for a tall screen: the same place at the same size, round `cx`, with the sky or the wood or the rock
above it (living_areas_kit.py). Both loop in 4 s. The fight's strip along the top is its own art (living_combat.py)."""

from . import jobs
from .living_areas_kit import H, V, W, feather
from .living_areas_dungeons import TrollCave
from .living_areas_lands import ForestRoad, OldBarrow, Outskirts, TrainingYard
from .living_areas_realms import AstralRift, DrakesSpire, Frostreach
from .living_areas_wilds import DeepQuarry, HollowMarsh, TrollHills, WyvernCrags

AREAS = {"training_yard": TrainingYard, "town_outskirts": Outskirts, "forest_road": ForestRoad, "old_barrow": OldBarrow,
         "troll_hills": TrollHills, "wyvern_crags": WyvernCrags, "deep_quarry": DeepQuarry, "hollow_marsh": HollowMarsh,
         "frostreach": Frostreach, "drakes_spire": DrakesSpire, "astral_rift": AstralRift,
         "troll_cave": TrollCave}
N, FPS = 48, 12
STILL = 26        # the frame shown when living light is off
TW, TH = 144, 256


def frames(area, tall=False, only=None):
    """The area's loop, edges feathered (only: just these frames)."""
    cls = AREAS[area]
    if tall:
        V.use(1, TW, TH, cls.tall.get("cx", W // 2) - TW // 2, H - TH)
    else:
        V.use(1, W, H)
    try:
        s = cls(cls.__name__.lower())
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()


def build():
    """(area, wide frames, tall frames) for every area, drawn side by side on the machine's cores."""
    out = iter(jobs.run([(frames, area, tall) for area in AREAS for tall in (False, True)]))
    return [(area, next(out), next(out)) for area in AREAS]
