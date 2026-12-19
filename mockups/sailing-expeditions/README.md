# Sailing Expeditions (mockup)

Mockup only (nothing in the game changes yet). A coin sink for Sailing, opened by Cartography.

- **Unlock**: be a Skipper (Sailing 40) and explore a new Cartography point of interest, the Harbourmaster's Office
  (Cartography 30). Sailing gets an Expeditions tab (`3-locked.png` before that).
- **The sea chart** (`1-expeditions.png`): the world map in a wider sea, with regions to fund. Each needs a Cartography
  level (30 Saltmarsh Shallows, 40 Southern Isles, 50 Tower Isle Waters, 60 Frostbound Reach, 70 Sunken Kingdom,
  80 Ember Archipelago, 95 past the Edge). Higher regions cost more and sail longer (2h / 5K up to 24h / 4M).
- **Fund it**: pick provisions: Lean (half cost, half haul), Standard, Lavish (2.5x cost, 2x haul, 2x rare chance).
  The ship sails on its own, offline too (timed by `Game.Tick`, like farm plots). Berths: 1 as Skipper, 2 as Captain.
- **Rewards**: the region's materials, sea charts, treasure maps, gems, and region-only finds (curios for the collection
  log, a sail dye or figurehead for your ship in the sailing scene). No XP (it's bought: Fair XP). The haul sells for
  about 70% of what it cost, so it's a sink; the finds are the reason to go.
- **Charted %**: each trip charts 3-6% of the region. New finds open at 25%, 50% and 100% (silhouettes until then).
- **Ship's log** (`2-ships-log.png`): when the ship is back, a report like Welcome back: day-by-day log lines (a wreck
  for an extra crate, charting progress, a new find), the haul, the region's charted bar; "Collect & send again".

Region names, prices and finds are first guesses. The curio sprites are stand-ins (new art would be drawn).
Render: `python3 make_chart.py` (the chart background), then `node shot.js 2`.
