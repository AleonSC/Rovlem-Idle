#!/usr/bin/env python3
"""Lemrov Idle art generator: item, node and monster sprites drawn from shapes.

This file is the command line; the drawing lives in art/ (core.py: canvas, styles, render; one module per
kind of subject; subjects.py: every sprite id and its draw function; sheets.py: build).

Every subject is drawn once in normalized 0..1 coordinates (base shapes, shadows, highlights);
a style decides resolution, anti-aliasing, outline and lighting:
  pixel   - 32x32, hard edges, 1px dark outline (Unity: point filter)
  painted - 128x128, anti-aliased, soft outline, top-left light and a drop shadow

Usage:
  python3 Tools/ArtGen/artgen.py sample            # style comparison sheet -> Tools/ArtGen/out/
  python3 Tools/ArtGen/artgen.py build [style]     # write Assets/Resources/Art/** + contact sheet + anim strips
  python3 Tools/ArtGen/artgen.py backgrounds       # only the Background cosmetic tiles (also part of build)
  python3 Tools/ArtGen/artgen.py backdrops         # only the skill backdrops behind node lists (also part of build)
  python3 Tools/ArtGen/artgen.py underwater        # only Fishing's underwater backdrops (also part of build)
  python3 Tools/ArtGen/artgen.py cursors           # only the Cursor cosmetic sprites (also part of build)
  python3 Tools/ArtGen/artgen.py tips              # only the one-time tips' drawings (also part of build, which draws what they're made from)
  python3 Tools/ArtGen/artgen.py stall             # only the Trading Post's market stall (also part of build)
  python3 Tools/ArtGen/artgen.py hall              # only the Reaper's Hall furniture (also part of build)
  python3 Tools/ArtGen/anim.py preview             # chop_preview.gif + chop_frames.png
"""
import sys

from art.core import ART, Canvas, OUT, OUTLINE, STYLES, Style, hexc, render, shade  # noqa: F401 (used by anim.py)
from art.cartography import TERRAINS as SURVEYS  # noqa: F401 (used by anim.py)
from art.crafting import GEMS, JEWEL_GEMS, JEWEL_METALS, WEAPON_WOOD as _WEAPON_WOOD, totem_id  # noqa: F401 (used by anim.py)
from art.husbandry import ANIMALS, BARN_CHORES, RARE_ANIMALS  # noqa: F401 (used by anim.py)
from art.item_icons.food import MEAT_DISHES  # noqa: F401 (used by anim.py)
from art.sailing import DOCK_CHORES  # noqa: F401 (used by anim.py)
from art.farming import CHORES, FARM_PLOTS, FRUIT_TREES, HERBS, herb_head, orchard_untilled, planter_crop, planter_untilled, plot_crop, plot_untilled, tree_crop, tree_head  # noqa: F401 (used by anim.py)
from art.foraging import TEAS  # noqa: F401 (used by anim.py)
from art.devotion import INCENSE, PYRE_WOODS  # noqa: F401 (used by anim.py)
from art.herblore import POTIONS  # noqa: F401 (used by anim.py)
from art.construction import BUILD_IDS, REPAIRS  # noqa: F401 (used by anim.py)
from art.inscription import GLYPHS  # noqa: F401 (used by anim.py)
from art.ranged_magic import ARROWS, HORNS as _HORNS  # noqa: F401 (used by anim.py)
from art.style_armour import LEATHER, ROBES  # noqa: F401 (used by anim.py)
from art.subjects import SUBJECTS  # noqa: F401 (used by anim.py)
from art.backdrops import backdrops
from art.backgrounds import backgrounds
from art.underwater import underwater
from art.cursors import cursors
from art import tips
from art.stall import stall
from art.hall_pieces import hall_pieces
from art.sheets import build, sample_sheet

HORNS = list(_HORNS)  # used by anim.py
WEAPON_WOODS = list(_WEAPON_WOOD)  # used by anim.py


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sample"
    if cmd == "sample":
        sample_sheet()
    elif cmd == "backgrounds":
        backgrounds()
    elif cmd == "backdrops":
        backdrops()
    elif cmd == "underwater":
        underwater()
    elif cmd == "cursors":
        cursors()
    elif cmd == "tips":
        tips.build()
    elif cmd == "stall":
        stall()
    elif cmd == "hall":
        hall_pieces()
    elif cmd == "build":
        build(sys.argv[2] if len(sys.argv) > 2 else "pixel")
    else:
        print(__doc__)
