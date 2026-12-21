# Woodcutting backdrop at the combat backdrops' level of detail (mockup)

Instead of toning the combat style loops down (`mockups/style-backdrops-simple`), the owner asked to see a scenery
backdrop brought up to match them. Today's forest as pines only (two layers of pines, light shafts, grass,
mushrooms, fireflies), redrawn as a 4 s loop:

- Light and fog are summed in colour and ordered-dithered onto a forest palette (like the combat loops' ramps).
- Depth in layers: hazy far pines, mid pines with lit edges, ferns at the corners, and a forest
  floor with moss, stones and roots. (No foreground trunks and no round trees: the owner
  didn't want them.)
- Moving: a gust rolls across twice a loop (pine tops, crowns and grass lean as it passes); light shafts breathe with
  dust motes drifting down in them; fog creeps along behind the trees; leaves fall and tumble; fireflies wander and
  blink; a bird crosses the canopy.

`0-current-vs-detailed.png`: today's (top) and this (bottom). `woodcutting.gif`: the loop at 2x.
`woodcutting-closeup.png`: one frame at 3x. Remake: `python3 mockups/woodcutting-detailed/make.py`.

Built in game (2026-12-21) as the "Living light backdrops" setting (`Tools/ArtGen/art/living_backdrops.py`).
