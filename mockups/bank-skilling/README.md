# Bank: Skilling tab (mockup)

A built-in bank tab (after All, can't be renamed or deleted) that shows every skilling outfit, skill gloves and skilling
jewellery piece, owned or not. Owned pieces are normal tiles (the set's icon top-right when worn); missing ones are
dashed ghosts of the slot with their price (25K), level lock (99) or Crafting level. The tab's count is owned / total
(16/52). Filters: Show All / Owned / Missing, Skills All / Gathering / Processing. The detail card is the bank's item card;
its foot strip shows Outfits / Gloves / Jewellery counts instead of the bank totals. A missing piece's card says where
it comes from, with a ribbon to that skill's shop (or Crafting).

- `skilling-a-rows.png`: **A, rows.** One row per skill (Gathering and Processing columns): outfit, gloves, band, pendant.
  Jewellery repeats on each skill its gem helps (best metal owned). Answers "what am I missing for this skill?".
- `skilling-a-missing.png`: A with a missing outfit selected (Open shop).
- `skilling-b-grid.png`: **B, grid.** The bank grid in three sections (Outfits, Skill gloves, Jewellery), each item once.

Render: `node shot.js 2` (kit from `mockups/shop-columns`).
