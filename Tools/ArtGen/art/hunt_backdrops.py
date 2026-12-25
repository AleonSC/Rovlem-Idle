"""Hunter's scenes behind the node list (SkillPanel): each land is a place the game already has, a plant's (living_forage.py) or a
fight's (living_areas.py), shown while you hunt a beast that lives there; the page's own is the Woods'.

add(): a still (Art/HuntBackdrops/<land>, NodeDef.Group in lower case), in living light its loop ("hunter_living_<land>", on
the sheets that place already has), and the cards' blurs."""
import os

from PIL import ImageFilter

from . import living_areas, living_forage
from .core import ART

OWN = "woods"
LANDS = {"meadow": "flax_field", "woods": "forest_road", "highlands": "cliffside_nests", "marsh": "marsh_herb_beds", "frostwild": "frostreach",
         "riftlands": "astral_rift"}


def _save(im, blur, *path):
    im = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    folder = os.path.join(ART, path[0])
    os.makedirs(folder, exist_ok=True)
    im.save(os.path.join(folder, path[1] + ".png"))


def add(style_fx, areas, plants, blur):
    """areas: area -> (wide frames, tall frames); plants: node -> frames; style_fx: the loops made so far, added to."""
    for land, place in LANDS.items():
        wide, still, fps, sheet = ((areas[place][0], living_areas.STILL, living_areas.FPS, "living_combat_" + place) if place in areas else
                                   (plants[place], living_forage.STILL, living_forage.FPS, "living_forage_" + place))
        loop = {"loops": [(sheet, 0, 0, fps, wide)]}
        style_fx["hunter_living_" + land] = loop
        _save(wide[still], 0, "HuntBackdrops", land)
        _save(wide[still], blur, "HuntBackdropBlur", land)
        _save(wide[0], blur, "LivingBackdrops", "hunter_" + land + "_blur")
        if land != OWN:
            continue
        tall = areas[place][1]
        style_fx["hunter_living"] = loop
        style_fx["hunter_living_portrait"] = {"loops": [(sheet + "_tall", 0, 0, fps, tall)], "scene_w": tall[0].width, "scene_h": tall[0].height}
        _save(wide[still], 0, "Backdrops", "hunter")
        _save(wide[still], blur, "BackdropBlur", "hunter")
        _save(tall[still], 0, "BackdropsPortrait", "hunter")
        _save(tall[still], blur, "BackdropPortraitBlur", "hunter")
        _save(wide[0], blur, "LivingBackdrops", "hunter_blur")
        _save(tall[0], blur, "LivingBackdrops", "hunter_tall_blur")
