"""Divination's scenes behind the node list and its cards (SkillPanel; living_divining.py): a land per group of wisps and one for
the omens; the page's own is the Rift's, where the first wisps came from.

fx(land) draws one, wide and upright, and saves its stills: Art/DivineBackdrops/<land>, its blur in Art/DivineBackdropBlur and, in
living light, LivingBackdrops/divination_<land>_blur. Returns its loop, "divination_living_<land>" (the page's own is also
"divination_living" and "divination_living_portrait"), and the stills for the contact sheet."""
import os

from PIL import ImageFilter

from . import living_divining as ld
from .core import ART

OWN = "rift"


def _save(im, blur, *path):
    im = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    folder = os.path.join(ART, path[0])
    os.makedirs(folder, exist_ok=True)
    im.save(os.path.join(folder, path[1] + ".png"))


def fx(land, blur):
    wide, sheet = ld.frames(land), "living_divining_" + land
    loop = {"loops": [(sheet, 0, 0, ld.FPS, wide)]}
    out = {"divination_living_" + land: loop}
    still = wide[ld.STILL]
    _save(still, 0, "DivineBackdrops", land)
    _save(still, blur, "DivineBackdropBlur", land)
    _save(wide[0], blur, "LivingBackdrops", "divination_" + land + "_blur")
    if land == OWN:
        tall = ld.frames(land, True)
        out["divination_living"] = loop
        out["divination_living_portrait"] = {"loops": [(sheet + "_tall", 0, 0, ld.FPS, tall)], "scene_w": tall[0].width, "scene_h": tall[0].height}
        _save(still, 0, "Backdrops", "divination")
        _save(still, blur, "BackdropBlur", "divination")
        _save(tall[ld.STILL], 0, "BackdropsPortrait", "divination")
        _save(tall[ld.STILL], blur, "BackdropPortraitBlur", "divination")
        _save(wide[0], blur, "LivingBackdrops", "divination_blur")
        _save(tall[0], blur, "LivingBackdrops", "divination_tall_blur")
    return out, ("divination " + land, still)
