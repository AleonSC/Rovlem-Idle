# Cartography: expanded map, banner restyle (mockup)

Approved 2026-12-16 (see DECISIONS.md), built in `MapScene.cs` / `MapScene.Info.cs`. The expanded map card (`MapScene`) moved to the banner kit:
- One gold-edged banner card; the fold box (chevron up) top right replaces the "Collapse map" button.
- The map's hint is a dark ◆ strip across the top of the map (it used to overlap the side panel's title).
- Auto explore is a compact `.seg` (Off / On) on the map, bottom left.
- Side panel: status as a gold tag + tile, `h1` name, description, the node as a framed portrait with its LV tag,
  an ActionTimer and a surveys count bar.
- The main action ("Survey here" / "Survey faster" / "Explore" / "Patrol") is a big gold ribbon across the panel
  (about 520 x 50 px, was a 90 x 24 px button).
- A PROGRESS section title with three bars (terrain tiles, all land, points of interest), then the legend.

`map-1-in-reach.png`, `map-2-surveying.png`, `map-3-poi.png`. Render: `node shot.js 2`.
