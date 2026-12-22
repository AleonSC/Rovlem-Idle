# Foraging: the tent, in detail (mockup)

The living light backdrop behind the plant list while you aren't foraging, redrawn. Same idea as today's (the inside of the
forager's tent, a lantern, herbs drying, baskets with the finds over their rims), same sizes (432x150, upright 144x256),
same 4 s loop. Each plant's own place still fades in over it while you forage.

- `0-today-vs-new.png`, `3-upright.png`: today's and the new one. `tent.gif`, `tent-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the trees' places),
  with the cards' own frosted glass kept at 20%. `page.html`: the same, moving.
- New: canvas in true perspective on a pole frame, the sunset through the flap laid along a woven rug, all 11 finds in woven
  baskets, shelves (jars, books, a nest, glowcaps under glass), a sorting bench, a drying rack, a cot and pack.
- Moving: the lantern swings and flickers, a bough's shadow on the canvas, herbs and flowers sway, a robin on the berry
  basket, kettle steam, moths, dust, a butterfly, birds and clouds outside, glowcaps and starblooms breathing.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (10 s), `node shot.js`, `python3 make.py grid`.
