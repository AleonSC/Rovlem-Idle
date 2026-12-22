# Daily tasks in living light (mockup)

A backdrop for the Daily tasks page: the adventurers' guild hall. The task cards hang on the guild's notice board. Lit
per pixel by its own window, lanterns and candles, one 4 s loop per look (night, dawn, day, dusk). 480x270, shown at 2x.

- `0-day-dusk-night-dawn.png`: the four looks (2x), without the page over them.
- `daily-<look>.gif`: the loops (1x).

What moves: the grandfather clock's pendulum swings and its hands show the look's hour; sand runs through the hourglass;
a quill writes in the ledger by itself; pinned notices stir; the lanterns sway and the candles flicker; the guild cat
sleeps, breathing and flicking its tail; coins glint; dust drifts in the window's light; a moth circles a lantern at
dusk and night.

Run: `python3 mockups/daily-living/make.py` (add `frame` for the still sheet only)
