# Item icons in the new look (2026-12-24)

The owner asked for every item icon in the icon standard (`CONTENT_RULES.md` "Item and gear icons"), a group at a time, a sheet of each first.

| Group | Pictures (now above, new below) | State |
|---|---|---|
| 1. Weapons and armour (219) | `1-plate`, `2-leather-and-robes`, `3-bows-staves-arrows`, `4-rare-and-stealth`, `5-small` | In the game (`Tools/ArtGen/art/item_icons/`) |
| 2. Wood, ore, bars, gems, hides, cloth, Hunter's finds (89) | `6-wood-ore-bars`, `7-hides-gems-rest`, `8-small` | Mockup: waiting for the owner's word |
| New sets that came in with the merge of 12-24: Snakeskin, Pigskin, Shadowhide, nine robes (36), and their hides and fabrics (13) | | To draw; they keep the look they came with |
| 3. Food, fish and farm goods | | To draw |
| 4. Potions, incense, glyphs and relics | | To draw |
| 5. Jewellery, totems, Hunter's and Thieving's finds | | To draw |
| 6. Furniture and the rest | | To draw |

**Group 2, to know**
- Logs show their tree: an oak leaf, willow leaves, a maple leaf, yew berries, iron bands, a glowing vein.
- Each ore has its own shape in the rock (nuggets, bands, a vein, crystals), not one rock in eleven colours.
- Bars carry the sign of the plate set they make: Steel's cross, Duskite's gem, Starforged's sun. Copper, iron, silver and gold are plain.
- Each gem has a cut of its own; the rings and amulets of group 5 will use the same cuts.
- Hides match the leather armour made of them.
- Drawn before the leather and robe tiers changed: the Tanned Hide is a Fox Pelt now, and Bog Hide has a new colour.

**Redo**: `python3 make.py` (group 2; the icons are in `materials.py`).
