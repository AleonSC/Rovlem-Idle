# Shop: groups as open columns

Approved: A (rows), v3, built in `ShopPanel` (landscape only). v2 follows main as of 2026-12-15: no Overtime card (it moved to the skill scene's
worker button) and the Know-how header shows the skill speed (×1.62) with the speed line on top of the section. Desktop / landscape only: phone portrait keeps today's stacked, foldable groups.
The Upgrades tab's groups (Skill upgrades, Crew, Gear) become side-by-side columns, always open (no fold carets);
each column scrolls on its own (`Carousel`) when it runs long.

- `shop-columns-a-rows.png`: **A, rows.** Each section card (Tools, Know-how, Workers...) lists its offers as compact
  rows: icon, name, effect, materials, then Buy ribbon / OWNED / lock + level. Locked rows are dimmed.
  Everything for a skill fits on one screen.
- `shop-columns-b-tiles.png`: **B, tiles.** Today's tiles, two per row inside each card. Closer to the current look,
  but taller: Skill upgrades runs past the screen.

v3: each column is a full-height banner panel of equal width, with the same-height head (◆ TITLE, NEW tag) and
a one-line note, so tops, section heads and bottoms line up.

Render: `node shot.js 2` (kit from `mockups/banner-restyle/src`).
