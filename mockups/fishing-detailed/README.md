# Fishing backdrop in the "living light" style (mockup)

Follows `mockups/woodcutting-detailed` and `foraging-detailed` (built as the Living light backdrops setting). Fishing's
backdrop is the open water you see while you aren't fishing (`art/underwater.py` "empty"), so this is that water,
lit and moving as one 4 s loop:

- Light: the surface ripples and glints; sun shafts slant down, sway and breathe; a caustic net plays over the bed and
  through the upper water. Dithered onto a water palette.
- Moving: bubbles rise from the bed, marine snow drifts down, a far shoal mills round in the haze, seagrass sways,
  silt stirs at the rocks.

Each spot's own water (coast, lake, river, deep) still fades in with its fish while you fish, as today.

`0-current-vs-detailed.png`: today's (top) and this (bottom). `fishing.gif`: the loop at 2x. `fishing-portrait.gif`:
the tall version. `fishing-closeup.png`: one frame at 3x. Remake: `python3 mockups/fishing-detailed/make.py`.

Built in game (2026-12-21) as part of the "Living light backdrops" setting (`Tools/ArtGen/art/living_backdrops.py`).
