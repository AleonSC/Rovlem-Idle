# Melee rework: skill tree + proficiency abilities (mockup, approved and built)

Two tracks on the Melee page:
- **Skill tree** (today's tree, banner look): 1 point per 3 Melee levels, passive bonuses. Rules unchanged.
- **Melee proficiency** (new, 1-99, blue bar under the XP bar): earned by landing melee hits. Unlocks **abilities**
  and **rotation slots**. Each ability can be switched On/Off; switched-on ones sit in the rotation in order.
  On each swing, the first ability (left to right) that is off cooldown fires; if none is ready, a plain attack.

Numbers are placeholders: abilities at proficiency 5/15/25/30/45/60/80, slots 3/4/5 at 20/50/90, cape at 99.
Ability icons reuse the talent sprites; real ones would come from `artgen.py`.

- `melee-1-page.png`: Melee page: tree (left) beside Abilities (rotation strip + list with On/Off).
- `melee-2-fight.png`: the Combat panel as in game (short scene), two even cards:
  - **Equipment** = the Gear window locked to the current style's loadouts: **3 per style** (owner's call), so on the
    Melee tab it shows Melee Loadout 1/2/3 (◆ on the worn one), stat boxes, the doll, and Food as a row at the bottom.
  - **Attack style**: Melee/Ranged/Magic tabs (a tab puts on that style's loadout), Skill tree, Stance, Rotation.
- `melee-3-fight-collapsed.png`: both collapsed: two even strips with one-line summaries.
- `melee-4-loadout-picker.png`: editing Melee Loadout 2 (not worn; Wear button): click a slot, pick from the bank
  (stat changes, where each item is held, Equip / Remove). The weapon slot only lists that style's weapons.
- `melee-5-proficiency.png`: the Melee proficiency window: what each level unlocks.

Render: `node shot.js 2` (HTML in `index.html` + `abil.js`).
