# Arcana as living strips (approved and built: `art/arcana_strip.py`, `art/arcana_poses.py`, `WorkScene.cs`)

Arcana's animation bar in the style of the farm, forest, mine, thieving and barn scenes. Before, all 11 spells shared one still
violet wall, a small rune circle and one wand wave.

| Spell | Place | Five casts finish |
|---|---|---|
| Hydrate Plots | water gardens: aqueduct, falls, water wheels | a rain cloud turns a parched bed into sunflowers |
| Kindle the Forge | fire mountain: lava, furnace towers | cold coals become a roaring, violet-hearted fire |
| Quicken Roots | elder grove: giant trees, glowing sap, lanterns | glowing roots spread, a sprout becomes a fruit tree |
| Fair Winds | windy cape: windmills, ships, kites | a boat's sail rises and fills |
| Scrying | observatory above the clouds, rune stones, orrery | fog clears from an orb until the spot is marked |
| Alchemy (6 recipes) | open laboratory: stills, books, floating candles | a crate fills with what you make |

- **The cast:** the glyph the spell costs floats over your back hand and crumbles into light that streams to the wand; it lands with a burst.
- **Alchemy:** as many pieces as the recipe takes circle the plinth, faster and closer, then a pillar of light turns them.
- Places follow the time of day; fire, runes and spells keep their glow at night.
- You at 3x with no plate, hired workers at 2x with one, as the other strips. On a phone a crew overlaps, as there.
- Look only: no times, xp or costs change.

`1-before-after.png`, `2-every-place.png`, `3-full-crew.png`, `4-phone.png`, `5-a-job.png` (start to finish, and the six recipes),
`6-moving.gif` (sped up: a whole job in 8 seconds). "Today" is laid out from the game's art, not a game capture. Remake from the
repo's root: `python3 mockups/arcana-strip/make.py` (`places.py` draws the places).
Built with small changes: workers have the floating hands, the six recipes share one laboratory (the flasks don't change colour), and at night what's
worked is dimmed half as much as the caster, not left at full glow. `7-built.png` is the built art at WorkScene's numbers (`built.py`).
