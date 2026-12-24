# Trading Post rework (built)

The owner asked for a visual rework of the Trading Post (2026-12-23). **Latest: `7`, `8`, `9`**, option A with the deal card and items the owner asked for.
Built the same day ("Build it"): `TradingPostPanel*.cs`, `trading.uss`, art in `Tools/ArtGen/art/stall.py`. `10-built.png` and `11-built-phone.png` show it as built (`12-built-art.png`: its sprites),
laid out with the game's own USS and art by `node built-shot.js` (not a game capture; it also checks every screen size for cut-off text). They have the merchant
at the counter he got the same day (`../trading-post-clerk`). Upright phones changed on 2026-12-24 (`../trading-post-skills`): `11-built-phone.png` shows that.

Today (`0-today.png`): a list of stalls at the left, tall buy cards, and the Sell list under them. The Cooking stall offers 18 goods,
which pushes the Sell list far below the fold.

- **A, the stall** (`1`, `2`; recommended): the 13 stalls are hanging signs. The picked one is a real market stall: awning in the
  skill's colour, goods for sale in crates (fullness = stock left) with paper price tags, your goods on the shelf below, and your rank and
  what they pay on the counter. The picked good's deal is at the right, like the Shop's Sell tab. Two clicks per trade.
- **B, the trader's ledger** (`3`): an open book with a bookmark per stall. For sale on the left page, your goods on the right, a button on
  every row. One click per trade, one amount for the whole page, less market feel. Long lists turn pages.
- Phones (`4-phone.png`): today, A, B. A keeps both lists and the deal on one screen; B shows one page at a time.

The owner wasn't sure (2026-12-23): the blurry boxes "are starting to not fit the ui design well in many areas", though the skill pages'
node cards need them. The game has them in three places: the skill pages, the Reaper's Hall and the Trading Post. In A only the deal card was
one; B has none. So A again with a solid deal card:

- **A on wood** (`5`): a dark board framed in the stall's posts. Blends in with the stall.
- **A on paper** (`6`): an order slip in the price tags' paper and the ledger's ink. Stands out from the stall.

The owner then sent the Shop's Skills card: "make it look like this and make "your items" look like items". So (`7` buying, `8` selling, `9` phones):

- **The deal card** is that card: solid, kicker, name, ◆ rules, a strip of five boxes, a line with an icon, two numbers, the ribbon. The strip is the
  amounts (×1 to ×500; selling 10, 100, Half, Keep 1, All) as growing piles; an amount you can't buy is dim. Custom stays, but phones have
  no room for it. The Shop's Sell slider is left out.
- **Your items** stand on the shelf as in the Shop rework's Sell tab (`claude/practical-gauss-xcchxe`, `mockups/shop-rework`; its tag art is copied to
  `art/`), after the owner sent a picture of it: "mockup the sell icons to look like this (the buy is fine since its a trading post they should be in
  crates)". No box; how many you have over it; its name and what they pay for all of it on a paper tag hung from the board. The picked one glows.
  Of the 151 goods' names, three (Forest Mushroom, Hearty Fish Stew, Elderwood Plank) are too long for a phone's tag and would be shortened.

Both add one thing the game doesn't have: **Sell all**, for everything the stall buys. Both drop the line under the title.

`node shot.js` draws the pictures and lists anything cut off, for three stalls (and every deal card) in seven screen sizes (16:9, 16:10, 4:3, 21:9, Large text, phone,
phone with Large text): nothing. `OUT=dir node shot.js` also draws Cooking, Mining, 4:3, ultrawide, and selling and phones with each card.

HTML at the game's own canvas size with its own styles and art, not a game capture. Levels, bank and stock left are made up; `data.js` (goods, prices, ranks,
one restock) is dumped from the game's content. The stall's art (awning, crates, signs, lanterns) is a stand-in drawn in `kit.js`: the real thing would
come from `Tools/ArtGen` (and does).
