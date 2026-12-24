# Shop: what you can buy first (picked and built, 2026-12-24)

Built in `ShopPanel.Pages.cs`; the page as built is `../shop-rework/built-1*` and `built-6*`.

Why: the owner finds portrait has "too many small icons and such to click through", then asked for "this same concept in landscape". Only the
Skills tab.

| Portrait | Landscape | Shows |
|---|---|---|
| `sheet` | `wide-sheet` | Today next to the three new screens |
| `1-ready` | `wide-1-ready` | Opens here: everything flagged NEW, from every skill. The skill you're training first, then cheapest |
| `2-all-skills` | `wide-2-all-skills` | A named drawer per skill in place of the icon strip, with how many new things it holds |
| `3-one-skill` | `wide-3-one-skill` | One skill: unlocked things first; locked ones folded into a line (portrait) or on the lower shelf (landscape) |
| `4-living-light` | | Portrait with Living light on: no shopkeeper (decided) |

**Portrait**: Buy is on the row, so the card under the cabinet goes; a tap on the row itself opens the details (tiers, story). The tabs lose their icons.

**Landscape**: the shelves, the shopkeeper and the card stay, and Buy stays on the card, as there is room for it. The buy box fills the counter
at every width, so the picked thing stands clear of the cabinet. That part is a bug fix and already in the game (`ShopPanel.Cabinet.cs`);
`wide-0-today` still shows it as it was.

**To know**
- Drawn with the game's own styles and art (`../shop-rework/built.js`), not a game capture. Names and prices are the game's; levels and what's owned are made up.
- Landscape is the owner's phone (1612 x 813 page). `OUT=folder node shot.js wide169` draws a 16:9 screen.
- More than 18 new things scroll in landscape.

**Redo**: `python3 make.py` (drawer fronts), `node shot.js [phone|wide]`.
