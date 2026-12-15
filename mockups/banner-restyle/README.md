# Banner restyle: every game screen

Approved mockups (owner reviewed them on the canvas). `final-N-*.png` are 2x screenshots (2880x1800; the phone one is
800x1720). `src/` holds the HTML/JS that drew them: read it for exact sizes, colours and order. The mockup CSS uses
the palette (`#d9ad55` = `--gold`, `#f3cd75` = `--gold-bright`, `#8a6a2c` = `--gold-dark`, `#1c1815` = `--panel`,
`#26201b` = `--panel-2`, `#3e342b` = `--border`, `#5a4b3c` = `--border-light`, `#0d0b09` = well/deep,
`#a8977e` = `--text-dim`): map them to the USS variables, never hard-code colours.

House style: README "UI style" and `Assets/Scripts/Game/UI/Kit/Banner.cs`. `.bc` in the mockup = `Banner.Card`
(gold 1px edge + inner `--border-light` frame inset 4px); `.bc.dim` = the same with a `--gold-dark` edge.

## Owner decisions from the review (apply them, they change behaviour)

- Sidebar (all screens):
  - Skill rows show the level as a small dim "LV" then a bold gold number. No boxed tag.
  - The selected row has an even 1px `--gold-dark` edge all round. No thick left bar.
  - The collapse chevron is a tall narrow box (22px wide) as tall as the profile box.
- Skill node cards: keep the game's own internal layout.
  - Art: full width with a skill-colour bottom edge, LV badge and "+ Queue" stacked top-left, fold top-right, status
    bottom-right.
  - Body: centred name, a compact centred "3.0s / +7 xp" timer, the Loot box in its current look, the Proficiency bar.
  - Rows are centred in their group with ~24px side padding. Group headers are banner strips.
- Bank item detail:
  - Set is a dropdown, not chips. Loadout keeps the 1/2/3 chips. Both rows are centred.
  - Equip is the ribbon.
  - Open in wiki becomes a wiki icon button at the card's top-right.
  - The "Tab" chip row is removed from the detail (dragging onto a tab still files items).
  - Placeholder sits at the bottom, just above the stats strip.
- Bank tiles: a small framed status icon top-right.
  - Lock: locked items.
  - The set's skill icon: gear held in a loadout.
  - Bookmark: placeholder ghost slots.
  - The NEW tag stays top-left.
- Shop, Sell tab: every row has its own red Sell (btn-danger). "Sell all unlocked" is red too.
- Keep features the mockup doesn't show (e.g. the top bar coin counter on main, Equipment/Abilities cards in combat):
  restyle them in the same kit.
