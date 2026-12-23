# Arcana: slot enchants (mockup, not approved)

A third Arcana group, **Enchanting**, that ties Arcana to Inscription and Sorcery. You enchant the gear **slot**, so
whatever you wear there has the enchant (bank items stack by id, so single items can't differ; and nothing is wasted on an upgrade).

- `1-enchanting.png`: the group on Arcana's page. Pick a slot, idle its next rank. Ten slots (not Ammo or pockets), three ranks each.
- `2-gear-window.png`: the Gear window with rank diamonds on each slot and the enchants listed.
- `3-the-loop.png`: Inscription writes scrolls; Sorcery casts leave Arcane Residue; Arcana spends both, and gives back
  Echo, Living Ink (a well for Inscription) and Residue to Void.
- `4-phone.png`: portrait.

Ranks: I (Arcana 60, 100 casts), II (75, 250), III (90, 500); a cast uses 1 scroll of that rank and 3 residue.
All numbers are placeholders until balanced (`Tools/Balance`).

| Slot | Enchant | I / II / III |
|---|---|---|
| Weapon | Echo | 5 / 10 / 15% of attacks use no glyphs or arrow; melee kills heal 2 / 4 / 6% HP |
| Head | Insight | +2 / 4 / 6% combat XP |
| Cape | Haste | next monster 10 / 20 / 30% sooner |
| Amulet | Vigour | +3 / 6 / 9% max HP |
| Body | Warding | every 10th / 8th / 6th hit absorbed |
| Shield | Thorns | 5 / 10 / 15% of a hit goes back at the enemy |
| Legs | Endurance | +4 / 8 / 12% healing from food |
| Gloves | Deft Hands | +2 / 4 / 6% skilling speed |
| Boots | Wayfarer | +3 / 6 / 9% Sailing and Cartography speed |
| Ring | Fortune | +3 / 6 / 9% rare drops |

Placeholder sprites: `sprites.py` (scrolls, residue, ink); the rest is the game's art and `../arcana`'s kit.
Render: `node shot.js 2`.
