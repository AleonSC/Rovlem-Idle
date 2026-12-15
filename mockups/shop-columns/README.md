# Shop: groups as open columns

Proposal, awaiting owner review. Desktop / landscape only: phone portrait keeps today's stacked, foldable groups.
The Upgrades tab's groups (Skill upgrades, Crew, Gear) become side-by-side columns, always open (no fold carets);
each column scrolls on its own (`Carousel`) when it runs long.

- `shop-columns-a-rows.png`: **A, rows.** Each section card (Tools, Know-how, Workers...) lists its offers as compact
  rows: icon, name, effect, materials, then Buy ribbon / OWNED / lock + level. Locked rows are dimmed.
  Everything for a skill fits on one screen.
- `shop-columns-b-tiles.png`: **B, tiles.** Today's tiles, two per row inside each card. Closer to the current look,
  but taller: Skill upgrades runs past the screen.

Render: `node shot.js 2` (kit from `mockups/banner-restyle/src`).
