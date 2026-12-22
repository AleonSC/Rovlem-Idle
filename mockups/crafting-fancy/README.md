# Crafting: the workshop redrawn (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_crafting.py` with `living_crafting_props.py` and
`living_crafting_kit.py`, shown by `SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the Crafting recipes, redrawn at the detail of Sailing's and Woodcutting's places. The same
room with the same things in the same spots, same sizes (432x150, upright 144x256), same 4 s loop per time of day. The floor,
bench top and sill stay where the cat walks (its routine needs no change).

- `0-today-vs-new.png`, `3-upright.png`: old and new, dawn, day, dusk and night. `<look>.gif`, `dusk-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees' places,
  Foraging's tent and Construction's house), with the cards' own frosted glass kept at 20%.
- How: every pixel knows which way it faces and how far it stands out, so the lantern, candles and window light the props'
  shapes and throw their shadows, which swing with the lantern.
- Added: timber posts and braces, dyed yarn on pegs, an apron and a rope coil, a trunk, drawers in the bench, a cushion where
  the cat naps, flowers on the sill; a cottage and fields by the windmill.
- Moving: the lantern and its shadows swing, the wheel turns with its treadle, herbs sway, candles flicker, dust turns in the
  beams, the mill, clouds, smoke and birds outside, a moth after dark, gleams on metal and gems.

The cat in the pictures is the game's own art, pasted in. Upright has no spinning wheel, shelves or barrel (as today).
The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (25 s), `node shot.js`, `python3 make.py grid`.
