# Shop, Skills tab: everything on one page (mockup)

Today each box is 160 to 280 px tall and stacks in one column, so most skills run past the fold. The list has 465 px to use
(16:9, living light on; that is the tightest case).

**B was picked and built** (2026-12-22, `ShopPanel.Shelves.cs`); `built-*.png` show it as built.

- **A, card grid**: every box becomes one card of the same size, three high. Upgrades gets two lanes when it has more
  than three boxes. Every Buy button stays on the page. The tier strip shrinks to small icons beside Buy (names on hover).
- **B, pick a tile**: a shelf of small tiles per group, and the picked one's card at the right, like the Sell tab. Bigger art and
  the full tier strip, but buying takes two clicks.

Counted from the game's content: no skill has more than 6 upgrades, 3 crew and 3 gear boxes, so twelve cards always do.
`node shot.js fit` lays out A for all 21 skills in four states (new, mid-game, late, level 62) and lists anything cut off: nothing.

- Shortened text: workers ("4x Cooking items, no XP"), the foreman, and "Requires level 80" (the skill is the page's). Names drop
  the skill ("Encyclopedia", not "Cooking Encyclopedia"). The full text stays on hover.
- Not covered: narrower screens (4:3) may need to wrap, and upright phones keep today's folding list, which scrolls.

HTML at the game's own canvas size, not a game capture; sidebar numbers are made up. `data.js` is dumped from `ContentDb` (names, texts,
levels, prices). Remake: `python3 make.py`, then `node shot.js`.

`node shot.js built` lays B out as built, from the game's own USS (`built.js`, which copies the tiles and card the C# makes: keep the two in
step). `node shot.js built check` does so for every tile of all 21 skills in four states and five screen shapes, and lists what doesn't fit:
only 4:3, where the shelves with more than four tiles take two rows and the list scrolls about 65 px.
