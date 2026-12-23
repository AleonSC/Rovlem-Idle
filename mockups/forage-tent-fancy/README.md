# Foraging: the tent (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_tent.py`, shown by `SkillPanel.Living`. The pictures
here are of the built scene; `today*.png` are from before it. Replaced on 2026-12-23 by the more detailed
`mockups/forage-tent-detailed`: running `make.py` here now draws that one.

The living light backdrop behind the plant list while you aren't foraging, redrawn. Same idea as before (the inside of the
forager's tent, a lantern, herbs drying, baskets of finds), same sizes (432x150, upright 144x256), same 4 s loop. Each
plant's own place still fades in over it while you forage. The first version was far busier; the owner asked for it "like
arcana", so it is drawn the same way: a calm wall, a few big plain props with room between them, one glowing centre.

- `0-today-vs-new.png`, `3-upright.png`: the old and the new one. `tent.gif`, `tent-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** 20% dimming, **B** 45% (as the trees' places), with the
  cards' own frosted glass kept at 20%. `page.html`: the same, moving.
- Moving: the lantern swings and flickers, herbs and flax sway, grass and clouds outside, dust in the light, the glowcaps
  pulse and their spores rise, a robin looks about, a butterfly crosses.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (10 s), `node shot.js`, `python3 make.py grid`.
