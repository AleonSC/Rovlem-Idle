# Devotion: the temple redrawn (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_devotion.py` with its `living_devotion_*.py` parts, shown by
`SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the pyres, redrawn at the detail of Sailing's and Woodcutting's places. The same temple, dressed
for each patron as today, same sizes (432x150, upright 144x256), same 4 s loops.

- `0-today-vs-new.png`, `3-upright.png`: old and new, no patron and all seven gods. `<god>.gif`, `solenne-tall.gif`,
  `pellwick-tall.gif`: moving.
- `1-in-page.png`: behind the pyres at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the other redrawn skills),
  on Solenne, the brightest temple. `page.html#moving|0.45||korrath`: the same, moving, for any god.
- **Kept:** the round window with each god's sky, the four pillars, the statue on its plinth (same gods, much the same
  poses), the altar and its cloth, two braziers in the god's fire, the hangings, and each god's things about the floor.
- **New, everywhere:** arches between the pillars, stained glass round the window, a carved band of the god's sign, offerings and
  candles on the altar, the god's sign on the altar cloth.
- **New, by god:** none: ivy, rubble, cobwebs, a robin in the cold brazier. Solenne: sunflowers, flowering vines, butterflies.
  Aurel: a chest, gems, gold bars. Meridane: coral, kelp, jars, small fish. Varkhul: racks of tools, a quenching trough.
  Pellwick: masks, a chest, a black cat. Korrath: drums, helms, laurels on the pillars. Morvaine: urns, roses, a raven.
- **Moving:** the sky, flames, smoke and sparks (their light flickers over the stone and throws shadows), hangings, dust in the
  window's light; Aurel's scales tip, Pellwick's coin spins, Morvaine's lantern swings, Varkhul's cracks pulse, light ripples
  over Meridane's walls, lanterns sway, the cat, raven and robin stir.
- **Statues, small changes:** Korrath's sword, Varkhul's hammer and Meridane's trident sit a little lower, so the top edge no
  longer cuts them off; Solenne holds her sheaf in one arm and a sickle in the other; Pellwick has a hand of cards, not one;
  Meridane carries a pearl and wears a coral sash.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (30 s), `node shot.js`, `python3 make.py grid`.
