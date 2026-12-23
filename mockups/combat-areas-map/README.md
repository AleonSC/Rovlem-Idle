# Cartography: combat areas on the map (mockup)

Asked 2026-12-23: the map should "only visually match the combat area progression for base combat". **Built with the trail (option A)**: `Tools/ArtGen/art/worldareas.py` and `MapScene.Areas.cs`.

- Every combat area gets a place on the world map, in combat's order and further out as it gets harder. Looks only: no fight
  buttons, no locks, and no change to tiles, levels, surveys or how areas open (kills).
- Land that already had the name or feel is reused: Troll Hills, Hollow Marsh (its far west end), Kingswood for the Forest Road,
  beside the Barrow Mound for the Old Barrow. Frostreach, Drake's Spire and the Astral Rift go on the northern continent.
- A name shows on an area once it is open in Combat. Trail (option A): a line of dots to each open area, white over water.
- `gen.py` paints with the game's own map painter (`Tools/ArtGen/art/worldland.py`); the clearings move some trees nearby.

Render: `python3 gen.py` (about 12s, needs Pillow and numpy), then `node shot.js 2`. The page borrows `../detailed-map`.
