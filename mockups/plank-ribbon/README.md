# Title plank and ribbon button (mockup)

**Picked and built: plank A, ribbon B** (`Tools/ArtGen/art/signs.py`, `banner.uss`).

Three looks for each, to mix freely. Today's plank is drawn at 4x and the ribbon is mostly flat colour; these are drawn at 2x
like the button skins, with a separate sprite for the small size.

| | Plank | Ribbon |
|---|---|---|
| **A** | Hewn oak: rough sawn ends, knots, nails | Folded satin: shaded tails and folds, stitched hem |
| **B** | Iron-bound: two boards in riveted iron straps | Rolled banner: ends curl into rolls, no tails |
| **C** | Guild sign: dark walnut, gold rim, a diamond at each end | Pennant: pointed ends, a stud in each, over a darker ribbon |

- `1-planks.png`, `2-ribbons.png`: every option beside today's, with the ribbon's states and small size.
- `3-`, `4-`, `5-shop-*.png`, `7-phones.png`: the Shop with A, B and C. `6-popups.png`: a window with each, plus plank C with ribbon A.
- Building it: every sprite is a 9-slice whose middle tiles sideways (`-unity-slice-type: tiled`), so any width works. The
  ribbon would be one grey sprite tinted with the theme's gold. Sizes stay the same, but for the ribbons' height
  (large 52 to 60 px, small 34 to 36) and long titles, whose planks grow about 60 px to clear the ends. Equipped button skins still need a check on top of the new tails.

HTML over new art, not a game capture. The Shop is `../bank-shop-living`'s. Remake: `python3 make.py`, then `node shot.js`.
