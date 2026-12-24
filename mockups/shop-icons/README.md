# Shop icons (2026-12-24, picked and built)

**Picked**: set A, with set B's outfit and gloves, as the standard for all item and gear icons (`DECISIONS.md`; rules in `CONTENT_RULES.md`
"Item and gear icons"). In the game: `Tools/ArtGen/art/shop_goods.py`, for every skill.
`8-all` shows every new icon, `7-built` three skills' shelves with the game's own files.

## Second round: simpler
The owner liked the shading but wants icons easier to read. Three tones, no texture, big shapes, one accent each (`simple.py`).

- **A**: the first round's ideas with fewer parts. **B**: one bold object each (an open book, a piggy bank, crates, hats, a whistle).
- `5-simple`: now, A and B for every good. `6-simple-phone`: both on the phone's shelves (most things unlocked, the page a little taller than a phone, to show them all).
- To weigh in B: a piggy bank may say "saves coins" (Thrift saves materials), hats may look like gear for sale, Surplus and Abundance are both crates.

## First round: detailed (too busy)

New art for what stands on the Shop's Skills shelves, drawn in the same shaded style as the Hunter's gear. Same 32 x 32 size, same names.

| Picture | Shows |
|---|---|
| `1-shelf` | Each good now and new |
| `2-tiers-and-crew` | The five hammers, the four workers and the foreman |
| `3-phone` `4-wide` | The Smithing shelves on an upright phone (now, new) and on a wide screen |

**The idea**: every good is a thing that could stand on a shelf. No plus signs, stars or arrows floating over it.

| Good | Now | New |
|---|---|---|
| Tools | One hammer in five colours | A smith's hammer; a gold collar from Steel, a lit rune from Duskite |
| Encyclopedia | A scroll | Three volumes |
| Treatise | A book | A tome with a gem and a clasp |
| Thrift | Ore and an arrow | A mended sack with the makings still in it |
| Surplus | Bars and a plus | A crate packed past its rim |
| Abundance | Bars and a star | The horn of plenty |
| Workers, foreman | One face, four shirts | Four people, same colours as in the work scenes; a foreman with a moustache |
| Crew Drills | A stopwatch and a whistle | A drum |
| Outfit, Gloves | Flat shapes | Clothes on a stand; a pair of gloves with the badge |

**To know**
- Upgrades (but the hammer) and crew are shared, so they change in every skill's shop at once. Thrift, Surplus and Abundance no longer
  show ore and bars to a cook or a tailor.
- Hammers, outfit and gloves are Smithing's only. The other skills' would follow in this style.
- The workers in the scenes keep their plain faces (no beard, braid or moustache there).
- Drawn from the game's own styles (`../shop-rework/built.js`), not a game capture; levels and coins are made up.

**Redo**: `python3 make.py`, then `node shot.js`. Art: `art/first`, `art/a`, `art/b`.
