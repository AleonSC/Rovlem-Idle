# Portrait skill backdrops: mockup (approved, in the game)

In portrait the node area is tall and narrow, so the wide 432x150 backdrops (`cover`) crop to a ~90 px middle
sliver zoomed ~4x. Proposal: a second, simple **144x256** scene per skill (Art/BackdropsPortrait/<skill id>), used
only while `.portrait` is on; landscape keeps the current scenes. Flat gradient, 2-3 silhouette layers, one motif low
in the frame, same `finish()` pass (edge feather, darker rim).

- `1-all-portrait.png`: all 20 skills, full strength.
- `2-before-after.png`: phone node area as the game shows it (20% opacity, frosted cards).
- `3-before-after-full.png`: the same four at full strength, easier to judge shapes.

Not yet decided: BackdropFx/day-night/tree and node scenes (Woodcutting trees, Fishing water, Devotion patrons) would
fall back to the simple scene in portrait unless they get tall versions too.

Render: `python3 mockups/portrait-backdrops/make.py`.
