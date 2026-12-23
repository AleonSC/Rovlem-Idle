# Trading Post: the merchant at his counter (mockup, not built)

The owner, on the built page (`../trading-post-rework`): "can you keep mostly how we have it but adjust the clerk to be in the same spot as the
reaper shop and the basic shop as well". So he leaves the stall's corner for the Shop's keeper's place: top right behind a counter, the picked
item beside him, the deal card as the counter's front.

| Picture | Shows |
|---|---|
| `0-same-spot` | The Shop, the Reaper's Hall (its mockup), the Trading Post today and this |
| `1-buying` `2-selling` | By day and by night |
| `3-phone` | An upright phone: he stands between the stall and the card, as in the other two |
| `4-counter.gif` | The counter moving |

- **Stays**: the stall, crates, your items with their tags, the rank on the counter, everything on the card, the colours per skill.
- **New art**: the merchant drawn as big as the other two keepers (same turban, beard and robe as his small sprite), an arch on the bazaar that follows the
  time of day, a parrot on his strongbox (the Shop has a cat, the Reaper a raven).
- **Signs** hang over the stall only, so they are narrower. Under about 1340 wide (16:10, 4:3, Large text) only the picked one is named, as on phones.
- **Card**: a little taller, down to the stall's foot. The market behind the page shows less: only round the title and the signs.
- **Phones**: the stall loses about a third of its height, so your items are half hidden until you scroll. The awning is shorter and the rank is one line. With Large
  text there is no room for him and the page stays as it is.
- 4:3 screens get him too (today he is left out there), without the parrot.

HTML with the game's own styles and art, not a game capture: `page.js` rearranges the built page's drawing (`../trading-post-rework/built.js`).

**Redo**: `python3 clerk.py` (the art), `node shot.js [folder]` (the pictures, and a check for cut-off text at each screen size: none).
