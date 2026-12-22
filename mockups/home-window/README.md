# Home: a map-sized window (mockup)

**Approved and built 2026-12-22** (`HomePanel*.cs`, `home.uss`, `Core/Home/Home.cs`, `Tools/ArtGen/art/house.py`).

Asked 2026-12-22: "a rework for the construction home where the player has a larger window to work with 'the size of the
cartography map' and places furniture with a side window similar to the nodes".

- `1-home.png`: the room fills the panel, as the map does. Rooms are 17 wide as now, but 6 wall rows and 7 floor rows deep
  (today one of each), so pieces can stand in front of one another. Drag to look around, scroll to zoom.
- `2-furnish.png`: click a piece (or Furnish) and the map's side window opens: portrait, level, text, the ribbon button.
  Your furniture is under it. Click or drag a piece into the room: green fits, red doesn't. Pieces can be flipped.
- `3-whole-house.png`: zoomed out, the house is cut open. A locked room shows the door it needs, and builds it from there.
- `4-wallpaper.png`: wallpaper and floors are tabs in the same window.
- `5-phone.png`: upright phones get the window from the bottom, as the map does.
- `play.html`: the working version (open it in a browser): place, drag, flip, take down, build, hang ribbons, decorate.

New next to today's Home: placing on a grid instead of one row, flipping, building from the side window (sped up here),
the cut-open house, and no separate Edit mode. The ribbon board's popup becomes its side window.

To settle if built: old saves keep each piece's column and get a row (wall pieces row 2, floor pieces by the wall); rugs
need art that lies flat (one is drawn here); the shack in ruins needs tall art too (not drawn here). Bank counts and
levels are made up; furniture, levels, materials and texts are the game's.

Render: `python3 gen.py` (art, from the game's own painters and sprites), then `node shot.js 2`.
