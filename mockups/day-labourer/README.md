# Day labourer (rented worker before Master)

Proposal, not approved. Answers "workers come too late": in the balance run an all-rounder reaches no Master rank
(level 60) in 60 hours, so they never see a worker. A day labourer is a worker you rent by the hour from
Practitioner (40) until you hire your first worker for good.

Proposed rules: +1x items like a hired worker (no XP), 15 coins x skill level an hour (675 at 45, 900 at 60), 8 h max,
runs down only while you train the skill (offline too). It uses the Overtime button and window (one crew window): the
window is "Day Labourer" with no hired worker and becomes Overtime once you hire one, which replaces the labourer
and refunds any time left.

- `labourer-1-button.png`: the crew button now shows from Practitioner (marked in red).
- `labourer-2-scene-booked.png`: booked: the labourer works a second lane, time left beside the button.
- `labourer-3-window-booked.png`: the Day Labourer window, booked (time left, crew speed, Fill to 8h, +1H).
- `labourer-4-window-off.png`: nothing booked; the lock line says workers for good come at Master (60).
- `labourer-5-master.png`: at Master: a note points to the Shop's worker, which replaces the labourer.

Render: `node shot.js 2` (HTML in `index.html` + `labourer.js`).
