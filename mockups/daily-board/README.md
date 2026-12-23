# Daily tasks: the notice board with Living light off (picked and built, 2026-12-23)

Player-facing / character-facing rule (DECISIONS.md, 2026-12-23): the daily board is something your character stands in front of, but with
Living light off (the default) the page was three plain cards. Now the board is always there.

| Picture | Shows |
|---|---|
| `0-today-vs-board` | The page with Living light off, before and after |
| `1-board` | The whole screen |
| `2-ready-and-done` | A task ready to claim; all three done |
| `3-phone` | An upright phone: today, new, one ready, all done |
| `built-1-board`, `built-2-ready-and-done`, `built-3-phone` | The page as built (`DailyPanel.cs`, `cosmetics.uss`, the game's art) |

**Changes**
- A framed cork board with brass corners; the title plank and the timer are on it.
- The tasks are the same pinned papers as with Living light on: the pay shows until a task is ready, then the gold ribbon, then the DONE stamp.
- The bonus is the wooden plank with a wax seal per task claimed.
- Old notices fill the corners (on tall phones, a row under the bonus). They're only decoration.

**Stays**: the tasks, the pay, the timer, and the page with Living light on. That setting adds the guild hall round the board, its light and movement.

**To know**
- Laid out in a browser with the game's own styles, not a game capture. Tasks and amounts are made up.
- The board is in pieces (tiling cork, a sliced frame), so it fits any page. Narrow windows stack the papers.
- It also shows while a bought background is worn, as that turns the guild hall off.

**Redo**: `node shot.js` (the built pictures), `node shot.js check` (eleven page sizes, every state, long names: anything cut off).
`page.js` follows `DailyPanel.cs` (keep the two in step) and uses `../slayer/built.js` to read the game's styles. The art is in
`Tools/ArtGen/art/notices.py`; the four `0`-`3` pictures are the mockup the owner picked and aren't redrawn.
