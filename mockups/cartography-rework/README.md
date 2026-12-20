# Cartography: map-first rework (mockup)

Approved 2026-12-20 and built (`MapScene*.cs`, see DECISIONS.md). Built without the zoom buttons; the tile queue
(asked afterwards) is not in the mockup.

Asked 2026-12-20: the map is the centrepiece and opens maximized; no node section headers (Home Lands, Wild Lands,
Map table); a tile's node shows on the right when you click it; the Map table is a button that opens a window.

- The big skill header becomes a slim strip: level, XP, proficiency, the two progress bars (all land, points of
  interest) as chips, and a MAP TABLE button (treasure map art, "LV 25" tag until unlocked).
- The map fills the panel (sea colour around it), with zoom +/−, the hint strip, Auto explore and the legend on top.
- Click a tile: a drawer slides in on the right (close at its top right) and the map slides left. It shows the
  status tag, the node portrait with its LV tag, name, terrain, description, ActionTimer, surveys/explore count,
  reward (points of interest) or what charting opens (locked tiles), and the big ribbon action at the bottom.
- MAP TABLE opens a window (`Banner.Head` plank + close): Treasure Map, Scouting Report, Sea Chart as cards with
  inputs, outputs and DRAW / STOP; locked ones show their level.

Render: `node shot.js 2`.
