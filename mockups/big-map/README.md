# Cartography: the big map (mockup)

Approved 2026-12-20 and built (`MapScene.View.cs`, `Cartography.cs`; see DECISIONS.md). Built without region names
(outer land uses the existing terrains); a landfall happens when charted sea first reaches an island, not by chance.

Asked 2026-12-20: one bigger world map the player scrolls and zooms, instead of regions joined at the edges.
Sailing explores the sea from its Skipper rank (option 1 + 2: sea charting and landfalls).

- The world is 60x45 tiles; today's 20x15 map ("Homeland") sits in the middle, unchanged. `gen.py` paints
  `big_world.png` with the game's own map painter (`Tools/ArtGen/art/worldmap.py`), from a made-up grid around it.
- Drag to move, scroll or pinch to zoom; a map button centres on town; a minimap (bottom right) shows the view.
- Fog covers what you haven't reached; charting a tile lifts it nearby. No borders: new areas are added into the fog.
  Past Homeland, a tile's level climbs with its distance from it.
- Sea: from Sailing's Skipper rank, sea next to charted land or water gets a blue edge; clicking it offers
  "Chart the Waters" (a Sailing action). A skiff works the near waters; the deep sea needs a Captain's ship.
- Charting sea can find a landfall: an island comes out of the fog, its tiles ready for Cartography.
- The header's land count shows "?" (the world's size stays a mystery); a Sea count joins it.

Render: `python3 gen.py` (world image, needs Pillow), then `node shot.js 2`.
