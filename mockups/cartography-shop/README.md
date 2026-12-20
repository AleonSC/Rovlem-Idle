# Cartography: shop upgrades (mockup)

Asked 2026-12-20: "mockup some cartography upgrades in the shop". Not approved yet.

v2 (owner, same day): the Surveyor's Chain became the Spyglass, and everything goes under UPGRADES (no Map room
column). Shown at Cartography 42.

- **Spyglass** (the Tools line, already in the game): each tier now also makes tiles need 3% fewer surveys to chart,
  stacking (-15% with all five), besides its +10% speed.
- **Signal Flags** (Lv 20, 5 levels, ~8K ×1.6): points of interest need 8% fewer surveys to explore per level.
- **Drafting Table** (Lv 25, 10 levels, 6K ×1.6): +2.5% chance per level that a Map table draw makes two (Surplus).
- **Fixative Ink** (Lv 25, 10 levels, 5K ×1.6): +2% chance per level to keep a draw's materials (Thrift).

Fair XP: XP per survey and per draw is unchanged; nothing charts tiles for coins (rejected 2026-12-19). Fewer surveys a
tile means the map fills faster, like the Explorer's Gloves.

- `cartography-shop-1-skills.png`: the Skills tab (the Upgrades column scrolls on its own).
- `cartography-shop-2-upgrades.png`: the whole Upgrades column.

Sprites `signal_flags`, `drafting_table`, `fixative_ink` are mockup placeholders; real ones go through
`Tools/ArtGen`. Prices are first guesses. Render: `node shot.js 2`.
