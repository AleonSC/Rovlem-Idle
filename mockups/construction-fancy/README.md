# Construction: the house going up (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_construction.py` and `living_construction_house.py`,
shown by `SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the Construction recipes, redrawn from flat shapes with the trees' kit. Same eight builds
at the same levels (1, 10, 20, 35, 50, 65, 80, 99), same sizes (432x150, upright 144x256), same 4 s loops.

- `0-today-vs-new.png`, `3-upright.png`: old and new, every level. `lv<level>.gif`, `lv99-tall.gif`, `growing.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees' places and
  Foraging's tent), with the cards' own frosted glass kept at 20%.
- New: the time of day moves on with the build, misty dawn over the ruin to a starry dusk at the manor.
- Moving: builders hammer, sawyers saw, a treadwheel crane lifts beams, stone, then tiles; mill, lake, smoke, campfire,
  leaves and grass; later hens, a cat, the flag and fireflies.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (35 s), `node shot.js`, `python3 make.py grid`.
