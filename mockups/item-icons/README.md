# Item icons in the new look (2026-12-24)

The owner asked for every item icon in the icon standard (`CONTENT_RULES.md` "Item and gear icons"), a group at a time, a sheet of each first.

| Group | Pictures (now above, new below) | State |
|---|---|---|
| 1. Weapons and armour (219) | `1-plate`, `2-leather-and-robes`, `3-bows-staves-arrows`, `4-rare-and-stealth`, `5-small` | In the game (`Tools/ArtGen/art/item_icons/`) |
| 2. Wood, ore, bars, gems, hides, cloth, Hunter's finds (88) | `6-wood-ore-bars`, `7-hides-gems-rest`, `8-small` | In the game (`Tools/ArtGen/art/item_icons/materials.py`) |
| New sets that came in with the merge of 12-24: Snakeskin, Pigskin, Shadowhide, nine robes (36), their hides (4) and fabrics (9, and Cloth again) | `9-new-leather-and-robes`, `11-small`; the fabrics in `10-fabrics` (B, folded) | In the game (`cloth.py`, `robes.py`, `materials.py`) |
| 3. Food, fish and farm goods (123) | `12-fish-and-meat`, `13-dishes-and-drinks`, `14-farm`, `15-small` | In the game (`food.py`, `farm.py`) |
| 4. Potions, philters, incense, glyphs, relics, wish orbs (55) | `16-potions-and-incense`, `17-glyphs-and-relics`, `18-small` | In the game (`potions.py`, `magic.py`) |
| 5. Jewellery, totems, lockpicks and Thieving's finds (64) | `19-jewellery`, `20-totems-and-finds`, `21-small` | In the game (`jewels.py`, `finds.py`) |
| 6. Furniture, farm animals, workplaces, boats, maps and prize ribbons (93) | `22-farm-animals`, `23-furniture`, `24-workplaces-boats-maps`, `25-ribbons`, `26-small` | In the game (`animals.py`, `furniture.py`, `places.py`, `ribbons.py`) |

**Group 2, to know**
- Logs show their tree: an oak leaf, willow leaves, a maple leaf, yew berries, iron bands, a glowing vein.
- Each ore has its own shape in the rock (nuggets, bands, a vein, crystals), not one rock in eleven colours.
- Bars carry the sign of the plate set they make: Steel's cross, Duskite's gem, Starforged's sun. Copper, iron, silver and gold are plain.
- Each gem has a cut of its own; the rings and amulets of group 5 will use the same cuts.
- Hides match the leather armour made of them.
- The sheet was drawn before the leather tiers changed: the Tanned Hide is gone (it is the Fox Pelt now, in the new sets), and Bog Hide went in as crocodile skin, to match the Crocskin Boots.

**The new sets, to know**
- Each piece keeps its shape and mark on you: the snake's fangs, the pig's snout, the moth's blue eyes, the wisp's lights. None glows (group 1's rule).
- The spider robe's bottom has a spider let down from the belt; the web on you is too fine to read at this size.
- The Fox Pelt is the old Tanned Hide.
- The first fabrics were turned down ("The fabrics look bad"): every one was a different thing and the folded ones looked like slabs. Then the cloths shared one object, drawn two ways: A, a bolt; B, folded, which the owner picked. The Harpy Feather and Phoenix Plume are feathers in both. Cloth changed with them.

**Group 3, to know**
- Every fish has an outline of its own, and every raw cut is a different cut of meat, not one shape in other colours.
- Cooked is the raw one browned, with the grill's bars; a fish keeps the colour of its fins. No plate behind it (the owner). Stews are in bowls, each its own.
- The Starfeast Platter still stands on its gold platter, as it is named for it.
- No steam and no stars floating over anything (the icon rules).
- Teas share one cup: its colour and what is on the rim tell them apart. Seeds share one pouch with the crop on it, saplings one root ball with the fruit on the tree.
- Milk is a bottle now, not a pail. Compost is a tub.

**Group 4, to know**
- A potion's stopper is what it is brewed from, so each has an outline of its own. Combat potions are round flasks, skilling ones square bottles, as before.
- Philters are cut glass on a gold foot, each bottle in the shape of what it does.
- Incense burns in one brass bowl; what stands in it differs. No smoke over it (the icon rules).
- A glyph's whole slab has its element's colour, with one big sign on it.
- The Sun Disc has rays, so it isn't a second coin. The veil hangs from a widow's hat.

**Group 5, to know**
- A gem keeps the cut it has as an item, so its colour isn't the only thing that tells two apart.
- Combat rings hold one big stone up. Skilling bands are wide, with a chip set in them. They used to look the same.
- Combat amulets are a medal of their metal, each its own shape. Skilling pendants are the stone alone on a silver or gold chain.
- Each wood's totem is a beast: a plain face, bear, a willow's drooping ears, fox, owl, ram and a gold-antlered stag. Feather totems wear feathers, bone ones a skull.
- Each lockpick has a tip of its own; from Steel up it comes with its tension wrench.
- Hunter's finds went in with group 2. Slayer's quest trophies (its charm and Mossback's tusk) are here instead.

**Group 6, to know**
- Every piece of furniture fills its frame here. The rooms of the house keep the drawings they have: there a stool must be smaller than a wardrobe.
- Rare animals have no sparkles (nothing floats, the icon rules). Each has a coat of its own and mostly one more thing: a moon, a bell, a rose, curled horns.
- A ribbon keeps its two colours and shows its monster on the button: a mask for the bandit, a paw for the cave hound, a bell for the field cow. It used to be the same gold button on all 27.
- The boards show ribbons in the icon only; in the house they hold the ones you pin.
- Every workplace shows the tools of its trade, and boats sit in the water (dry on Crafting's bench).

**Redo**: `python3 make.py` (group 6; for another group, give it that group's module, lines and `BEFORE`).
