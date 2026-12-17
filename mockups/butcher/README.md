# Butchery mockups (Cooking)

Approved and built (`Content/ContentDb.Butchery.cs`, `Skills/Butchery.cs`). Built without the bones (the side-rate
rule caps skilling bones well below this), and with Mutton Chop 145, Pork Roast 160 and Golden Roast 335 to fit the food ladder. Butchery is a group in **Cooking**: one card per Husbandry animal. Each action uses one
animal from the bank (animals in pens stay put) and gives raw meat, bones, and for the big animals a hide. A **Meat**
group cooks the raw meat into food, 1 raw → 1 dish, like fish. Husbandry only supplies the animals (bred or bought).

- `butcher-1-butchery.png`: the Butchery group open: the animal you hold (×count), time/xp, what goes in and out, and the
  chance of **double meat**: 10% at the card's level, +0.5% per Cooking level above it, up to 30%. Rare variants always
  give double. It stacks with Chef's Gloves.
- `butcher-2-meat.png`: the Meat group: meat dishes heal a little more than the fish of the same level.

| Animal | Cooking Lv | Butcher (s / xp) | Gives | Dish | Heals | Fish at that level |
|---|---|---|---|---|---|---|
| Hen | 1 | 2.5 / 15 | 2 Raw Chicken, 1 Bones | Roast Chicken | 32 | Shrimp 28 |
| Duck | 10 | 2.8 / 24 | 2 Raw Duck, 1 Bones | Roast Duck | 50 | Perch 46 |
| Rabbit | 20 | 3.0 / 36 | 3 Raw Rabbit, 1 Bones | Rabbit Stew | 76 | Trout 70 |
| Goat | 40 | 3.5 / 70 | 4 Raw Goat, 2 Bones | Goat Curry | 130 | Salmon 120 |
| Sheep | 46 | 3.6 / 85 | 5 Raw Mutton, 2 Bones | Mutton Chop | 150 | Pike 140 |
| Pig | 54 | 3.8 / 100 | 6 Raw Pork, 2 Bones | Pork Roast | 172 | Catfish 170 |
| Cow | 60 | 4.2 / 140 | 8 Raw Beef, 3 Bones, 1 Leather Hide | Beef Steak | 196 | Glimmerfin 180 |
| Yak | 72 | 4.6 / 180 | 10 Raw Yak, 3 Bones, 1 Tanned Hide | Yak Stew | 236 | Sturgeon 220 |
| Golden Ram | 85 | 5.0 / 260 | 6 Golden Mutton, 3 Bones, 1 Golden Fleece | Golden Roast | 340 | Fish Stew 330 |

The levels match the Husbandry level each animal needs. A bought animal is never worth butchering for food (a cow costs
50,000; its 8 steaks are worth far less), so the value comes from bred surplus.

Meat, dish and cleaver sprites are placeholders drawn by `sprites.py`; real ones go through `Tools/ArtGen`.
Render: `node shot.js 2`.
