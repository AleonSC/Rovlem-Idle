# Cooking: the pantry (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_pantry.py`, `living_pantry_goods.py` and
`living_pantry_kit.py`, shown by `SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the Cooking recipes, redrawn at the detail of Sailing's and Woodcutting's places. The same
room as today: two dressers of preserves, the round window, candles, the rail of herbs, garlic and a ham, the counter with a
loaf, a bowl of apples and a pie. Same sizes (432x150, upright 144x256), same 4 s loops, same four looks through the day.

- `0-today-vs-new.png`, `3-upright.png`: old and new at dawn, day, dusk and night. `4-close-up.png`: the day one, large.
- `through-the-day.gif`; `dawn.gif`, `day.gif`, `dusk.gif`, `night.gif`, `dusk-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as Woodcutting's,
  Foraging's and Construction's), with the cards' own frosted glass kept at 20%.
- Every jar, cheese and pan is lit from the window's or a candle's side, so the shadows and shine change with the hour.
- Added: a view of the garden and a cottage from the window, painted tiles over the counter, a lantern in each dresser (lit
  dusk to dawn, wide only), a copper pan on the rail (three on the wall upright), a few more things on the shelves.
- Moving: candles and lanterns flicker, what hangs sways, the pie steams, dust drifts in the beam, clouds and chimney smoke
  pass outside, glass and copper glint, and the mouse runs out for a bite of cheese.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a picture.
Run: `python3 make.py` (15 s), `node shot.js`, `python3 make.py grid`.
