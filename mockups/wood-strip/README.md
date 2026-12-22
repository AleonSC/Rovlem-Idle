# Woodcutting's animation bar in the farm strips' style

Approved 2026-12-22 and built (`Tools/ArtGen/art/wood_strip.py`, `WorkScene.cs`; `8-closer.png` is the built art, laid out by
`built.py`: as close as Mining since the owner found `7-built.png` too zoomed out; `9-whole-trees.png`, the look now: the trees redrawn to fit under the bar's top edge). Every tree gets its own living forest at 2x pixels (it follows the time of day), progress plates and a
caption, and the tree you chop is tall, takes a deepening notch and falls on the 5th cut (as it does today).

- `1-before-after.png`, `2-every-tree.png`, `3-full-crew.png`, `4-phone.png`, `5-felling.png`, `6-moving.gif`
- `python3 mockups/wood-strip/make.py` (Pillow, numpy; about 10 s)

| Tree | Its place |
|---|---|
| Normal | a woodcutter's cabin, log piles |
| Birch | deer among white trunks |
| Oak | pigs after acorns, a mossy fallen trunk |
| Royal Oak | the old kings' arches and banners, golden motes |
| Willow | misty ponds, a swan |
| Silverbark | pale pools, moon stones |
| Maple | red gates, stone lanterns, leaves falling |
| Yew | a ruined chapel and gravestones |
| Old-Growth Yew | trunks too big for the bar, glowing fungus |
| Ironwood | crags with rust in the seams |
| Elderwood | rune stones that breathe light |
