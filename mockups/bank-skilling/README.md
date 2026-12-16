# Bank: Finds tab (mockup)

A built-in bank tab (after All, can't be renamed or deleted) for the unique finds that work just by being in the bank:
Thieving's stealth items (one per pickpocket mark, +1 to +8 stealth on every mark) and Devotion's relics (one per god:
favor fades half as fast, blessing +25%). Every find shows, found or not: found = the item; missing = its dark silhouette
in a dashed well, with the mark or god it comes from underneath and a lock + level if you can't reach that mark yet.
Each skill is a banner card with a total (+12 of +40 stealth, 2 of 7 relics) and a bar. Tab count = found / all (7/17).
Show: All / Found / Missing. The patron's relic has a ◆ marker.

Detail card = the bank's item card; foot strip shows Stealth / Relics / Found instead of the bank totals.
- `finds-1-owned.png`: a found stealth item: where it came from, your stealth on that mark vs its perception, total.
- `finds-2-missing.png`: a missing one: which mark, about how long per find, how stealth changes the odds, and a
  Pickpocket ribbon that starts that mark.

Render: `node shot.js 2` (kit from `mockups/shop-columns`).
