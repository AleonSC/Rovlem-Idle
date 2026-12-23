# Questing: the guild hall redrawn (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_questing.py` with `living_questing_props.py`, shown by
`QuestsPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the quest log, redrawn at the detail of the other skills' rooms (Crafting, Fletching, Arcana).
The same room with the same things in (nearly) the same spots, same sizes (480x270, upright 144x256), same 4 s loop.

- `0-today-vs-new.png`, `3-upright.png`: old and new. `hall.gif`, `hall-tall.gif`: moving.
- `1-in-page.png`: behind the quest log at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the other redrawn
  skills), and B with a quest picked. `page.html`: the same, moving.
- **Kept:** quest board, arched window onto the mountains and castle, map table with the dagger, quill, compass, tankard and
  candle, hearth with kettle, antlers and crossed swords, sleeping hound, lantern, barrel, crate and staff.
- **New:** a shelf with a keepsake from each quest (golden hen, marsh lamp, fallen star, splinter of the tear); stained glass with
  the guild's star; banners and shields; wall lamps by the board; notices for the quests, red thread between their pins; a pack,
  a shield, a chest, rolled maps, firewood, a carpet.
- **Moving:** the fire and its sparks, lamps and candles (the shadows swing with the lantern), banners, notices, the kettle's
  steam, dust in the sunbeam, clouds, flags, birds and a dragon round the castle; the hound breathes, twitches an ear, wags and
  dreams.
- Always day, as today. The upright one has no hearth (as today; its glow comes in from the right), chest or barrel.

The page is HTML laid out after the game's styles, not a game capture.
Run: `python3 make.py` (12 s), `node shot.js`, `python3 make.py grid`.
