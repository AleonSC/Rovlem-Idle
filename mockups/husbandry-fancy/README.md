# Husbandry: the barn (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_barn.py`, `living_barn_animals.py` and `living_barn_cat.py`,
shown by `SkillPanel.Living`, its cat by `BarnCat`. "Today" in the pictures is from before it (`today-*.png`).

Husbandry's living light backdrop, redrawn at the detail of Sailing's and Woodcutting's places. The same barn with
everything in its place: hay lofts, bowl and ladder, door on the yard, shelf of jars, lanterns, tools, cows at the rack,
pigs, sheep, hens on the roost, rails. Same sizes (432x150, upright 144x256), same 4 s loops, one per time of day.

- `0-today-vs-new.png`: day, old and new. `2-every-look.png`, `3-upright.png`: dawn, day, dusk and night, old and new.
- `day.gif`, `dawn.gif`, `dusk.gif`, `night.gif`, `day-tall.gif`, `night-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `4-dimming.png`: **A** today's 20% dimming, **B** 45% (as Woodcutting,
  Foraging and Construction), with the cards' own frosted glass kept at 20%.
- Moving: cows chew and swish, a pig roots at the trough while a piglet trots, sheep graze, hens peck and wander, the cat
  breathes, lanterns swing and flicker, moths, flies, dust in the window light, clouds and trees outside.
- New in the upright one: door leaves, a window, the rope, the cat and a hen on the floor.
- `cat-round.gif`: the cat's round from when it wakes, added when it was built (stretch, leap, eat, wash). It only dozes in the others.

The page is HTML laid out after the game's styles, not a game capture; its pen strip is `mockups/pen-strip`'s.
Run: `python3 make.py` (25 s), `node shot.js`, `python3 make.py grid`.
