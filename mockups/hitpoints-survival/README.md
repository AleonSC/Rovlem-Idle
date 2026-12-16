# Hitpoints: Vitals + Survival tree (mockup)

The Hitpoints tab was empty (no nodes, tree or abilities). This fills it:

- **Vitals** (top): your HP bar (live in a fight, with the auto-eat mark) and what Hitpoints does for you now: max HP,
  regen, damage taken, how much your food heals, auto-eat point, knock-out time, its share of combat level. Each shows
  its base and, in green, what the tree adds.
- **Survival tree** (same layout as the Melee/Ranged/Magic trees, `SkillTree.cs`: framed head, points tag, columns of talent cards joined by link gems; stretched to the page width since Hitpoints has no Abilities card): 1 point per 3 Hitpoints levels (as the style trees), 3 branches × 3 rows, 5 ranks each; a box
  needs 3 ranks in the one above. Always on, whatever style you fight with.
  - Endurance: Thick Hide (+3% max HP), Hardy (−2% damage taken), Last Stand (−6% damage taken under 25% HP).
  - Recovery: Steady Breath (+15% regen), Hearty Appetite (+6% food healing), Light Eater (4% a bite isn't used).
  - Grit: Shake It Off (−8s knock-out), Watchful (auto-eat 3% sooner), Undying (4% to survive a killing blow, once a fight).
- Open question: the style trees already have a Regen talent each. Keep both (they stack) or move regen here only.
- Icons are stand-ins from existing art; real ones would be drawn in artgen.

Screens: `hp-1-page.png` (LV 31, out of a fight, 1 point to spend), `hp-2-fight.png` (LV 52, mid-fight).
Render: `node shot.js 2`.
