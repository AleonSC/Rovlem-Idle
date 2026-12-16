# Hitpoints: Vitals + Survival tree (mockup, approved and built)

The Hitpoints tab was empty (no nodes, tree or abilities). This fills it:

- **Vitals** (top, one compact row): HP bar (live in a fight, gold mark at the auto-eat point), regen, damage taken,
  food healing, auto-eat point, knock-out time, share of combat level. Base value dim, the tree's bonus in green.
- **Survival tree** (the new node-graph tree layout: root icon, gold branch lines, nodes with a + badge when a
  rank can be bought, side node sockets for later, a detail panel on the right with Now / Next rank / Opens and the
  + RANK ribbon): 1 point per 3 Hitpoints levels (as the style trees), 3 branches × 3 rows, 5 ranks each; a box
  needs 3 ranks in the one above. Always on, whatever style you fight with.
  - Endurance: Thick Hide (+3% max HP), Hardy (−2% damage taken), Last Stand (−6% damage taken under 25% HP).
  - Recovery: Steady Breath (+15% regen), Hearty Appetite (+6% food healing), Light Eater (4% a bite isn't used).
  - Grit: Shake It Off (−8s knock-out), Watchful (auto-eat 3% sooner), Undying (4% to survive a killing blow, once a fight).
- Open question: the style trees already have a Regen talent each. Keep both (they stack) or move regen here only.
- Icons are stand-ins from existing art; real ones would be drawn in artgen.

Screens: `hp-1-page.png` (LV 31, out of a fight, 1 point to spend), `hp-2-fight.png` (LV 52, mid-fight).
Render: `node shot.js 2`.
