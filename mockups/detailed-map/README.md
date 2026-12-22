# Cartography: a more detailed map (mockup)

Asked 2026-12-22: "a more detailed version of the current cartography map". Approved and built the
same day (`Tools/ArtGen/art/worldland.py`, `MapScene`; see DECISIONS.md).

- Same 60x45 grid, tiles, levels and clicks; only the picture changes. `gen.py` reads the grid from `Cartography.cs`
  and paints it at 32 px a tile (today: 10), 1920x1440. A tile's centre is always its own terrain; edges are rounder.
- Real mountains, hills, forests, crop fields, marsh pools, cliffs, surf, a river that reaches the sea, roads, a town
  with a square and jetties.
- Every point of interest is drawn as its own place. An open one has a small gold sign in the tile's corner (today a sign
  covers the tile); an explored one has no sign, just the place. No pennant over a picked site, so it stays visible.
- Fixes a glitch in today's picture: the crater bowl is drawn once, at the average spot of all three craters, so it
  smears across the northern land.

Settled when building (both done; places are `Art/Sites/<poi id>`):
- Sites are painted into this one picture, so uncharted ones show faintly through the tint. In the game they should be
  separate sprites that appear once their tile is charted.
- `MapScene.TilePx` (10) also sizes the rim, fog and overlays: keep it and stretch the picture to fit. Zoomed out, the
  picture is shrunk, so it needs mipmaps or it will shimmer. The rim (ice wall, sky) stays at 10 px a tile here.

Render: `python3 gen.py` (about 15s, needs Pillow and numpy), then `node shot.js 2`.
