# Melee rework: skill tree + proficiency abilities (mockup, not yet reviewed)

Two tracks on the Melee page:
- **Skill tree** (today's tree, banner look): 1 point per 3 Melee levels, passive bonuses. Rules unchanged.
- **Melee proficiency** (new, 1-99, blue bar under the XP bar): earned by landing melee hits. Unlocks **abilities**
  and **rotation slots**. Each ability can be switched On/Off; switched-on ones sit in the rotation in order.
  On each swing, the first ability (left to right) that is off cooldown fires; if none is ready, a plain attack.

Numbers are placeholders: abilities at proficiency 5/15/25/30/45/60/80, slots 3/4/5 at 20/50/90, cape at 99.
Ability icons reuse the talent sprites; real ones would come from `artgen.py`.

- `melee-1-page.png`: Melee page: tree (left) beside Abilities (rotation strip + list with On/Off).
- `melee-2-fight.png`: the Combat panel as in game (short scene). The Combat style card is gone: Food | Equipment share
  a row, and a full-width **Attack style** card holds Melee/Ranged/Magic tabs (a tab equips your best sword, bow or
  staff, as the old chips did), the style's skill tree button, Stance, and the Rotation. Small cooldown icons sit
  under your nameplate.
- `melee-3-fight-collapsed.png`: everything collapsed: Food | Equipment strips, then a full-width Attack style strip
  (style icons, stance, rotation cooldowns, free points). Same height, one-line summaries.
- `melee-4-proficiency.png`: the Melee proficiency window: what each level unlocks.

Render: `node shot.js 2` (HTML in `index.html` + `abil.js`).
