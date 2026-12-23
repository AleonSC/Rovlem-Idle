# Bandolier: bombs you throw in a fight (mockup)

Asked 2026-12-23: "i want a slightly more "Active" element to combat ... a "combat inventory" section that utilizes things specifically
in combat. for example i can make an acid bomb that i can choose when to throw". Then: "Mock it up". Nothing is built yet.

Three loops on a leather strap under the fight. Tap a loop (or press 1, 2, 3) to throw; one 20s cooldown for all three. Only ever thrown
by hand: never offline, never on its own. A throw doesn't cost your attack. (Named "Bandolier" because "Potion belt" is taken.)

- `preview.html`: playable, both layouts. `throws.gif`: the three throws. `3-throws.png`: each just after it lands.
- `1-bandolier.png`: **option A** (recommended): the strap under the scene. Costs 64px of height, never covers the fight.
- `2-option-b.png`: option B: over the scene. No height lost, but no names, and it sits where you and the monster run at each other.
- `4-popup.png`: the buckle opens it: which bomb goes in which loop.
- `5-phone.png`: upright, under the name plates.

First-guess numbers (worked out at Combat 46 with a 58 max hit, not simulated in the game's code):

| Bomb | Does | Worth, thrown every 20s | Made from (Herblore) |
|---|---|---|---|
| Acid Bomb | halves its defence for 15s | +13-15% damage on an even foe, +25-27% on one 15+ levels up | weeds, ash, vial (15) |
| Fire Pot | burns 60% of your max hit over 10s | +14-25% damage | Burnt Food, coal, vial (25) |
| Flash Bomb | it skips its next attack | about 17% fewer hits taken | ash, silver ore, vial (40) |

A brew makes 5. Later, not part of this: bosses get a slow, obvious heavy blow that a Flash Bomb cancels.

The fight here is a copy timed as `CombatScene.cs` times it (`fight.js`), on the page from `../slayer/built.js`; art is placeholder (`make.py`).
Run: `node shot.js` (also lists any text cut off, at every screen size), `node shot.js gif`.
