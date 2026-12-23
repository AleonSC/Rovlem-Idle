# Trading Post rework (mockup)

The owner asked for a visual rework of the Trading Post (2026-12-23). Not picked yet.

Today (`0-today.png`): a list of stalls at the left, tall buy cards, and the Sell list under them. The Cooking stall offers 18 goods,
which pushes the Sell list far below the fold.

- **A, the stall** (`1`, `2`; recommended): the 13 stalls are hanging signs. The picked one is a real market stall: awning in the
  skill's colour, goods for sale in crates (fullness = stock left) with paper price tags, your goods on the shelf below, and your rank and
  what they pay on the counter. The picked good's deal is at the right, like the Shop's Sell tab. Two clicks per trade.
- **B, the trader's ledger** (`3`): an open book with a bookmark per stall. For sale on the left page, your goods on the right, a button on
  every row. One click per trade, one amount for the whole page, less market feel. Long lists turn pages.
- Phones (`4-phone.png`): today, A, B. A keeps both lists and the deal on one screen; B shows one page at a time.

Both add one thing the game doesn't have: **Sell all**, for everything the stall buys. Both drop the line under the title.

`node shot.js` draws the pictures and lists anything cut off, for three stalls in seven screen sizes (16:9, 16:10, 4:3, 21:9, Large text, phone,
phone with Large text): nothing. `OUT=dir node shot.js` also draws Cooking, Mining, 4:3, ultrawide and selling on a phone.

HTML at the game's own canvas size with its own styles and art, not a game capture. Levels, bank and stock left are made up; `data.js` (goods, prices, ranks,
one restock) is dumped from the game's content. The stall's art (awning, crates, signs, lanterns) is a stand-in drawn in `kit.js`: the real thing would
come from `Tools/ArtGen`.
