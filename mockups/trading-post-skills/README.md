# Trading Post: all the stalls at once (portrait built, landscape rejected, 2026-12-24)

"keep the trading post how it is except in portrait mode, make it work like the shop and remove the clerk from view in the portrait mode only". Built in
`TradingPostPanel.Market.cs`; the page as built is `../trading-post-rework/11-built-phone.png`. The `wide-*` pictures weren't picked.

Why: the owner asked for "the same thing for the trading post skill organization" as the Shop's new Skills tab (`../shop-phone`). Today the 14 stalls are a
strip of signs, icons only on a phone, and each has to be opened to see what it has in.

| Portrait | Landscape | Shows |
|---|---|---|
| `sheet` | `wide-sheet` | Today next to the three new screens |
| `1-for-sale` | `wide-1-for-sale` | Opens here: a small stall per skill, named, with its three or four dearest goods. "+15" is how many more it has in |
| `2-your-items` | `wide-2-your-items` | Everything of yours the stalls buy, best rate first. The tag is what they'd pay for all of it where they pay more than the shop |
| `3-one-stall` | `wide-3-one-stall` | One stall as it is now, with "All stalls" in place of the strip |

**Portrait**: a tap on a stall opens it. Items at the shop's price are folded into one line. No merchant: his space goes to the shelves.

**Landscape**: goods can be picked in the small stalls, so buying doesn't need the stall opened. The merchant and the card stay as they are.

**To know**
- Goods stay in crates, your items keep their tags, and the card doesn't change.
- Drawn with the game's own styles and art (`../trading-post-rework/built.js`), not a game capture. Goods and prices are the game's; levels, bank and what's in stock are made up.
- Landscape is the owner's phone (1612 x 813 page). A 16:9 screen fits too (`OUT=folder node shot.js wide169`), and a phone with Large text (`small`).
- 4:3 screens (`slim`) are too narrow for seven stalls in a row: they need another layout, not drawn yet.

**Redo**: `node shot.js [phone,wide]`, at the commit before the page was built ("Today" and the merchant's upright art come from the game's files).
