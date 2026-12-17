# Shop: Sell items layout

Approved 2026-12-17 (option A) and built in `ShopPanel.Sell.cs`. Today's Sell tab gives every row nine steppers, a field, Max and Sell (sells 1 by default),
with a wide empty gap in the middle. Both options keep the header and tabs as built, add a filter box, and move
"Sell all unlocked" into a footer with the bank's worth. Mock bank padded to 10 items to show how it scales.

- `shop-sell-a-grid.png`: **A, grid + sell card.** Items as tiles (count top left, worth under the name, lock mark).
  Click one: the card on the right shows it big, have / each / all worth, an amount field with -/+, a slider and
  quick picks (1, 10, 100, Half, Keep 1, All), then one SELL button with the coins you get, and Lock.
- `shop-sell-b-rows.png`: **B, slim rows by category.** Rows grouped (Logs, Bark...) with subtotals. Each row: Sell 1,
  Sell… (opens the amount popover shown), Sell all, and a lock toggle. Locked rows dim and say they're kept.

Render: `node shot.js 2`.
