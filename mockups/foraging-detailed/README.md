# Foraging backdrop at the combat backdrops' level of detail (mockup)

Follows `mockups/woodcutting-detailed`: a scenery backdrop brought up to the combat style loops rather than toning
those down. Same forager's tent as today (art/forage_tent.py: canvas walls, the back flap open on the dusk, herbs
drying on the ridge rope, a lantern, baskets heaped with the skill's finds), as a 4 s loop:

- Light: the lantern's warm pool fades across the canvas in dithered steps and flickers, with a glow in the air round
  it; the dusk spills a cool light through the flap onto the mat; a breeze ripples slowly across the canvas.
- The lantern swings a little on its cord, its flame flickers, and a moth circles it.
- The herb bundles sway on the rope, each on its own swing.
- Outside the flap: the dusk sky in dithered bands, clouds drifting, the first stars, far trees, grass swaying and
  fireflies.
- Dust drifts in the lantern light; the glowcaps and starblooms in the baskets pulse.

`0-current-vs-detailed.png`: today's (top) and this (bottom). `foraging.gif`: the loop at 2x.
`foraging-closeup.png`: one frame at 3x. Remake: `python3 mockups/foraging-detailed/make.py`.

Built in game (2026-12-21) as the "Living light backdrops" setting (`Tools/ArtGen/art/living_backdrops.py`).
