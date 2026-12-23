"""Quest steps with a place of their own behind the node list, shown while you work them (SkillPanel.NodeScene): the quest-only
nodes (SkillDef.QuestNodes) that happen somewhere else than the skill's usual room. The others (reading glyphs, the ward, the star
binding, the anchor) are done at your own bench and keep the room, and Cartography's page is its map. mockups/quest-backdrops has
the pictures the owner approved. As the trees' and plants' places: 432x150, lit per pixel, 4 s loops, wide only.
backdrops.py writes each as a still (Art/QuestBackdrops/<node>, frame STILL) and as the loop played with living light on
(BackdropFx "<skill>_living_<node>", SkillPanel.LivingSpots), with their blurs.
The scenes are in living_quest_marsh.py, living_quest_hen.py and living_quest_star.py.
A new quest step that has a place of its own needs a row in SCENES (CONTENT_RULES.md); nothing else in the game names them."""

from .living_quest_hen import Coop, Feathers
from .living_quest_marsh import Lighthouse, Reeds
from .living_quest_star import Starstone
from .living_trees_kit import FPS, H, N, V, W, feather  # noqa: F401

# quest node id -> (its name, its skill, its scene)
SCENES = {
    "quest_wade_reeds": ("Wade the Hollow Reeds", "foraging", Reeds),
    "quest_slip_past": ("Slip past the Lightkeepers", "thieving", Lighthouse),
    "quest_follow_feathers": ("Follow the Feathers", "foraging", Feathers),
    "quest_stake_out": ("Stake out the Coop", "thieving", Coop),
    "quest_mine_starstone": ("Dig up Fallen Starstone", "mining", Starstone),
}

STILL = 12  # the frame shown with living light off


def frames(node):
    """The loop's N frames (edges feathered) for a quest node in SCENES."""
    V.use(1, W, H, 0, 0)
    try:
        s = SCENES[node][2](node)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
