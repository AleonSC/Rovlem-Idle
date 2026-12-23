"""What you wear for a skill, shown while you work at it: its skilling outfit, its gloves, and Thieving's stealth gear.
anim.build_work_gear draws them into Art/WorkGear/<item>/, for the clips of the item's own skill only, same names and sizes
as the player's (Art/Anim/player_<clip>), over the default outfit: an Appearance outfit you picked is shown instead.

  a skilling outfit   the whole clip redrawn in it
  any other piece     only the pixels it changes, to lay over the clip (or the outfit's); alpha 1 marks one to clear

Game/UI/Fx/PlayerLook.cs lays the pieces in this order: LAYERS.
"""
import numpy as np
from PIL import Image

from .. import wardrobe
from ..outfits import OUTFITS
from . import looks
from .pixels import SKIN, rows_of

SKILL = "thieving"  # whose set the stealth gear goes in
LAYERS = ("legs", "boots", "body", "cape", "head", "gloves")
STEALTH = {i: l.kind for i, l in looks.LOOKS.items()
           if i in ("burlap_hood", "masquerade_mask", "shadowweave_vest", "padded_breeches", "felt_slippers", "midnight_cloak")}


class Piece(object):
    """A worn piece as outfit_art._piece draws it."""

    def __init__(self, look):
        self.art, self.pal = rows_of(look.art), look.pal


class Outfit(object):
    """A skilling outfit, drawn as a mastery outfit is (mastery_art.Mastery): bare hands with its trim at the wrist."""
    robed, holds, cuff = False, None, None

    def __init__(self, look):
        _, body, head = look.art
        self.colour, self.side = look.pal, (rows_of(head), rows_of(body))
        self.hand, self.rim = SKIN, look.pal["D"]
        self.legs, self.boot = look.pal["D"], look.pal["k"]

    def skirt(self):
        return self.legs


wardrobe.WORK_OUTFITS.update({"outfit_" + s: Outfit(looks.LOOKS["outfit_" + s]) for s in OUTFITS})


def items(skill):
    """The items shown at this skill's work, its outfit first."""
    return ["outfit_" + skill, "gloves_" + skill] + (["eelskin_gloves"] + sorted(STEALTH) if skill == SKILL else [])


class wearing(object):
    """with wearing(item): the player is drawn in it."""

    def __init__(self, item):
        self.item = item

    def __enter__(self):
        if self.item in wardrobe.WORK_OUTFITS:
            wardrobe.CURRENT[0] = self.item
        elif self.item in STEALTH:
            wardrobe.PIECES[STEALTH[self.item]] = Piece(looks.LOOKS[self.item])
        else:
            wardrobe.WORK_GLOVES[0] = looks.GLOVES[self.item]

    def __exit__(self, *_):
        wardrobe.CURRENT[0] = wardrobe.IDS[0]
        wardrobe.PIECES.clear()
        wardrobe.WORK_GLOVES[0] = None


def changed(plain, worn):
    """The pixels of worn that differ from plain, as an overlay."""
    a, b = np.array(plain.convert("RGBA")), np.array(worn.convert("RGBA"))
    a[a[..., 3] == 0], b[b[..., 3] == 0] = 0, 0
    out = np.where((a != b).any(-1, keepdims=True), b, 0)
    out[(a[..., 3] > 0) & (b[..., 3] == 0)] = (0, 0, 0, 1)
    return Image.fromarray(out.astype(np.uint8))


def lay(clip, piece):
    """clip with a piece's overlay on it, as PlayerLook does."""
    a, b = np.array(clip.convert("RGBA")), np.array(piece)
    a[b[..., 3] > 1] = b[b[..., 3] > 1]
    a[b[..., 3] == 1] = 0
    return Image.fromarray(a)
