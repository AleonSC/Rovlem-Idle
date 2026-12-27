# The action queue as a living strip (mockup)

**Built** with "slide across" (`QueueStrip.cs`, `QueueBackdrop.cs`; see DECISIONS.md, 2026-12-27). The running step's card on the Queue page gets the skill pages' animation strip, and the page takes the step's backdrop.

- **The strip** shows you at the running step's own place (the game's scenes, 3x).
- **When the queue pops** you put the tool away, walk off the right edge and into the next place, then start work there. About 6 seconds.
  The next step has already started: the card and list change at once, the walk is only for show.
- **Two ways to change scene**, switched at the top of the page: **slide across** (both places side by side for a moment) or **fade to black**.
- **The page's backdrop** fades to the step's own (tree, fishing water, combat area), else its skill's, at the skill pages' strength.
- Reduced motion: no walk, the scene just changes.

`index.html` moves (serve the repo's root: `python3 -m http.server`, then /mockups/queue-scene/). `1` to `6` each place, `7-phone.png`,
`8-moving.gif` one change. An HTML layout with the game's art, not a game capture; amounts and times are made up, and the last step goes
back to the end of the line so it never stops. Not drawn: hired workers, pets, worn gear, day and night.
Remake: `node shot.js <frames folder>`, `python3 gif.py <frames folder>`.
