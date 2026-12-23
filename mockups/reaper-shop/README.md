# The Reaper's Hall as a sinister shop (mockup, not built)

The owner, on `../reaper-solid`: "make it similar to the shop and trading post but make it more of a sinister looking shop". So the Hall takes the
Shop's layout (`mockups/shop-rework` on `claude/practical-gauss-xcchxe`): goods on a cabinet, the picked one on the counter, its card under it.

| Picture | Shows |
|---|---|
| `0-today-vs-shop` | Today beside the shop |
| `1-shop` `2-relic` `3-keep` | A boon, a relic you can't afford yet, and a piece of your gear picked |
| `4-phone` | Both on an upright phone |
| `5-counter.gif` | The counter moving |

- **Room**: torn black and blood-red awning, crypt stone, a window on the tear in the sky, souls in jars, the Reaper as shopkeeper, a raven on a skull.
  It would replace today's living hall behind the page (the scales, braziers and great arch go).
- **Cabinet**: black wood, a spine up each post, teeth along the shelves. Prices hang on toe tags: teal edge = you can pay, grey = not yet, tick = yours.
- **His Keep** is the barred shelf, with what he took from you behind it.
- **Nothing blurred**, and every offer, price and button of today's page is still here. Dropped: the line "Past the tear in the
  sky...", the groups' small notes ("used up as you fight") and "A poor rate: he'd rather keep them."
- Buying takes two clicks instead of one (pick, then buy), as in the Shop.

**To know**
- HTML with the game's own styles and art plus new pieces, not a game capture. Offers, prices, tolls and souls per kill are the game's; what you
  hold is made up.
- On phones the shelves scroll: his Keep and the "souls per kill" note are below the first two. More than four or five pieces in his Keep would need its shelf to scroll sideways.
- 4:3 screens drop "Earned so far" from the cabinet's base.

**Redo**: `python3 make.py` (room and pieces), `node shot.js`, `python3 make.py gif`. `CHECK=1 node shot.js` lists anything cut off on eight screen
sizes with a usual, a crowded and an empty Hall and every item picked: only the phones' scrolling. `crypt.py` is the room, `pieces.py` the cabinet.
