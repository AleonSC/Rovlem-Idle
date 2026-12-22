# Farming's plot strip redrawn (mockup, approved and built 2026-12-22)

The strip above "Your plots" (`FarmScene`): flat backdrop at a different pixel size from the plots, mostly empty with one plot.

- Backdrop in living light at the plots' own 2x pixels: windmill, barn, wheat, fence, grass and a path; dawn, day, dusk, night.
- Five fixed spots. Plots not open yet are staked-out long grass with a lock and their level.
- A plate under each plot replaces the floating "+": PLANT, time left (fills as it grows), or a gold HARVEST. Ripe plots glow and sparkle.
- Phones: all five fit side by side; you and the farmhands stand behind the plots.

`1-before-after.png`, `2-all-five.png`, `3-phone.png`, `4-harvest-all.gif`. "Today" is laid out from the code, not a game capture.
Built in `FarmScene.cs`, `FarmStripSky.cs` and `Tools/ArtGen/art/farm_strip.py`; in game the sun, moon and clouds move.
`5-built.png`: the built art laid out at the game's positions (not a game capture).
Remake: `python3 make.py`, `node shot.js <frames folder>`, `python3 gif.py <frames folder>`.
