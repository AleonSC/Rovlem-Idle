# Daily tasks: the notice board with Living light off (mockup, waiting for the owner)

Player-facing / character-facing rule (DECISIONS.md, 2026-12-23): the daily board is something your character stands in front of, but with
Living light off (the default) the page is three plain cards. Here the board is always there.

| Picture | Shows |
|---|---|
| `0-today-vs-board` | The page with Living light off, before and after |
| `1-board` | The whole screen |
| `2-ready-and-done` | A task ready to claim; all three done |
| `3-phone` | An upright phone: today, new, one ready, all done |

**Changes**
- A framed cork board with brass corners; the title plank and the timer are on it.
- The tasks are the same pinned papers as with Living light on: the pay shows until a task is ready, then the gold ribbon, then the DONE stamp.
- The bonus is the wooden plank with a wax seal per task claimed.
- Old notices fill the corners (on tall phones, a row under the bonus). They're only decoration.

**Stays**: the tasks, the pay, the timer, and the page with Living light on. That setting adds the guild hall round the board, its light and movement.

**To know**
- Laid out in a browser with the game's own styles, not a game capture. Tasks and amounts are made up.
- The board is in pieces (tiling cork, a sliced frame), so it fits any page. Narrow windows stack the papers.
- It would also show while a bought background is worn, as that turns the guild hall off.

**Redo**: `python3 make.py` (art), `node shot.js` (pictures), `node shot.js check` (nine screen sizes, every state, long names: anything cut off).
It uses `../slayer/built.js` to read the game's styles.
