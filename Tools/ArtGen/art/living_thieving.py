"""Thieving's jobs in "living light" (Settings → Living light backdrops; mockups/thieving-places-fancy): a scene for each
job's place, which fades in while you work the job ("thieving_living_<job id>", SkillPanel.LivingSpots; Thieving has no still
job scenes, so with the setting off the jobs keep the still alley), as strong as the living alley they fade in over
(living_alley.py; SkillPanel.PlaceOpacity). The jobs share 12 places (JOBS). All at night, as 4 s loops, wide only.
The places are drawn in living_thieving_streets.py, living_thieving_halls.py and (the hidden ones) living_thieving_caves.py, with
living_thieving_kit.py.
"""

from . import living_thieving_caves as caves, living_thieving_halls as halls, living_thieving_streets as streets
from .living_combat import V
from .living_trees_kit import FPS, H, N, W, feather

JOBS = {
    "farmstead": ["npc_farmer", "chest_farmhouse"], "docks": ["npc_fisherman", "chest_tackle_box"],
    "guardhouse": ["npc_guard", "chest_guardhouse"],
    "market": ["npc_merchant", "breakin_townhouse", "chest_strongbox", "breakin_jeweller"],
    "warehouses": ["npc_courier", "breakin_warehouse"], "estate": ["npc_noble", "chest_noble_coffer", "breakin_estate"],
    "bank": ["npc_banker", "heist_bank_vault"], "barracks": ["npc_knight", "breakin_barracks", "chest_footlocker"],
    "tower": ["npc_archmage", "heist_wizard_tower"],
    "palace": ["npc_treasurer", "chest_royal_strongbox", "heist_royal_treasury"],
    "cove": ["breakin_smugglers_stash"], "lair": ["heist_dragons_hoard"],
}
PLACES = {"farmstead": streets.Farmstead, "docks": streets.Docks, "guardhouse": streets.Guardhouse, "market": streets.Market,
          "warehouses": streets.Warehouses, "estate": halls.Estate, "bank": halls.Bank, "barracks": halls.Barracks,
          "tower": halls.Tower, "palace": halls.Palace,
          "cove": caves.SeaCave, "lair": caves.DragonLair}
SCENES = {job: place for place, jobs in JOBS.items() for job in jobs}   # job id -> its place

_cache = {}


def frames(place):
    """A place's N frames (edges feathered), cached: several jobs share one."""
    if place not in _cache:
        V.use(1, W, H, 0, 0)
        try:
            s = PLACES[place](place)
            _cache[place] = [feather(s.frame(i / N)) for i in range(N)]
        finally:
            V.use()
    return _cache[place]
