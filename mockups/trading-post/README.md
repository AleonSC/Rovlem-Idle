# Trading Post

Approved 2026-12-19 and built (`TradingPostPanel`). One building, one stall per skill. Each stall:
- **Buy**: that skill's tier 1-2 materials, daily stock, about 2x the shop's sell price, the same for everyone. Bought
  goods give no XP. Tier 3 and up is never sold (the dashed "NOT SOLD" tile was dropped when built: it took up space).
- **Sell to the stall**: that skill's materials, at the shop price until Practitioner (40), +25% from 40, +50% from 60
  (Master). Always below the buy price, so there's no buy-low / sell-high loop.
- Opens by exploring its Cartography point of interest; a "Trading Post" entry under Town. (The mockup uses the shop
  icon; the game has its own signpost icon.)

- `trading-post-trained.png`: Woodcutting stall at 57 (Practitioner, +25%, bar to Master).
- `trading-post-untrained.png`: Fishing stall at 38 (shop price, bar to Practitioner).

Render: `node shot.js 2`.
