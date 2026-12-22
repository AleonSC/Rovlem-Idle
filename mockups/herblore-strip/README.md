# Herblore: a living strip (approved and built: `art/brew_strip.py`, `art/brew_poses.py`, `WorkScene.cs`)

Herblore's animation bar in the look of the farm, forest, mine, thieving and barn strips. Before, it was one still cellar wall
for all 14 potions, with a small cauldron.

- **Six brewing places**, each following the time of day:

| Place | Potions | What moves |
|---|---|---|
| Hedge witch's cottage | Nettle Draught, Berry Brawn | drying herbs, bees, butterflies, the cat's tail |
| Charcoal burners' clearing | Ashen Draught | smoking kilns, glowing vents, sparks |
| Deep wood | Barkskin Tonic, Mushroom Might, Glowcap Fury | glowcaps, spores |
| Physic garden | Sage Focus, Mint Mending, Thyme Haste, Lavender Focus | the fountain, herb beds, a glint over the glasshouse |
| Sun terraces | Sunfruit Vigor, Starfruit Swiftness | copper stills, the sea, gulls |
| Moon circle | Moonleaf Fortune, Starbloom Elixir | runes lighting stone after stone, starblooms |

- **A brew:** the recipe's real herbs go in with a splash, the paddle stirs while the brew turns from murk to the potion's
  colour (stars, embers, leaves or bubbles rise off it), then a flask is dipped, held up and set on the rack.
  **Five fill the rack**, it sparkles, and a new one starts.
- You at 3x with no plate, workers at 2x with one. On a phone, workers have no rack.
- Look only: no times, xp or recipes change. The page's own backdrop (the cellar) stays.

`1-before-after.png`, `2-every-place.png`, `3-full-crew.png`, `4-phone.png`, `5-every-potion.png` (each potion, herb to
rack), `6-moving.gif` (sped up). "Today" is laid out from the game's art, not a game capture. Remake from the repo's root:
`python3 mockups/herblore-strip/make.py` (`places.py` draws the places).
Built with one change: hired workers go without a rack wherever the lanes don't all fit with one, not only on phones. `7-built.png` is the built art at WorkScene's numbers (`built.py`).
