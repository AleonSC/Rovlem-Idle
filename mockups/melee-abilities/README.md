# Melee rework: skill tree + proficiency abilities (mockup, not yet reviewed)

Two tracks on the Melee page:
- **Skill tree** (today's tree, banner look): 1 point per 3 Melee levels, passive bonuses. Rules unchanged.
- **Melee proficiency** (new, 1-99, blue bar under the XP bar): earned by landing melee hits. Unlocks **abilities**
  and **rotation slots**. Each ability can be switched On/Off; switched-on ones sit in the rotation in order.
  On each swing, the first ability (left to right) that is off cooldown fires; if none is ready, a plain attack.

Numbers are placeholders: abilities at proficiency 5/15/25/30/45/60/80, slots 3/4/5 at 20/50/90, cape at 99.
Ability icons reuse the talent sprites; real ones would come from `artgen.py`.

- `melee-1-page.png`: Melee page: tree (left) beside Abilities (rotation strip + list with On/Off).
- `melee-2-fight.png`: the Combat panel as in game (short scene): small cooldown icons under your nameplate, and a
  Rotation row (slots, cooldowns, Edit abilities) in the Attack style card under the stances.
- `melee-3-fight-collapsed.png`: the same panel with all four cards collapsed: even 2 × 2 strips, same height, each
  with a one-line summary (Attack style keeps the stance and the rotation cooldowns).
- `melee-4-proficiency.png`: the Melee proficiency window: what each level unlocks.

Render: `node shot.js 2` (HTML in `index.html` + `abil.js`).
