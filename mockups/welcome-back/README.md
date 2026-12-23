# Welcome back report: new layout (built, 2026-12-23)

The report you get after time away (`AwayReport.cs`, `modal.uss`, `reaper.uss`), as the owner asked for in comments on a mockup (DECISIONS.md,
2026-12-23).

| Picture | Shows |
|---|---|
| `built-fishing` | A short trip: a level-up, proficiency beside it, loot, the trophy button |
| `built-achievements` | The same after clicking the trophy |
| `built-stopped` | The action ran out of materials |
| `built-fight` | After a fight: skills that only got xp, small news under the loot |
| `built-busy-tall` | Everything at once (on a normal screen it scrolls) |
| `built-fight-phone`, `built-fishing-phone` | An upright phone |

**To know**: laid out in a browser with the game's own styles, not a game capture. Numbers and names are made up.

**Redo**: `node shot.js` (the pictures), `node shot.js check` (every state on seven screen sizes: anything cut off or past its box).
`built.js` follows `AwayReport.cs` (keep the two in step) and uses `../slayer/built.js` to read the game's styles.
