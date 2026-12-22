# Fletching: the bowyer's workshop (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_workshop.py`, shown by `SkillPanel.Living`. "Today" in
the pictures is from before it (`today*.png`).

The living light backdrop behind the Fletching recipes, redrawn to the detail of Sailing's places and Woodcutting's
forest. The same room with the same props in (nearly) the same places, same sizes (432x150, upright 144x256), same 4 s loop.

- `0-today-vs-new.png`, `3-upright.png`: old and new. `workshop.gif`, `workshop-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees' places,
  Foraging's tent and Construction), with the cards' own frosted glass kept at 20%.
- Moved a little so nothing overlaps: the feather line (off the quivers), the bench's jar, jig and glue pot, the target.
- Added: a pile of logs under the window, a bow's drawing and a hank of strings on the bare wall, a shelf under the bench,
  a green wainscot (as in the strip above the recipes), an archery range and a robin outside the window.
- Moving: trees and clouds outside, the robin, sunbeams and dust, feathers swaying and one falling, the lantern, coals,
  steam and sparks.

The page is HTML laid out after the game's styles, not a game capture; its bar is a still and its levels and xp are stand-ins.
Run: `python3 make.py` (15 s), `node shot.js`, `python3 make.py grid`.
