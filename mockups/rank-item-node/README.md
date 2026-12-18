# Rank-item nodes (built: B with A's ribbon and gold outline, `RankItemMark`)

A recipe that makes a workplace (Tool Chest, Mine Cart, Rowboat, Bellows, Skiff, Ship...) gets its own card look,
so it reads as "this claims a rank in another skill", not as one more item. Three designs, each in three states
(not claimed yet, ready to claim, claimed), beside a normal recipe card:

- A · Deed: brighter gold frame, light rays behind the item, a "RANK ITEM" ribbon, a "Claims" strip (skill icon,
  rank, level and a LV 40 / READY / DONE tag).
- B · Seal: the plain card with a gold-edged diamond seal (the skill's icon) and a wooden plank naming the rank.
- C · Hand-off: the art shows item → skill, and a gold bar tracks the skill's level toward the rank.

Note for the build: `SkillPanel.NodeCard` is near the method size limit; split it first.

Render: `node shot.js` → `rank-item-node.png`.
