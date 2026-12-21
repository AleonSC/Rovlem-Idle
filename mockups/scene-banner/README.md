# Work-scene banner and x2 tag in the banner kit (mockup, approved and built)

The pet / achievement / proficiency banner across the top of a skill's work scene (`WorkScene.Banner`, `.scene-banner`
in skills.uss) and the "x2" on a doubled loot pop-up (`SceneKit`, `.scene-popup-x2`) still have the old rounded look.

Approved 2026-12-21 (see DECISIONS.md), built in `WorkScene.ShowBanner` and `SceneKit` (`.scene-banner`, `.scene-popup-x2`).

- `scene-banner.png`: before (left) and after (right) for each banner, and the loot pop-up.
- After: `Banner.Card` (square, tone edge, inner line), icon in a `Banner.Frame`, heading as small caps between ◆ gems,
  the name on a small wooden plank, a proficiency milestone's gain as a short line under it; tones kept (gold, pet
  pink, steel). The x2 becomes a square gold tag ("X2").

Render: `node shot.js 2`.
