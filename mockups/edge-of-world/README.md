# Cartography: the edge of the world (mockup)

Approved 2026-12-21 ("Build it as shown") and built (`WorldEdge.cs`, `MapScene.Edge.cs`; see DECISIONS.md). Built with
XP like a node of its level (wall: Cartography 70, 8s, 64 XP; firmament: Sailing 60, 8s, 60 XP), not the 250 XP shown.

Asked 2026-12-20: a flat-earth joke at the world's edge. An ice wall and the firmament stop the player, who says
something quippy on each try.

- An ice wall rings the whole 60x45 world, just outside it. Fog hides it until you chart near the edge.
- Click it: the drawer treats it like a tile (THE EDGE, LV ?, SURVEYS 0 / ?). SURVEY ANYWAY never charts it.
  First try: the Edge of the World achievement and a Suspiciously Flat Pebble. Every try: XP and a remark.
- The remark is a speech bubble over the pennant ("YOU"), a new line each try, never the same twice in a row.
- The Crack: one gap in the east wall (rows 20-23). Charted sea reaches it, and past it the sea runs into the sky.
  A Captain's ship (Sailing 60) can SAIL INTO IT: first voyage gives a Chip of Firmament, then Sailing XP + a remark.
- Sample remarks: "Tallest wall I've ever seen. The map says: 'ignore this.' I'm going to respect that."
  / "Bowsprit hit the sky. Sky didn't move. Writing that down as 'solid, rude.'" / "Your spyglass bonks off the
  sky. The sky does not apologise." / "Beyond the wall: more wall. Classic." / "A penguin in a uniform asks to see
  your permit."

Render: `python3 gen.py` (rim + sprites, needs Pillow), then `node shot.js 2`.
