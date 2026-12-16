# Combat skill page layout (Melee / Ranged / Magic) — mockup, awaiting the owner

Problem: the Skill tree and Abilities windows had different heights, and ability rows were thin text lines.

- **Option A** (`A-1-melee.png`, `A-2-magic.png`): two windows side by side, **both stretch to the same height**
  (Abilities wider, Skill tree narrower; tree nodes and ability cards fill their grids). Ability cards: 72px icon
  frame (rotation `#n` on top, `P nn` below), name + kind, description in full-size text with the numbers in gold,
  then cooldown / ammo chips and On/Off. Next unlock shows a blue proficiency bar; locked ones are greyed with a lock.
- **Option B** (`B-1-abilities.png`, `B-2-tree.png`): one full-width window with **Abilities / Skill tree tabs**.
  Abilities are tall tiles (84px icons, centred description); the tree shows its 3 branches as columns with links.

Rules and numbers are unchanged. Render: `node shot.js 2`.
