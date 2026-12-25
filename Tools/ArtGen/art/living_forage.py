"""Foraging's plants behind the node list: each one's own place (a cottage behind the flax, a fairy ring in old woods, a sea
cliff, a glade under the stars...), shown while you forage it (SkillPanel). Like Woodcutting's trees (living_trees.py, on
their kit): 432x150, lit per pixel by its own light and ordered-dithered (15 levels), a 4 s loop.
mockups/forage-scenes-detailed has the pictures the owner picked. Early plants are out in daylit fields, lanes and a farmyard
(living_forage_fields.py); later ones go deeper: old woods, a sea cliff, a marsh, night glades (living_forage_deep.py). The
plants woven into robes are in living_forage_fibres.py. What grows and lives in them is in living_forage_kit.py.
backdrops.py writes each as a still (Art/ForageBackdrops/<node>, frame STILL) and as the loop played with living light on
(BackdropFx "foraging_living_<node>", SkillPanel.LivingSpots), with their blurs.
The silverbarks' trunks stay under their leaves (the owner's rule).
A new Foraging node needs a scene in SCENES (CONTENT_RULES.md)."""

from .living_forage_deep import CliffsideNests, GlowcapHollow, MarshHerbBeds, MushroomRing, SilverbarkThicket, StarbloomGlade
from .living_forage_fibres import LotusPond, MothCocoons, NightbloomDell, RiftCocoons, ThistlePatch
from .living_forage_fields import BerryBush, CottonBush, FlaxField, FlaxPatch, Henhouse, NestingHedge, SunfruitBush, WildHive
from .living_trees_kit import FPS, H, N, V, W, feather  # noqa: F401

SCENES = {"flax_patch": ("Flax Patch", FlaxPatch), "berry_bush": ("Berry Bush", BerryBush), "cotton_bush": ("Cotton Bush", CottonBush),
          "nesting_hedge": ("Nesting Hedge", NestingHedge), "henhouse": ("Henhouse", Henhouse), "mushroom_ring": ("Mushroom Ring", MushroomRing),
          "flax_field": ("Flax Field", FlaxField), "sunfruit_bush": ("Sunfruit Bush", SunfruitBush), "cliffside_nests": ("Cliffside Nests", CliffsideNests),
          "glowcap_hollow": ("Glowcap Hollow", GlowcapHollow), "marsh_herb_beds": ("Marsh Herb Beds", MarshHerbBeds),
          "silverbark_thicket": ("Silverbark Thicket", SilverbarkThicket), "starbloom_glade": ("Starbloom Glade", StarbloomGlade),
          "wild_hive": ("Wild Hive", WildHive), "thistle_patch": ("Thistle Patch", ThistlePatch), "lotus_pond": ("Lotus Pond", LotusPond),
          "moth_cocoons": ("Moth Cocoons", MothCocoons), "nightbloom_dell": ("Nightbloom Dell", NightbloomDell), "rift_cocoons": ("Rift Cocoons", RiftCocoons)}

STILL = 6  # the frame shown with living light off


def frames(node):
    """The loop's N frames (edges feathered) for a Foraging node in SCENES."""
    V.use(1, W, H, 0, 0)
    try:
        s = SCENES[node][1](node)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
