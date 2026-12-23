# Foraging: the tent, as detailed as Woodcutting and Sailing (mockup)

**Built** on 2026-12-23 at 45%: `Tools/ArtGen/art/living_tent.py` and `living_tent_props.py`, shown by `SkillPanel.Living`.
"Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the plant list while you aren't foraging. The same scene as before: every shelf, basket, herb and lamp where it was, same sizes (432x150, upright
144x256), same 4 s loop, same 45%. Only the drawing changes. It replaces the plainer "like Arcana" level of detail, at the
owner's request ("as detailed as sailing and woodcutting ... basically the same scene, just better details").

- `0-today-vs-new.png`, `2-upright.png`: old and new. `tent.gif`, `tent-tall.gif`: moving.
- `1-beside-the-others.png`: next to Woodcutting's forest and Sailing's harbour. `3-in-page.png`: behind the cards at 45%.
- Redrawn: creased, stitched canvas lashed to log beams; curtains the sun shines through; Woodcutting's pines, a clear low
  sun and a path outside; woven baskets, labelled jars, bound books, a patterned rug, worn boards with sunbeams over them.
- New things, all small: a potted ivy on the shelves, a patch on the canvas, birds outside.
- Moving: as today (lantern, herbs, flax, grass, clouds, dust, spores, robin, butterfly), plus the sunbeams and birds.

The page is HTML laid out after the
game's styles, not a game capture. Run: `python3 make.py` (15 s), `node shot.js`, `python3 make.py grid`.
