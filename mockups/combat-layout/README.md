# Combat panel layout (mockup, approved and built)

The owner's ask: rotation and HP/eating on one long bar under the scene; attack style and stance on one long bar under
that; then the route and its monsters; gear as an icon at the bottom left of the scene.

- `layout-1-melee.png`: a Melee fight. Bar 1: your HP (gold tick = eats here), swing bar, food, rotation with
  cooldowns, "Rend next", Edit. Bar 2: Melee/Ranged/Magic, stance, skill tree.
- `layout-2-magic.png`: a Magic fight: spells in place of stances, ward tag on your HP.
- `layout-3-gear.png`: the gear icon opens a window with the style's 3 loadouts, stats and the gear doll.
- `layout-4-idle.png`: no fight.

Your nameplate leaves the scene (its HP and rotation move to bar 1); the enemy plate stays.
Render: `node shot.js 2`.
