# Armour tier tag on monster cards (mockup)

Monsters from the Goblin on need an armour tier (`ArmourTiers.cs`). Today only the wiki page and the "It hits" hover
say so; this puts it on the monster card. Three placements, same three states (the LV tag's colour scheme):
dim gold = your armour is enough, bright gold = 1 tier behind (lots of food), red = 2+ behind (one hit can kill).
No tag on monsters that need no armour (dummies, Chicken). The word and helmet icon follow the style you fight with
(IRON plate / STUDDED coif / INITIATE hat).

- `tag-a-portrait.png`: A, a tag across the portrait's bottom edge, mirroring LV on top (with its hover).
- `tag-b-chip.png`: B, a fourth stat chip after HP / ATK / DEF ("−1 TIER" when behind).
- `tag-c-odds-line.png`: C, a third line in the odds box ("Iron · 1 tier behind   +60% hit").

Numbers are the live formulas for Melee, combat 15, a full bronze set. Render: `node shot.js 2`.
