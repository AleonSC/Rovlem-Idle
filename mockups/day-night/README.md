# Day/night cycle on the woodcutting work scene (approved and built: `DayNight.cs`)

Real art (`bg_woodcutting`, `tree_normal_idle`, `player_chop`), no new sprites:
- The backdrop's 10 colours are swapped per time of day (night, dawn, day, dusk), blended between key hours.
- Sky and land are split so a sun and a crescent moon can rise and set behind the treeline on an arc.
- Night: twinkling stars and fireflies. Worker and tree get a light tint (blue at night, warm at dawn/dusk).
- Cosmetic only. Settings > Effects > Day and night: Real clock, Game cycle (1 day = 24 min) or Off.

- `day-night-phases.png`: dawn 07:00, day 12:00, dusk 18:30, night 23:30.
- `day-night-cycle.gif`: a full day.
- `index.html`: live, with a time slider and speed (incl. "real clock").

Render: `node shot.js`.
