# Overtime in the skill panel (v2: discreet)

Approved and built (`OvertimeWindow.cs`); the button is hidden while the skill has no hired worker. v1 (a full strip under the work scene) was too loud; owner asked for "a worker icon
at the bottom left of the animation bar that opens a window". Numbers are today's rules (+50% per hired worker,
1 h shifts, 8 h cap, 3% of the workers' hire cost per shift).

- `overtime-1-button.png`: the worker button in the scene's bottom-left corner, not booked (marked in red).
- `overtime-2-button-running.png`: booked: gold-edged button with a clock pip and a time-left tag beside it.
- `overtime-3-window-running.png`: the Overtime window (Popup): time left on an 8 h bar, crew speed, Fill to 8h, +1H.
- `overtime-4-window-off.png`: the window when nothing is booked.

Render: `node shot.js 2` (HTML in `index.html` + `overtime.js`).
