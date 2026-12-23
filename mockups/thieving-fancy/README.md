# Thieving: the alley (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_alley.py`, shown by `SkillPanel.Living`. "Today" in the
pictures is from before it (`today*.png`).

The living light backdrop behind the job list while you aren't on a job, redrawn at the detail of Woodcutting's forest and
Sailing's harbour. The same scene as before (two brick houses, washing on a line, the lantern, the purse sign by a door,
barrels, crates, wet cobbles, the town's roofs under the moon, the cat), same sizes (432x150, upright 144x256), same 4 s loop.
Each job's own place still fades in over it; those ten places aren't redrawn here.

- `0-today-vs-new.png`, `3-upright.png`: the old and the new one. `alley.gif`, `alley-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees' places,
  Foraging's tent and Construction's house), with the cards' own frosted glass kept at 20%. `page.html`: the same, moving.
- New in it: a lane with steps up to a clock tower, half-timbered houses at the alley's end, a hooded lookout on the right
  roof with a rope down to an open window, WANTED bills, ivy, sacks of loot.
- Moving: the lantern swings and flickers (moths round it), washing and sign sway, the cat pads along the roof and back,
  someone crosses the lit room, a peephole in the door slides open and two eyes look out, the watch passes at the top of
  the lane, a rat runs past the door, bats cross the moon, chimneys smoke, the wet stones and puddles mirror the lights.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in. The scene is
`Tools/ArtGen/art/living_alley.py`, drawn with the trees' kit (`living_trees_kit.py`).
Run: `python3 make.py` (20 s), `node shot.js`, `python3 make.py grid`.
