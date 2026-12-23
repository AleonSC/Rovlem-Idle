# Inscription: the library redrawn (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_inscription.py` with `living_inscription_props.py` and
`living_inscription_view.py`, shown by `SkillPanel.Living`. "Today" in the pictures is from before it (`today*.png`).

The living light backdrop behind the Inscription recipes, redrawn at the detail of Sailing's and Woodcutting's places. The same
room as today with the same things in the same spots: shelves round three arched windows, the ladder, the rune rug, the floating
grimoire, floating candles, books on the wing. Same sizes (432x150, upright 144x256), same 4 s loop per time of day.

- `0-today-vs-new.png`, `3-upright.png`: old and new at dawn, day, dusk and night. `4-close-up.png`: the night one, large.
- `dawn.gif`, `day.gif`, `dusk.gif`, `night.gif`, `dusk-tall.gif`: moving.
- `1-in-page.png`: behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% (as the other redrawn
  skills), with the cards' own frosted glass kept at 20%. `page.html`: the same, moving.
- **Redrawn:** every book has a spine, bands and a label, in sets, leaning or piled; carved bookcases, stone arches, a woven
  rug, a thick grimoire. The candles and windows light all of it and throw shadows.
- **Changed:** the windows look out on one valley (a waterfall, a castle, a town), so there is one sun or moon crossing them,
  not one in each.
- **New, all small:** a rune in coloured glass at the top of each window; glyphs, scrolls, crystals, globes, skulls and ferns
  among the books; under the side windows a desk, and a basket of scrolls by a pile of tomes; an owl on the sill.
- **Moving:** as today (candles, dust, motes, twinkling spines, the turning rug and page), plus a book that leaves its shelf, flies
  a round and puts itself back; a quill writing by itself; runes rising off the rug; the owl looking about; clouds, birds,
  the waterfall, lit windows, a shooting star.
- Upright has one window, as today, and no desk or tomes.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a picture.
Run: `python3 make.py` (`python3 make.py stills` for the pictures alone), `node shot.js`, `python3 make.py grid`.
