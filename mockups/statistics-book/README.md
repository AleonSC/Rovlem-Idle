# Statistics, to match the quest and wiki reworks (mockup; A was picked and built on 2026-12-23)

Today Statistics is one long page of dark cards. Both looks split it into seven chapters, so nothing scrolls, and put it on paper:

- **A Record book** (`1-book.png`, `2-book-chapters.png`): an open book like the wiki's, in green leather so the two aren't mixed up.
  Bookmark tabs are the chapters, each one spread. Only Items runs on to more pages.
- **B Pinned sheets** (`3-pinned.png`, `4-pinned-chapters.png`): parchment like the quests. A slip per chapter with its headline
  number, the picked one on the big sheet. The library behind is Inscription's, borrowed for the picture.

`5-upright.png`: A on phones held upright, one page at a time. B would work like the quests there (the sheet opens over the slips).

Chapters: Overview, Graphs, Skills, Combat, Monsters, Work (coins, hired help, bonus XP, each trade's counts), Items.

- Every number shown today is still there; the long Combat list (35 rows, with incense and bonus XP in it) is sorted by subject.
- New, worked out from what is already counted: completion split into items, monsters and pets; the monster fought most; time in
  each combat style; coins paid out in all. Monsters show as pictures, a shadow until the first kill.
- Graphs: XP, coins and total level show together, so the XP / Coins / Level switch goes; the range buttons cover all three. Skill
  colours are darker, to read on paper; the five in the picture pass a colour-blind check in the order they stack.

HTML over the game's own art, not a game capture. Numbers are examples.
Run: `node shot.js <folder>` (also prints how much room each page has left), `python3 sheet.py <folder>`.
