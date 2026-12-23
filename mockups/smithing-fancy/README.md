# Smithing: the lava works (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_smithing.py`, shown by `SkillPanel.Living`. "Today" in
the pictures is from before it (`today*.png`).

The living light backdrop behind the Smithing recipes, redrawn at the detail of Sailing's and Woodcutting's places. Same
scene and layout (two lava falls, the river, the paddle wheel, the bucket lift, basalt columns, glowing cracks), same
sizes (864x150 with the shaft still at x 432, so it still slides under your furnace; upright 144x256), same 4 s loop.

- `0-today-vs-new.png` (the part you see behind the cards), `1-whole.png`, `4-upright.png`: old and new.
- `works-middle.gif`, `works-tall.gif`, `works.gif`: moving.
- `2-in-page.png`: behind the cards at 45%. `3-dimming.png`: **A** today's 20% dimming, **B** 45% (as Woodcutting,
  Foraging and Construction), with the cards' own frosted glass kept at 20%.
- Better: every slab of rock is lit on the side facing the lava; the falls break on ledges; the river has dark crust
  drifting on it; the wheel, chain and buckets are real machinery; arches show a deeper cavern with falls far off.
- New: a stone quay with bars, a crucible and a barrel, two lanterns, obsidian on the near bank, and the forge's
  salamander from the scene above.
- The river now runs left, so the wheel, its chain and the lift all turn the right way for full buckets to go up.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in, and the gear cards'
times and xp are made up.
Run: `python3 make.py` (20 s), `node shot.js`, `python3 make.py grid`.
