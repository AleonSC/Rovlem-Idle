# The Reaper's Hall as a sinister shop (built)

The owner, on `../reaper-solid`: "make it similar to the shop and trading post but make it more of a sinister looking shop". So the Hall takes the
Shop's layout (`mockups/shop-rework` on `claude/practical-gauss-xcchxe`): goods on a cabinet, the picked one on the counter, its card under it.

| Picture | Shows |
|---|---|
| `0-today-vs-shop` | Today beside the shop |
| `1-shop` `2-relic` `3-keep` | A boon, a relic you can't afford yet, and a piece of your gear picked |
| `4-phone` | Both on an upright phone |
| `5-counter.gif` | The counter moving |
| `built-1` `built-2-relic` | The page as built, with living light on |
| `built-3-plain` | With living light off |
| `built-4-phone` | An upright phone since 2026-12-24: the list, its end, a thing's card |

**As built** (`ReaperHallPanel*.cs`, `hall.uss`): as shown here, plus a still picture of the counter with living light off, and more barred shelves when his
Keep fills one. The `built-*` pictures are the game's own styles and art laid out in a browser by `built.js`, not a game capture. `node built-shot.js`
draws them; `node built-shot.js check` lists what doesn't fit on 12 screen sizes, lit and plain, for every purse and pick.

**Upright phones** changed on 2026-12-24 ("make it work like the shop and remove the clerk from view in the portrait mode only. Same with the reaper"):
lines as in the Shop's Skills tab (`../shop-phone`), no counter and no Reaper (`ReaperHallPanel.Lines.cs`). `4-phone` is the page before that.

**The mockup**

- **Room**: torn black and blood-red awning, crypt stone, a window on the tear in the sky, souls in jars, the Reaper as shopkeeper, a raven on a skull.
  It replaces the old living hall behind the page (the scales, braziers and great arch go).
- **Cabinet**: black wood, a spine up each post, teeth along the shelves. Prices hang on toe tags: teal edge = you can pay, grey = not yet, tick = yours.
- **His Keep** is the barred shelf, with what he took from you behind it.
- **Nothing blurred**, and every offer, price and button of the old page is still here. Dropped: the line "Past the tear in the
  sky...", the groups' small notes ("used up as you fight") and "A poor rate: he'd rather keep them."
- Buying takes two clicks instead of one (pick, then buy), as in the Shop.

**To know**
- HTML with the game's own styles and art plus new pieces, not a game capture. Offers, prices, tolls and souls per kill are the game's; what you
  hold is made up.
- On phones the list scrolls: his Keep and the "souls per kill" note are at its end.
- 4:3 screens drop "Earned so far" from the cabinet's base.

**Redo**: `python3 make.py` (room and pieces), `node shot.js`, `python3 make.py gif`. `CHECK=1 node shot.js` lists anything cut off on eight screen
sizes with a usual, a crowded and an empty Hall and every item picked: only the phones' scrolling. `crypt.py` is the room, `pieces.py` the cabinet.
