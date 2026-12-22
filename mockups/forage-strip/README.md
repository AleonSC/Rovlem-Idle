# Foraging's animation bar in the strips' style

Approved 2026-12-22 and built (`7-built.png`: the built art at the game's own layout, `built.py`). Every plant gets its own living place at 2x pixels that follows the time of day, like Woodcutting's and
Fishing's bars. You kneel at a proper plant: five picks strip it bare part by part, each tossed over the shoulder into the
basket (which fills with the real item), then it grows back. A weed is thrown away past the basket. Hired workers have
progress plates; you have none.

- `1-before-after.png`, `2-every-plant.png`, `3-full-crew.png`, `4-phone.png`, `5-a-pick.png`, `6-moving.gif`
- `python3 mockups/forage-strip/make.py` (Pillow, numpy; about 20 s)

| Plant | Its place | What you pick |
|---|---|---|
| Flax Patch | a weaver's cottage, linen on the line | stems in bloom |
| Henhouse | the red coop, hens pecking, bales | feathers from a hen's straw |
| Berry Bush | a hedgerow lane, a fingerpost, hedgehogs | berry clusters |
| Cotton Bush | cotton rows, a cart of bales, fluff on the wind | bolls |
| Nesting Hedge | one long hedge full of begging chicks | feathers under a robin's nest |
| Marsh Herb Beds | misty pools, reeds, a heron | mint |
| Mushroom Ring | great trunks, light falling on fairy rings, a toad | red caps |
| Flax Field | a blue sea of flax, a windmill, stooks | taller flax |
| Sunfruit Bush | dry-stone terraces, straw beehives | sunfruit |
| Cliffside Nests | sea stacks, gulls, a sail | nests off the ledges |
| Glowcap Hollow | arching roots, glowing caps, spores | glowcaps that light the ground |
| Silverbark Thicket | a white wood, a white stag, leaves falling | saplings |
| Starbloom Glade | star stones, a tarn, a shooting star | starblooms |
