# Farming/Cooking: Charcoal Patch and Smoke Ring

Approved 2026-12-17 and built (`Burning.RingId`, `ContentDb.CharcoalPatch`, `JewelKind.Burn`). The patch uses the
normal green sprouts until ripe. Plant **Burnt Food** in a plot like a seed: a **Charcoal Patch** (Farming 1, 8h) grows 1–3 Burnt
Food. 1 harvest in 30 also gives the **Smoke Ring**: a ring for the Cooking gear set, burn chance 25% lower. It takes the
ring slot, so it competes with the Sapphire band (10% faster). One is enough; extras just sell.

- `ring-1-field.png`: a Charcoal Patch growing and ripe, Burnt Food in the seed picker, and the rare-find card.
- `ring-2-gear.png`: the Cooking gear set's ring slot (Smoke Ring vs Gold Sapphire Band) and each dish's burn chance
  with and without the ring (Cooking 41, proficiency 1).

`charcoal_patch_*.png` and `smoke_ring.png` are placeholders from `sprites.py`; the real ones go through `Tools/ArtGen`.
Render: `node shot.js 2`.
