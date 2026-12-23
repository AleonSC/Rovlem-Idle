# Mining backdrop in the "living light" style (mockup)

Follows `mockups/woodcutting-detailed`, `foraging-detailed` and `fishing-detailed` (built as the Living light
backdrops setting). Same mine tunnel (rock, ore veins, three lanterns on hooks, rails), lit and moving as a 4 s loop:

- Light: each lantern throws its own warm pool over the rock, flickering on its own beat and swaying on its hook; the
  rock is lit per pixel and dithered per channel, so the ore keeps its colour. Timber props and a roof beam frame it.
- Moving: ore glints where the light catches it, smoke curls from the lanterns, dust drifts in the lamplight, water
  drips from the roof into a rippling puddle, haze drifts along the floor.
- The ore cart still rolls past as today (BackdropFx "cart"; not in these GIFs).

`0-current-vs-detailed.png`: today's (top) and this (bottom). `mining.gif`, `mining-portrait.gif`: the loops at 2x.
`preview.html`: both playing. `mining-closeup.png`: one frame at 3x. Remake: `python3 mockups/mining-detailed/make.py`.

Built in game (2026-12-21) as part of the "Living light backdrops" setting; replaced on 2026-12-22 by `mockups/mining-cavern`.
