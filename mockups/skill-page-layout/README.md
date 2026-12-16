# Combat skill page layout (Melee / Ranged / Magic): mockup

Owner picked **Option B**: one full-width window under the skill header with **Abilities / Skill tree tabs**
(the old side-by-side windows had different heights). Option A (equal-height side by side) was rejected.

- `B-1-abilities.png` (approved): the rotation strip, then 4 columns of tall ability tiles: 84px icon, name, kind,
  description with gold numbers, cooldown/ammo chips, On/Off. The next unlock shows a blue proficiency bar; later ones
  are greyed with a lock. The 8th tile shows when the next rotation slot opens.
- `B-3-drag.png`: **drag and drop**: drag an ability's icon onto a rotation slot to put it there (the slot glows,
  "Drop here"); drop on a full slot to swap; drag one off the strip to take it out. On/Off still works (On fills the
  first empty slot).
- `B-2-tree.png`: the Skill tree drawn as a **tree**: the style's icon is the root, splitting into 3 branches
  (Offense / Defence / Fortune), 3 tiers each joined by links (gold = open, dashed = needs 3 ranks above). Dashed
  diamonds are **sockets for side nodes** (not in the game yet). Clicking a node shows it in the details card on the
  right (big icon, ranks, now / next rank, what it opens, the + Rank ribbon). Rules unchanged.

Render: `node shot.js 2`.
