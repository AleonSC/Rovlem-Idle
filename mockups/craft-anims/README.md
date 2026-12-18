# Crafting, Fletching, Inscription, Herblore: animation rework (mockup)

Approved 2026-12-18 and built (`Tools/ArtGen/art/craft_poses.py`). Before: only the hand twitches, the tool never touches the work, and the worker is drawn behind the
station. In each GIF: current on the left, proposed on the right.

- **Crafting** (`carve.gif`): knife strokes along the piece on the bench, a curl of wood peeling off each stroke and
  shavings piling up, then a raised knife and a firm cut on completion.
- **Fletching** (`fletch.gif`): the stave held upright and shaved from top to bottom, a feather picked off the bench
  and pressed on (a glint), then the arrow lifted to the eye to sight along it.
- **Inscription** (`inscribe.gif`): the quill dipped in the ink pot (moved to the near end of the desk so it can reach),
  written across the tablet with the stroke staying on it, then a flourish as the glyph lights up.
- **Herblore** (`brew.gif`): the paddle stirs inside the cauldron with a swirl on the brew, the other hand drops a herb
  in, and the brew splashes.
- All four: the body dips on each stroke, and the worker stands in front of the station (adds these verbs to
  `WorkScene.WorkerInFront`). Same 7 frames as every other verb, so the timing code doesn't change.

`storyboard.png`: the current row above the proposed row for each skill.
Render: `python3 mockups/craft-anims/proposed.py` (uses Tools/ArtGen).
