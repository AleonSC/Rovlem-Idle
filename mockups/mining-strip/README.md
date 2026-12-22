# Mining's work scene as a "living plot strip" (mockup, awaiting the owner)

Farming's strip (`mockups/farm-strip`) applied to Mining's crew.

- The mine in living light at the sprites' own 2x pixels: flickering, swaying lanterns, timber props, side tunnels, drips
  into puddles, dust, and an ore cart rolling past behind the crew. Lit the same at every hour (it's underground).
- The wall shows the ore you're mining (the game's own `mine_walls.py` art); aurorite and the rift vein glow.
- Five fixed spots, you first. A worker not hired yet is a boarded-off bay with the level that opens the hire, or HIRE.
- A plate under each spot replaces the thin bar at their feet: the ore, the time left, filling with that miner's swing.
- You're drawn at the workers' size (2x; today you're 3x), so all five match.

`1-before-after.png`, `2-ores.png`, `3-phone.png`, `4-crew.gif`. "Today" is laid out from the code, not a game capture.
Not drawn: the pet, the foreman, a temp worker, streaks.
Remake: `python3 make.py`, `node shot.js <frames folder>`, `python3 gif.py <frames folder>`.
