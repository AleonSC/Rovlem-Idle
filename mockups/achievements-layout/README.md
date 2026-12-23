# Achievements: a new layout (mockup)

**B is built** (`AchievementsPanel*.cs`, `achievements.uss`), with the owner's change: the roll is always right behind the step being worked
on. `built-*.png` show the built page, laid out from the game's own USS: all four tabs, and a phone held upright. `node shot.js built`
draws them; `node shot.js built check` checks that every roll sits on its step and nothing is cut off, on 8 screen sizes.

Today's list has 218 rows and shows about 8 at a time. 169 of them are the same steps repeated per skill (level 10 / 25 / 50 / 75 / 99,
then 100 / 1K / 10K actions), so both options fold a skill's steps into one thing. The Skills and Combat tabs fit one page, no scrolling.

- **A, ladders** (`a-ladders.png`, `a-ladders-combat.png`): one row per skill, diamonds for levels and squares for actions. Next up is a
  strip of four cards on top. The picked row's steps, rewards and dates are in the card at the right.
- **B, hall of banners** (`b-banners.png`, `b-banners-combat.png`, `b-banners-late.png`): one banner per skill on the keep's wall, unrolling as
  you level; at 99 it gets its gold fringe. Monsters are trophies on shields, dark until the first kill, gold-edged at 100.
  Same card at the right, Next up under it.

Both: tabs Skills / Combat / Collection / Wealth with counts. "Next up", "All" and "Unlocked" stop being tabs (so no newest-first list of
unlocked ones; the card shows each date). Same achievements, names and rewards as today.

- `a-ladders` and `b-banners` use the owner's save from the screenshot (13 / 218, 18.8K coins; the numbers it doesn't show are guesses). The
  Combat pictures and `b-banners-late` use a made-up later save. Dates are made up.
- Not drawn in the mockup: the Collection and Wealth tabs, upright phones (see `built-*.png`).

HTML at the game's own canvas size (1600 x 900), not a game capture. `data.js` is dumped from `ContentDb`. Run: `python3 make.py` (banner and
shield art), then `node shot.js` (pictures, and lists anything cut off).
