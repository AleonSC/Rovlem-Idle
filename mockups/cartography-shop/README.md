# Cartography: shop upgrades (mockup)

Asked 2026-12-20: "mockup some cartography upgrades in the shop". v3 approved and built the same day (see DECISIONS.md):
the Spyglass box got no NEW tag (like the outfit and gloves).

v2 (owner, same day): the Surveyor's Chain became the Spyglass, and everything goes under UPGRADES (no Map room
column). v3: the Spyglass is gear, worn in the weapon slot of the Cartography gear set, and moves to the GEAR column.
Shown at Cartography 42.

- **Spyglass** (GEAR; replaces Cartography's Tools line): five tiers, bought into the bank like the outfit and worn in
  the Cartography gear set's weapon slot. Only the worn one counts (no stacking), so each tier holds the full bonus:
  Bronze +10% speed / 3% fewer surveys to chart a tile, Iron +20% / 6%, Steel +30% / 9%, Duskite +40% / 12%,
  Starsteel +50% / 15%. Same prices and bars as today's tools. The tier strip ticks the bought ones and tags the
  worn one WORN.
- **Signal Flags** (Lv 20, 5 levels, ~8K ×1.6): points of interest need 8% fewer surveys to explore per level.
- **Drafting Table** (Lv 25, 10 levels, 6K ×1.6): +2.5% chance per level that a Map table draw makes two (Surplus).
- **Fixative Ink** (Lv 25, 10 levels, 5K ×1.6): +2% chance per level to keep a draw's materials (Thrift).

Fair XP: XP per survey and per draw is unchanged; nothing charts tiles for coins (rejected 2026-12-19). Fewer surveys a
tile means the map fills faster, like the Explorer's Gloves.

- `cartography-shop-1-skills.png`: the Skills tab (each column scrolls on its own).
- `cartography-shop-2-upgrades.png`, `cartography-shop-3-gear.png`: those two columns whole.

Sprites `signal_flags`, `drafting_table`, `fixative_ink` are mockup placeholders; real ones go through
`Tools/ArtGen`. Prices are first guesses. Render: `node shot.js 2`.
