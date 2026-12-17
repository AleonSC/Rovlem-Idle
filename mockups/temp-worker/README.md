# Temp worker (rented worker before Master)

Approved and built (`Game.TempWorker.cs`, `TempWorkerWindow.cs`). Answers "workers come too late": in the balance run an all-rounder reaches no Master rank
(level 60) in 60 hours, so they never see a worker. A temp worker is a worker you rent by the hour from
Practitioner (40) until you hire your first worker for good.

Proposed rules: +1x items like a hired worker (no XP), 15 coins x skill level an hour (675 at 45, 900 at 60), 8 h max,
runs down only while you train the skill (offline too). It uses the Overtime button and window (one crew window): the
window is "Temp Worker" with no hired worker and becomes Overtime once you hire one, which replaces the temp worker
and refunds any time left.

- `temp-worker-1-button.png`: the crew button now shows from Practitioner (marked in red).
- `temp-worker-2-scene-booked.png`: booked: the temp worker works a second lane, time left beside the button.
- `temp-worker-3-window-booked.png`: the Temp Worker window, booked (time left, crew speed, Fill to 8h, +1H).
- `temp-worker-4-window-off.png`: nothing booked; the lock line says workers for good come at Master (60).
- `temp-worker-5-master.png`: at Master: a note points to the Shop's worker, which replaces the temp worker.

Render: `node shot.js 2` (HTML in `index.html` + `temp.js`).
