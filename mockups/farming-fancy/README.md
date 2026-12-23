# Farming: the farm in more detail (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_farm.py` and `living_farm_parts.py`, shown by
`SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the Farming cards, redrawn with the trees' and Construction's kit. Same scene (windmill
on its hill, wheat, scarecrow and pumpkins, red barn, silo, farmhouse, fence, gate lantern), same four times of day,
same sizes (432x150, upright 144x256), same 4 s loops.

- `0-today-vs-new.png`, `3-upright.png`: old and new, every time of day. `farm-<look>.gif`, `farm-day-tall.gif`,
  `farm-whole-day.gif`: moving.
- `1-in-page.png`, `1b-in-page-dusk.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 28% dimming, **B** 45%
  (as Woodcutting, Foraging, Construction and Sailing), with the cards' own frosted glass kept at 28%.
- New in the scene: patchwork fields, cows on the hill, apple, birch, poplar and autumn trees, a stone mill with a gallery, a hayloft and
  rooster vane on the barn, a timbered farmhouse with flowers, hay bales, sunflowers, puffy lit clouds, dawn mist.
- Moving: sails, rooster vane, wheat, smoke, clouds and the scarecrow's head; a crow, hens and birds until dark, butterflies
  by day, fireflies at dusk and night, an owl at night.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (30 s), `node shot.js`, `python3 make.py grid`.
