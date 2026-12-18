# Fishing, Sailing, Cooking, Devotion: animation rework (mockup)

Approved 2026-12-18 and built (`Tools/ArtGen/art/stiff_poses.py`). Before: the arm and tool move a little while the rest stays fixed (a rigid fishing line, a rope that
never moves through the hands, a pan that barely shifts, a tiny censer swing). In each GIF: current on the left,
proposed on the right.

- **Fishing** (`fish.gif`): the rod is held low with the line sagging to the float. A nibble dips the tip, the bite
  bends the rod and pulls the line taut, then the yank: rod up and bent, the line on the leaping catch, then slack.
- **Sailing, crew jobs** (`sail.gif`): hand over hand up the halyard. The rope runs from the block through both hands
  to a coil at the feet that grows. A heave on completion, then the rope is tied off low.
- **Cooking** (`cook.gif`): the pan sits on the front plate and slides back and forth, sizzling. It's lifted, the food
  flips up out of it as the plate flares, and it's caught.
- **Devotion, pyres** (`pray.gif`): the censer swings on its chain in widening arcs with a trail of smoke, then one big
  swing over the pyre as it flares, and a bow. The worker is drawn in front of the pyre.
- All four: the body dips with each stroke. Same 7 frames as every other verb.

Not included: Smelting (its tongs and crucible were approved today) and the Skipper/Captain voyages (their own boat clips).
`storyboard.png`: the current row above the proposed row. Poses: `Tools/ArtGen/art/stiff_poses.py`.
Render: `python3 mockups/stiff-anims/proposed.py` (uses Tools/ArtGen).
