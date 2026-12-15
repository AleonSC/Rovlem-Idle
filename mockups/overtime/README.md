# Overtime in the skill panel

Proposal, awaiting owner review. Overtime moves from (or is mirrored outside) the Shop into a strip under the skill's
work scene, a sibling of the foreman bar. Numbers are today's rules (+50% per hired worker, 1 h shifts, 8 h cap,
3% of the workers' hire cost per shift).

- `overtime-1-off.png`: not booked. `+1H` ribbon (main action) and a `Max 8h` helper; shows crew speed with overtime.
- `overtime-2-running.png`: booked. Gold edge on the strip and scene, ◆ OVERTIME ◆ tag on the scene, draining 8-segment
  bar, faster card timers, `Fill to 8h` helper, hover card with the speed breakdown.
- `overtime-3-full.png`: 8 h booked, button disabled ("Booked full").
- `overtime-4-no-workers.png`: no hired workers yet: dimmed, locked button, points to the Shop.

Render: `node shot.js 2` (HTML in `index.html` + `overtime.js`).
