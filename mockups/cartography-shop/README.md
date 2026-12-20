# Cartography: shop upgrades (mockup)

Asked 2026-12-20: "mockup some cartography upgrades in the shop". Not approved yet.

Cartography already has the shared lines (Spyglass tools, Encyclopedia, scouts, Head Surveyor, Explorer gear). This
adds a fourth column on its Skills tab, **MAP ROOM**, with upgrades only Cartography has. Shown at Cartography 42.

- **Surveyor's Chain** (tier box, like Tools): Hemp (Lv 15, 5K), Brass (Lv 35, 40K + 50 Bronze bars), Duskite
  (Lv 65, 250K + 200 Duskite bars). Each: tiles need 5% fewer surveys to chart, stacking (-15%).
- **Signal Flags** (Lv 20, 5 levels, ~8K ×1.6): points of interest need 8% fewer surveys to explore per level.
- **Drafting Table** (Lv 25, 10 levels, 6K ×1.6): +2.5% chance per level that a Map table draw makes two (Surplus).
- **Fixative Ink** (Lv 25, 10 levels, 5K ×1.6): +2% chance per level to keep a draw's materials (Thrift).

Fair XP: XP per survey and per draw is unchanged; nothing charts tiles for coins (rejected 2026-12-19). Fewer surveys a
tile means the map fills faster, like the Explorer's Gloves.

- `cartography-shop-1-skills.png`: the Skills tab, four columns (each scrolls on its own).
- `cartography-shop-2-map-room.png`: the whole Map room column.

Sprites `chain_*`, `signal_flags`, `drafting_table`, `fixative_ink` are mockup placeholders; real ones go through
`Tools/ArtGen`. Prices are first guesses. Render: `node shot.js 2`.
