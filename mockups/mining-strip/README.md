# Mining's work scene as a "living plot strip" (approved and built)

Farming's strip (`mockups/farm-strip`) applied to Mining's crew.

- The mine in living light at the sprites' own 2x pixels: flickering, swaying lanterns, timber props, side tunnels, drips
  into puddles, dust, and an ore cart rolling past behind the crew. Lit the same at every hour (it's underground).
- The wall shows the ore you're mining (the game's own `mine_walls.py` art); aurorite and the rift vein glow.
- You and whoever is hired spread evenly, as today; nothing marks unhired workers (the owner's call: no boarded-off spots).
- A plate under each miner replaces the thin bar at their feet: the ore, the time left, filling with that miner's swing.
- You're drawn at the workers' size (2x; today you're 3x), so the crew matches.

`1-before-after.png`, `2-ores.png`, `3-phone.png`, `4-crew.gif`. "Today" is laid out from the code, not a game capture.
`5-built.png`: the built art (`art/mine_strip.py`), laid out with `WorkScene.PlaceMiners`' own numbers; not a game capture.
Not drawn in 1-4: the pet, the foreman, a temp worker, streaks.
Remake: `python3 make.py`, `node shot.js <frames folder>`, `python3 gif.py <frames folder>`.
`6-closer.png`: the built art zoomed in like the other strips, as the owner then asked (`python3 mockups/mining-strip/closer.py` from the root).
