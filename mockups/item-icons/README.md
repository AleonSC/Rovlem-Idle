# Item icons in the new look (mockup, 2026-12-24)

The owner asked for every item icon in the icon standard (`CONTENT_RULES.md` "Item and gear icons"), a group at a time.

**Group 1, weapons and armour (219 icons): waiting for the owner's word.**

| Picture | Shows (now above, new below) |
|---|---|
| `1-plate` | The ten metals: sword, shield, helmet, body, legs |
| `2-leather-and-robes` | The ten hides and the ten cloths |
| `3-bows-staves-arrows` | Every wood and horn; every arrow |
| `4-rare-and-stealth` | Rare drops, Hunter's gear, stealth gear, training gear |
| `5-small` | All of them at 64 px, as in a bank slot |

- Every tier keeps its own shape and colour, close to what you see worn. A plate set from Steel up shares one sign (Titanium: teal bands).
- Bodies and legs fill the frame now; boots and gloves show one, not a pair; an arrow is one arrow, not a bundle.
- The halo round the top tiers is gone: at a glance it read as noise.
- Also drawn, not on the sheets: the unstrung bows and the staves without their stones.
- The gear on your character isn't touched.

**Next groups**: bars, ores, logs and building materials; food, fish and farm goods; potions, incense, glyphs and relics; jewellery, totems and
Hunter's and Thieving's finds; furniture.

**Redo**: `python3 make.py`. Drawn in `weapons.py`, `plate.py` and `cloth.py`, colours in `gear_kit.py`; they move to `Tools/ArtGen/art/` when approved.
