# Quests on parchment (mockup; A approved and built 2026-12-23)

The picked quest is written on parchment, and the quest list is made to match. Three looks to pick from:

- **A Pinned notices** (`1-notices.png`): each quest is a notice pinned to the guild's board, like the Daily tasks; the picked one
  slides out beside a big notice.
- **B Scrolls** (`2-scrolls.png`): the list is rolled-up scrolls tied with a ribbon and wax seal; the picked one gets gold rods and
  opens beside them as an unrolled scroll. The rolls take the most height.
- **C Guild ledger** (`3-ledger.png`): the whole list is one ruled sheet with a wax seal per quest and a red bookmark on the picked
  one; the quest is a guild charter with an ink border, a painted first letter and a seal. Shortest rows.

`4-in-progress.png`: each with a quest under way. `5-upright.png`: phones, the list and a locked quest's popup.

- In all three: requirements and rewards side by side (stacked upright), an icon per reward, the quest's name in ink instead of
  on a plank, and ink colours that stay the same whatever theme colours the player picks.
- Seals and bands (B, C): red ready, gold in progress, green done, grey locked. The word stays beside them.
- The list still folds from its title, and the quest still closes with its X.

The page is HTML laid out after the game's styles over the game's own art, not a game capture; levels and statuses are examples.
Run: `node shot.js`, `python3 sheet.py`.

`6-built.png`: look A as built, from `built.js`, which lays the page out with the game's own USS and art (still not a game capture).
Run: `node built-shot.js [folder]`: a picture of every quest state, wide and upright, and a check that no text is cut or leaves its
paper; then `python3 built-sheet.py [folder]`.
