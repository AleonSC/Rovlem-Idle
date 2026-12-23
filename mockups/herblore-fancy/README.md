# Herblore: the cellar redrawn (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_herblore.py`, shown by `SkillPanel.Living`. "Today" in the
pictures is from before it (`today*.png`).

The living light backdrop behind the potion list, redrawn to the detail of Woodcutting's places and Sailing's seas, on
Woodcutting's own kit. Same sizes (432x150, upright 144x256), same two 4 s loops (idle, and brewing faded in over it).

- `0-today-vs-new.png`, `3-upright.png`: today, new, new while brewing. `cellar*.gif`: moving.
- `1-in-page.png`: behind the cards at 45%, brewing. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees'
  places and the forager's tent), with the cards' own frosted glass kept at 20%. `page.html`: the same, moving.

**Kept:** the cauldron on its hearth, moonlit window, potion shelves, still, drying herbs, Bubbles the toad.
**New:** a vault on two pillars, a copper hood over a brick hearth, a garden and lamplit glasshouse outside the window, an
apothecary's chest, plant charts, a glowcap grotto through an arch, wet flagstones that mirror the light.
**Idle:** the brew bubbles green and runs down the pot, fire and candles flicker, steam curls, herbs sway, the still drips,
clouds cross the moon, spores drift, Bubbles blinks and looks round.
**Brewing:** the ladle stirs itself, the brew turns green, violet and gold, five finds circle over it, runes ring the pot,
sparks wind up the hood, its leaf mark lights and the room takes the brew's colour.

The page is HTML laid out after the game's styles, not a game capture: the cards a row, their times and xp are stand-ins.
Run: `python3 make.py` (20 s), `node shot.js`, `python3 make.py grid`.
