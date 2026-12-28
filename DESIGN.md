# Lemrov: game design

What the game is and how it plays, in plain words. Where each rule lives in code: README "How the systems fit".
Numbers here are a summary: the code (`GameRules`, `ContentDb`) wins, and `Tools/Balance/run.sh` prints live rates.

## The pitch
An idle game about many skills that feed each other. Pick something to do; it repeats on its own, also while
the game is closed (up to 24 hours). Every product is used by another skill, so progress anywhere helps elsewhere.

## Pillars
- **Everything feeds something.** Gathering feeds processing, processing feeds combat and gear, combat drops feed
  everything else, and coins buy speed.
- **Offline is the same as online.** Time away runs the same rules as live play.
- **Fair XP.** Hired help brings items, not XP. Pets and rare finds roll on time spent, so buying speed doesn't make
  them come faster.
- **No dead ends.** Side sources (Sailing, Thieving) bring in other skills' materials at 50-75% of their own skill's
  rate: enough to get by, slower than training it. Bones, feathers and hides have no such limit.
- **Skilling beats monsters.** What a monster gives of logs, ore, fibres and fish follows its combat level, as a share of
  what an hour of gathering the same thing would give. Low materials are gathered at levels 1-39, mid at 40-59, high at
  60 and up. A monster drops materials around its own level or lower.

  | Monster level | Low | Mid | High |
  |---|---|---|---|
  | 1 | 50% | - | - |
  | 20 | 34% | - | - |
  | 40 | 17% | 0% | - |
  | 60 | 0% | 17% | 0% |
  | 80 | - | 34% | 13% |
  | 99 | - | 50% | 25% |

## Skills (25)
| Kind | Skills |
|---|---|
| Gathering (10) | Woodcutting, Mining, Fishing, Foraging, Hunter, Farming, Husbandry, Sailing, Thieving, Cartography |
| Processing (9) | Smithing, Cooking, Crafting, Fletching, Inscription, Herblore, Devotion, Construction, Arcana |
| Combat (5) | Melee, Archery, Sorcery, Hitpoints, Slayer |
| Other (1) | Questing (quests only) |

Levels go to 99. Every skill drops a pet. Each gathering and processing skill also has a skilling outfit (+5% XP)
and, at 99, gloves with a perk of their own. Level 99 in any skill also unlocks its mastery outfit, a free look (see Looks).

## Progression in a skill
- **Nodes**: each skill has nodes (a tree, a rock, a recipe) that open at a level.
  They come in groups (Smithing's are metals), shown as a row of small tiles in a box over the list: picture, name, and how many you've
  unlocked or the level the first opens at. A click shows that group's nodes; one is open at a time. The page opens at the group
  you're working in, which wears the skill's icon. One button folds all the cards showing to a line each, or unfolds them.
- **Proficiency**: each node levels up on its own (1-99), from the time you spend working it: 99 takes 100 hours of
  work on that node (at base speed; the same on every node, quick actions or slow). Its curve is gentler than a
  skill's: 10 takes about 3 hours, 25 about 12, 50 about 35, 75 about 66 and 92 about 90. It makes that node faster (up to −20%) and gives extra
  items on gathering nodes (+0.1% a level, +9.8% at 99) or a chance to keep the materials on recipes (+0.1% a level
  from 50, 5% at 99). The skill's level gives no extra items. A skill's overall proficiency (0-100%) is the
  proficiency earned on its nodes, each counting up to an even share of 400 hours of work, so 100% takes about 400 hours
  (less with speed boosts) in every skill, however many nodes it has, and needs every node
  (hidden places aside: one you find adds to it, up to 100%); a node's own level goes on
  to 99 past its share. It unlocks bonuses for the whole skill: more XP, speed, and extra items (+2% at 50%, +3% at 75%, +5% at 100%).
  Questing's comes from quests instead: each one you finish adds a fixed amount by its length and requirements (The Hen
  Thief 2%, Beyond the Tear 3%, The Lantern in the Reeds 4%, The Hollow Star 6%), and every unlock is Questing XP (+2% at
  5%, +3% at 25%, +5% at 40, 50 and 75%, +10% at 100%).
- **What opens when**: levels only. Every node opens at its own level, and after that its materials are the only gate: you mine ore
  to smelt bars. Nothing has to be bought or claimed first. Workers and a foreman can be hired from 60 (Thieving has no foreman), a temp worker
  from 40, farm plots and pens open at their own levels, and Sailing's skiff and ship voyages at 40 and 60. A few places also wait for a quest or
  the map.
- **Shop speed**: tools (5 metal tiers, +10% each, cost coins and bars), Encyclopedia (+5% per level, 20 levels),
  Thrift and Surplus for processing skills. Cartography's tool is a Spyglass you wear instead (see Cartography).
- **Late game (no level cap)**: once a line is finished, an endless one opens to spend late coins on. Treatise
  (after Encyclopedia or Training 20): +2% speed a level, from 1M, ×1.18 a level. Crew drills (after the fifth
  worker; not Farming): each hired worker makes +5% items a level (no XP), from 2M, ×1.25. Abundance (processing,
  after Surplus 10): +1% double output a level, from 2M, ×1.2. A first level costs about 1-5 hours of late earnings.
- **Crew**: up to 4 extra workers (each adds 1× items, no XP: your own actions give their full XP, so a crew never changes your XP per hour, clicking and thieving included; each swings on their own, so a thieving worker who
  gets caught is stunned alone and loses their own hidden Stature, not yours; at 0 they're knocked out alone), overtime shifts (+50% worker speed), and a foreman who
  keeps gathering at 25% speed on one node while you do something else (wells and skilling potions don't help a foreman: a trip uses none). On a phone held upright the scene shows
  you and one worker (Hunter: you alone), and a "+3 WORKERS" tag counts the rest (they still work).
- **Temp worker**: from level 40 until your first hire, rent one worker by the hour (+1× items, no XP) for
  15 coins × skill level an hour (675 at 45), up to 8 h booked. Like overtime, it only runs down while you train that
  skill. Hiring a worker for good replaces it and refunds what its time left cost.
- **Pace**: a recipe takes 1.25× the time needed to gather its inputs, so an hour of gathering feeds 1.25 hours of
  processing at level 1, and about 1.4 hours with every node at proficiency 99. Smelting is the exception: bars take 2.9s (copper), 5.8s (bronze and iron), then 8.65s (steel)
  rising to 13s (astralite), about as long as mining the bar's ore and coal, a
  little longer each tier. Forging anything takes 1.5x the time to smelt all its bars (a 5-bar platebody 5x a
  sword) and pays each bar's smelting XP, so every piece of a metal gives the same XP per hour.
  Cooking and Herblore are exceptions too: every dish takes the same time for its level whatever goes in it (4.9s at
  level 1, like shrimp, up to 15.2s at 99, rising fastest early), teas take 2s (Nettle) rising each tier to 4.4s
  (Starbloom), and potions take 10s at level 1 rising evenly to 30s at 95. A dish's XP goes by its level too: 21.6K an hour
  of cooking at 1, about 40K at 40 and 48K at 99.
  Leather and robes take 4s per hide or fabric (coif or hat, gloves and boots 4s, chaps or bottom 8s, body or top 12s). Charted-land
  nodes don't count when pacing a recipe (they're a bonus for exploring), unless nothing else gathers the item (mint).
- **Hours to 99**: every skill takes 250 to 500 hours, at base speed (no upgrades, crew, pets or boosts), from nothing, with
  every material gathered and made by you. Skills whose goods you use all the time sit near the top. With the materials
  already in the bank it's quicker (Crafting about 125 h, Cooking 185, Smithing 270).

  | Hours | Skills |
  |---|---|
  | 470-490 | Thieving, Farming, Husbandry (chores alone), Crafting, Smithing, Mining, Arcana |
  | 430-460 | Fishing, Herblore, Cartography, Inscription |
  | 390-420 | Sailing, Fletching, Foraging, Hunter, Cooking, Woodcutting |
  | 320-350 | Construction, Devotion, Melee |
  | 250-270 | Archery, Sorcery; Farming and Husbandry with every plot or pen full |

  Combat counts the fighting alone, on the monster that pays best: 0.23 XP a damage to the style and 0.2 to Hitpoints (Slayer 0.2 per HP of a
  poster's kill), so Hitpoints and Slayer take 295-400 h.
- **Gathering times**: a node's time follows what its item is worth for its level, not just the level. Cheap bulk
  (clay, shrimp, normal logs, sand) is quick; valuable finds (gold, mint, mushrooms, astralite) are slow. XP per action
  scales with the time, so XP per hour is unchanged. Nodes that give several items per action keep their times.

## The chains
- **Metal**: ores → bars, one per armour tier, alternating a pure metal (one ore) and an alloy (two ores, or ore and
  coal): copper 1, bronze 10 (copper + tin), iron 20, steel 30 (iron + coal), titanium 40, duskite 50 (+ coal),
  starsteel 60, starforged 70 (skyshard ore + coal), aurorite 80 (+ coal), astralite 90 (+ coal); silver 20 and gold 45
  for jewellery. Bars make gear, arrows, lockpicks and nails, and buy tools.
- **Food**: fish → cooked food (heals 28 to 460) for combat. Foraged and farmed food needs no cooking but heals a
  little less. HP never regenerates on its own: food (eaten automatically below the auto-eat line, one bite every 3 seconds in a fight, or every 1.5 with the Eat button) is how you heal, plus
  a Mint Mending potion (1% of max HP a second while it lasts) and lifesteal. No food, and you'll be knocked out sooner or later.
- **Meat**: Husbandry animals from the bank → raw meat (Cooking's Butchery) → meat dishes, each healing a little more
  than the fish of the same level (Roast Chicken 32 to Bison Roast 335).
- **Teas**: Cooking brews foraged plants and farmed herbs into teas, drunk while Thieving.
- **Archery**: logs + feathers (+ bars from bronze up, or a Hunter's fang) → arrows (Fletching); Crafting carves bows from logs or horn, Fletching strings them.
- **Sorcery**: bark → glyphs (Inscription) → spells; Crafting carves staves from logs or horn, Inscription finishes them.
- **Armour**: plate (Smithing, Melee), leather from hides (Crafting, Archery), robes from fabrics Crafting weaves
  (Sorcery). Every basic set, one every 10 levels up to 90, can be made from skilling alone: bars from Mining, hides from Hunter, fibres mostly from Foraging. Monsters
  around that level drop the same materials, slower, for players who mostly fight. One more set a style at 60 comes from a Hunter's fur, fangs and horn.
- **Totems** (Crafting): one per wood, made in one step from logs, feathers (skilling XP) or bones (combat XP) and the wood's gem. Normal +5% for 500 actions or kills, up to elderwood +20% for 2,000. Worn in two pockets. Only XP that uses a charge gets the bonus (actions, tending, plot harvests; not pen harvests, breeding, the Altar, points of interest or quest rewards), and the same goes for a skilling potion's XP.
- **Potions** (Herblore): herbs and fruit → combat or skilling potions on a belt. **Philters** (Arcana): a finished potion and glyphs → one that bends a rule instead.
- **Devotion**: burn logs with offerings for a god's blessing (a buff to a group of skills).
- **Arcana**: glyphs (Inscription) → wells that other skills drink from, and alchemy that turns cheap materials into rarer ones. With Settings → Graphics → Living light on, the backdrop is a vaulted hall at the top of a tower, always at night, as bright as Woodcutting's places (45%): a great window with a rose in its head looks out on the moon, an aurora and floating isles, over a turning rune circle whose pillar of light has a golden orrery and the five wells' glyph stones round it. A library on galleries stands to the left, a stillroom with a telescope to the right, and the marble floor mirrors it all. Books fly about, a quill writes by itself, the scrying basin shows a turning world, a great crystal pulses, violet fire dances in a brazier, an owl looks about and a cat flicks its tail. Each well is cast at its own living place, close up like Farming's chores (water gardens, a fire mountain, an elder grove, a windy cape, an observatory above the clouds), and alchemy in an open laboratory; every fifth cast finishes a job: the bed is in flower, the fire roars, the tree bears fruit, the sail is full, the orb is clear, the crate is full.

## Gathering skills
The scenes described for each skill are the landscape view. On a phone held upright, each skill page shows a simple
tall picture behind its list instead, on purpose: the layered, animated scenes (Farming's farm, Sailing's harbour and
the rest) stay landscape-only.
- **Woodcutting**: 12 trees (Normal 1 to Elderwood 90; Willow at 24, and Hickory 34, Mahogany 52 and Ebony 70, whose logs make only bows and staves), a cut every 3.25s (Normal) to 11.2s (Elderwood), about 12.8K XP an hour at Normal up to 36K at Elderwood. Bark for Inscription, bird nests. Its scene, in the farm scenes' style, shows each tree's own place (a woodcutter's cabin, deer among birches, old kings' arches, misty ponds, a ruined chapel, rune stones...) seen close up (you large in the middle, workers smaller and further back as they join), with the tree towering over you: every cut deepens the notch and shakes it, and on the 5th it falls and regrows. A plate under each hired worker fills with their own progress (you have none). It follows the time of day (dawn, day, dusk, night): the device's clock or a 24-minute game day, picked in Settings (or off). Behind the tree list is a quiet forest (with Living light on, a clearing in the pines with a waterfall and a fox asleep by a felled log, as bright as the trees' places); while you chop a tree, that tree's own place fades in there, brighter than other skills' scenes (the cards stay as dark): a woodcutter's cabin at sunrise, a birch brook with deer, a great oak with an owl and a swing, a bannered avenue to a castle, a dusk lake with a boat and swans, an archers' green with a striped tent and arrows thudding home (Hickory), silverbarks under a full moon, a stair of red gates, a jungle temple with a river pouring down its steps and macaws flying over (Mahogany), a chapel with a lit window, giant old yews with a white stag, elephants drinking at a waterhole before a huge red sun (Ebony), metal trees in a lightning storm, an elder in a rune circle under an aurora. The forest follows the time of day; the trees' places have their own hour and take a lighter tint of it. With Settings → Graphics → Living light on, they all move (smoke, water, falling leaves, lanterns, lightning, wind in the trees); off, they are stills. The birch and silverbark trunks sit under their leaves. Phones held upright keep the simple forest.
- **Mining** (the scene above shows a lantern-lit mine with the ore in the wall and a cart rolling past; a plate under each hired worker shows their seconds left): ores, coal, clay, sand, gem rocks and a few rich late rocks; a swing takes 2.9s (Copper) to 13s (Fallen Star). Each metal's rock opens at its bar's level
  (tin and iron earlier, so they wait in the bank). The Starsteel Rock also turns up sapphires (12%).
  Gem rocks give a gem every swing: amethyst 4.35s, sapphire 5.05s, emerald 5.8s, ruby 6.5s, diamond 7.2s.
  Coal isn't an ore: the Coal Rock is quick (2.9s) and cheap (3 coins) and gives the least XP per hour at its level. With Settings → Graphics → Living light on, the tunnel behind the rock list opens into a great cavern, as bright as Woodcutting's forest and the same at every hour: a pale shaft of light falls through the roof onto giant crystals in a lake that mirrors them, ore carts cross a trestle, a hoist hauls its bucket up, tiny miners work the far galleries, a canary hops in its cage, a mole looks out by the track and bats wheel in the light; the ore cart still rolls past in front.
- **Fishing**: 12 fish by water (coast, river, lake); a cast takes 3.95s (Shrimp) to 13.7s (Leviathan's Pool). The Clam Bed (52) gives clam beards instead, for Sea Silk robes, and now and then a mackerel. In its close-up scene each spot is a living water of its own that mirrors its shore and follows the time of day (Perch Pond's willows and ducks, Salmon Run's rapids and bear, Sea Bass Rocks' lighthouse, Sturgeon Falls' rainbow...). You and your workers cast, wait on the float, and when it bites the rod bends and the fish swings into a basket, full after five (then a fresh one); at the Shrimp Spot and the Clam Bed you haul up a pot. Behind the spot list is empty water until you fish; then the spot's own water (its colours, plants and fish) fades in, lit for the time of day. With Settings → Graphics → Living light on, the waters are alive, drawn in full detail and as bright as Woodcutting's places (45%): in the open water sun rays fall through the ripples past a whale and her calf, a rowing boat with a baited line and a chest of gold (on phones held upright too). Each spot's own water then fades in: the coast's reef, wreck, turtle and giant clam between the kelp; the lake's lily pads, reeds, duck and frog; the river's plunging fall, otter, willow roots and autumn leaves; the Abyssal Trench's smoking vents, whale bones, jellyfish and an anglerfish that shows when its lure lights; and Leviathan's Pool, a drowned temple with the Leviathan winding through it. Its fish swim over it. Tap the water (not a card) and bubbles come out there, wobble up and pop at the surface.
- **Foraging**: flax, cotton, feathers, raw food, and the fibres of the higher robes (Thistle Patch 28, Lotus Pond 44, Moth Cocoons 64, Nightbloom Dell 72, Rift Cocoons 90); a pick takes 4.35s (Henhouse) to 14.1s (Starbloom Glade). New plants sometimes give weeds instead, less as proficiency grows. In its close-up scene each plant has a living place of its own (a weaver's cottage by the flax, Odda's coop, fairy rings in deep woods, a sea cliff, a white stag among silverbarks...) that follows the time of day like Woodcutting's (Mining doesn't: it's underground; Starbloom Glade is always starry). You kneel at the plant with a basket on your back and a sickle. Every pick strips a fifth of the plant and flies over your shoulder into the basket, full after five (then a fresh one); weeds are thrown away past it. After five picks the plant is bare and grows back. Behind the plant list is the inside of the forager's tent: canvas lit by a lantern, herbs drying on the ridge rope, the back flap open on the dusk and baskets heaped with flax, berries, cotton, feathers, mushrooms, sunfruit, glowcaps, silverbark and starblooms. Each plant also has its own place, as detailed and as bright as Woodcutting's trees have (45%), which fades in while you forage it: a flax meadow by a thatched cottage, country lanes of berry bushes (a village spire behind), cotton (a barn and a loaded cart) and sunfruit at sunset, a blossoming hedge of nests, the henhouse yard with its cock on the roof, a mushroom ring in old woods with a hare in it, a sea of flax under a windmill, a sea cliff of nests across from a lighthouse, a marsh of pools and herbs at golden evening with a heron, a glowing hollow at night, a misty silver thicket with a stag, a starlit glade, a windy field of thistles, a temple pond of lotuses, an old wood hung with moths' cocoons, a moonlit dell of white blooms and crystal trees under the rift. Both follow the time of day. Settings → Graphics → Living light makes Woodcutting's forest come alive (light and fog, wind in the pines and grass, drifting dust and fireflies) and swaps this tent for one as detailed as Woodcutting's forest, brighter than other skills' scenes (the cards stay as dark) and with a lighter tint of the hour: stitched canvas lashed to log beams, the flap open on a low sun over pines and a path, sunbeams across the boards and a patterned round rug, a few baskets of finds with room between them, a shelf of jars and books and glowing glowcaps on a stump, while a lantern swings and flickers, herbs sway, spores rise, a robin sits on the berries, a butterfly drifts by and birds cross the sky; off by default. It brings each plant's place alive too: flax and grass ripple in the wind, bushes stir, clouds and mist drift, butterflies flutter, birds cross the sky and sunbeams breathe; the windmill turns, hens peck about the yard, lights dance round the mushroom ring as motes sink through its shaft of light, gulls wheel over the surf, glowcaps pulse as their spores rise, the heron dips to the water and dragonflies dart, silver leaves fall through the thicket's fog and a shooting star crosses the starbloom glade.
- **Hunter**: 20 beasts caught in traps, filed under the land they live in. A catch takes 5.5s (Wood Pigeon) to 44s (Rift Bison):
  slower than other gathering, but each one gives something good.
  - Meadow: Wood Pigeon 1 (feathers), Wild Hare 6 (leather hide), Red Fox 12 (fox pelt).
  - Woods: Badger 10 (thick hide, fur), Wild Boar 22 (pigskin), Musk Deer 55 (horn, musk), Great Bear 66 (fur, fangs), Shadow Panther 70 (shadowhide, fangs).
  - Marsh: Marsh Adder 18 (snakeskin, eggs), Mire Crocodile 36 (croc hide, fangs), River Beaver 45 (fur).
  - Highlands: Mountain Ram 30 (horn), Dire Wolf 60 (fangs, fur), Stoneback Lizard 62 (stony hide, amethyst), White Stag 99 (horn, musk, fur).
  - Frostwild: Snow Fox 50 (frost pelt, fur), Snow Leopard 76 (frost pelt, fur), Woolly Mammoth 80 (mammoth hide, horn), Sabrecat 88 (fangs, fur).
  - Riftlands: Rift Bison 90 (rift hide, horn).
  - Every leather tier has a beast. Hides come at 2 to 4x the rate of the monster that drops them; monsters keep theirs. Some beasts also give raw meat now and then.
  - **Bait**: each beast likes one item the game already has (a Red Fox an egg, a Great Bear raw salmon). A check box on its card, off until
    you tick it and remembered per beast, sets it out: your catches take 20% less time (the card's time turns green) and one bait lasts 5.
    Hired trappers don't use it. The scene names the beast you hunt, with its bait as a slot top right: the same switch, with
    how many you hold and a bar of catches left. When you run out, you hunt on at the normal speed. Sell all keeps a ticked beast's bait.
  - **What it makes**: horn → bows and staves worn at 30, 50 and 70 (see Combat); fangs → barbed arrows; fur → cloth (two fur make three, where two cotton make
    one; picked on Cloth's card); musk does for sage, thyme or lavender in potions and incense, one for one. Lots of one catch, and
    on the best a rare find, make nine capes, boots and gloves and three sets of armour (see Combat).
  - **Rare finds**: six beasts can give one, a gold line on the card. At base speed about one every 3 hours: Crowned Antler (Musk Deer, 1 in 540 catches),
    Dire Pelt (Dire Wolf, 450), Great Claw (Great Bear, 432), Ghost Pelt (Snow Leopard, 348); every 4 hours Sabre Tooth (Sabrecat, 554); every 5 hours
    Moonlit Antler (White Stag, 643). Each goes into one piece: the first three into the bodies of the three armour sets.
  - Hired trappers and a foreman from 60. Pet: Tuft the Lynx.
    Gloves: Trapper's Gloves (what a beast only sometimes gives comes 25% more often). Solenne's blessing (more items) covers Hunter.
  - The scene, close up like the others: you kneel behind a bush with the trap's rope while the beast creeps up to the bait; the jaws snap, it's gone in
    a puff and its hide lands in your pack, five to a pack. Each land has its own place (meadow, bear den, high crags, marsh, snowfield, the crystal lands under the rift) that follows the
    time of day, and the page behind the cards shows that land too (45%).
- **Farming**: plots in three tiers: vegetables, herbs from 40, fruit trees from 60. Plant a seed, it grows by itself,
  harvest when ripe (an empty plot's Choose a seed box lists the seeds you hold; ones above your level show locked).
  Seeds come from chores, Sift Weeds and monster drops. From the start: one free vegetable bed, plus chores on
  other farms (weeds, a wage or vegetables). The scene above shows the tier's five plots, close up, on a farm that follows the time of day
  (windmill, barn, wheat, a moving sun, moon and clouds): each has a plate reading PLANT, the time left or HARVEST, and plots you
  haven't opened are staked-out grass with the level (then the coins) they need. While you do a chore it shows that instead: each chore has its
  own spot on the farm and its own motion (weeds ripped up by the roots, a sieve shaken, a bucket hauled up the well), with each hired worker's progress on a plate. The compost bin (an icon top right of the farm scene) turns
  5 Weeds or 3 Burnt Food into 1 compost (the shop also sells it under Supplies, 15 coins each); with Auto-compost on, each planting uses one and its harvest gives 25% more.
  Sift Weeds (a chore from level 3): 5 Weeds a sift, 25% chance of a seed for a crop you can plant now (higher crops
  rarer, never a tree sapling). The Charcoal Patch (a level 1 vegetable bed, 8h) is planted with Burnt Food and gives
  1–3 Burnt Food back (compost doesn't help it); 1 harvest in 30 also gives the Smoke Ring. With Settings → Graphics → Living light on, the farm is redrawn in fine detail and lit by the sun or moon: a stone windmill on its hill, gusts running through the wheat, the scarecrow among his pumpkins, a red barn with a hayloft and a rooster vane, a silo and a timbered farmhouse, with patchwork fields and grazing cows behind. Dawn brings mist, the day hens, butterflies and a crow by the scarecrow, dusk lights the windows and the gate lantern, night an owl and fireflies; it follows the time of day by blending dawn, day, dusk and night. It shows as bright as Woodcutting's places (45%). The still farm keeps its own visitors: a cow, a crow and passing birds.
- **Husbandry**: animals in pens. Keep them fed, played with and clean; happy animals give more produce every
  10 minutes. Full needs last 12 hours (fed), 18 (fun) and 24 (clean), so tending twice a day keeps about two thirds of the produce, once a day
  about 40%. Each crop fills the fed bar by 6 and each bit of play or grooming the other two by 2; four hens eat what a fraction of one potato patch grows,
  four bison about four starwheat plots. When an animal drops under 50% happy a message says which and what it wants ("Your Hen is hungry"); the Welcome back
  report says it too, and a red tag over the pens counts them. TEND ALL, a gold ribbon over the pens, sends you round every animal in every pen, the
  unhappiest first, until all are maxed or only the crops are missing (twelve animals twice a day: about 43 minutes each time); it counts down as you go ("5 TO GO"),
  and + QUEUE beside it puts the same round in the queue. Hale warns about it when you put in your first hen. The part of an item left over goes into the next harvest (an empty slot's Choose an animal box lists the animals you hold, locked by level). An animal taken out and put back keeps its needs as they were; a new one starts at 75%. The shop sells nine: Hen, Duck, Rabbit (small pen), Goat, Sheep, Pig (medium), Cow, Yak, Bison (large, level 85). In the breeding pen a pair of one kind has a baby every 4 to 12 hours: 12 when neglected, 5 when happy, 4 when happy with every need maxed at each harvest. Taking a parent out starts the wait over. 15 babies in 100 are rare variants (never sold; 25 in 100 with one rare parent, always with two): Golden Hen, Jade Duck, Moon Rabbit, Silver Goat, Golden Ram (the Sheep's; it also grows a Golden Fleece, one every 3 hours when happy, which sells for 2,500), Rose Pig, Starry Cow, Frost Yak, White Bison. The scene
  above the pens is the pen whose tab is open, each slot a paddock with its animal living in it: the small pen is a farmyard with a duck pond,
  the medium a hill pasture, the large an open range under snowy mountains, the breeding pen a nursery among blossom with a nest. Animals wander, eat at
  their trough (as full as they are fed), get muddy and draw flies, hang their head with a bubble showing what they want when a need is under 35%, give off hearts when all three are
  85% or more, and sleep at night. The plate under each shows its happiness and three small bars (fed, fun, clean), or FEED, PLAY or GROOM when a need is under 35%
  (click to do it), MAXED, + ANIMAL (click to choose one), or the level or coins that open the slot. At a harvest the produce pops up off each animal, and a baby
  shows in the nest. The character feeds (flings
  grain from a pail), plays (flicks a feather wand) or grooms (brushes its side) to match the care picked, beside the animal; each barn chore has its own living place and motion, close up like Farming's chores (a stable yard, a hay barn, hen coops, a paddock, a sheepfold), and every fifth go finishes a job: the barrow or cart is full, the basket holds five eggs, the horse shines, the sheep is shorn.
  Behind the pens is the inside of a barn: cows at a hay rack, pigs in the mud, sheep, hens on a roost, all moving; hay
  lofts, the big door open on the yard (a dirt path, trees) and a ginger cat that dozes on one loft, crosses the shelf
  over the door to its bowl on the other (looks around, eats, licks a paw) and goes back; a swallow darts under the
  rafters. It follows the time of day: the sky in the door and windows, the light through them, the lanterns lit at night. With Settings → Graphics → Living light on, the same barn is redrawn in as much detail as Woodcutting's places and as bright (45%): grained boards and beams, straw bales, red doors on strap hinges, tools with their shadows, the yard with hills, trees, a fenced path and drifting clouds. It is lit by the doorway, by window shafts that pool on the straw and by swinging lanterns from dusk to dawn, blending dawn, day, dusk and night with the hour. Cows chew at the rack, a pig roots at the trough while a piglet trots, sheep graze, hens peck and wander, with flies, dust and moths in the light. The cat stretches when it wakes, walks, leaps, eats and washes on the same round (about 77 seconds); held upright, the barn has the cat dozing on the loft instead.
- **Sailing**: start on the quay with dock chores for a wage (Scrubbing the Deck 1, Coiling Rope 2, Topping Off the Kegs 4 (now and then a tip), Loading the Ship 6, Tarring the Hull 8; behind the list a merchant ship stays moored at a busy pier, a gangplank up to its deck, kegs and crates stacked, while a deckhand in a red cap does the chore: scrubbing on deck, coiling rope by a bollard, pouring ale into a keg, hauling a crate up on the yard's tackle, brushing tar along the hull), then crew other ships for a wage (Harbour Ferry 10, Fishing Boat 15, Merchant Ship 25), then sail your own boat for cargo from other skills. Behind the voyage list is the vessel you're working, seen from afar: idle it is moored at the harbour pier (sails furled; a town on the hill, a lighthouse on the headland, a cat on the planks). Start a voyage and it casts off, unfurls its sails and heads out; the harbour slides out as that voyage's own sea slides in (a village shore for the ferry, bird cliffs and a fishing fleet, a sea lane under a customs fort, white cliffs with an arch, unmapped mountains with a whale, a volcano isle with dolphins, a river mill and bridge, a white trade city with its great light, misty isles with pagodas and floating lanterns, a storm with tentacles and a wreck at the Edge of the Map, the star dome with its glowing crack at The Firmament) and it keeps sailing, bobbing on the swell with a wake behind it. Each voyage shows its own vessel (the ferry, fishing boat, merchant ship, your skiff or your ship). The scene and the one above the list both follow the time of day like Woodcutting's: sky, stars, the sun or moon, lanterns (the vessel's and the pier's flickering), windows and the lighthouse lit at night, its beam sweeping to and fro; gulls drift over by day, and the clouds drift slowly across (the storm's faster). With Settings → Graphics → Living light on, all of it moves: the swell and everything mirrored in it, the mill wheel, waterfalls, animals, mist, rain and lightning; off, the same places are held still. Either way the land and vessels are lit from the side the sun or moon is on, the sun, moon and clouds move across the sky on the day/night cycle with a glittering path on the water under them, and windows and lamps shimmer on the water after dark. Portrait shows the harbour or the place and vessel of the voyage you're on. The scene above the list is close up, each job in its own living place, and every job fills or finishes over five goes. On the quay you scrub grimy boards bright, coil rope into a stack, pour ale into kegs, hoist crates or tar a hull plank by plank. On someone else's deck you row the ferry past its passengers, haul nets into a crate or hoist a square sail. On a skiff voyage you sit at the tiller of your own skiff and hired workers sail theirs beside you; on a ship voyage you stand at your ship's wheel while hired sailors haul, stow, swab and keep lookout. The sails fill over the trip; when it lands a gust lifts the bow, spray flies and the real cargo piles up aboard (sea charts when charting). The shore slides past: harbour town, white cliffs, unmapped land with a whale, palm islets with dolphins, a river mill, a trade port with galleons, temple isles, a storm with tentacles, the star dome with its crack.
- **Thieving**: pickpockets, chests, break-ins, heists. With Settings → Graphics → Living light on, the alley
  behind the job list is redrawn at night in full detail and comes alive: washing and a purse sign sway, a lantern swings, a cat
  pads along the eaves, a hooded lookout waits on the roof with a rope down to an open window, eyes look out of a door's
  peephole, the watch passes at the foot of a clock tower and the wet cobbles mirror the lights. It shows as bright as
  Woodcutting's places (45%). Each job fades in its own place while you work it (PC), as detailed and as bright: the farmstead,
  the docks, the guardhouse, the market, the warehouses, a noble's estate, the bank, the barracks, the archmage's tower or the
  palace, each at night by its own lamps and torches with a life of its own (a sweeping lighthouse, a pacing guard, couples
  waltzing past a window, a gold coin turning over the bank, orbs circling the tower...). With it off, the jobs keep the alley. The scene above the list is
  its own close-up, living version of those ten places (you large in the middle, workers smaller behind), following the time of day (windows, lamps and fires light up at dusk). Pockets: you hide
  behind something, creep out, freeze when the mark looks round ("?"), lift the purse and toss it in your sack, which fills up over five
  hauls. Chests: you kneel and work the lock until the lid springs open. Break-ins: a crowbar on the shutters, each building with its own
  front. Heists: you heave the vault's wheel round. Caught: a red "!" and stars over your head. A plate under each worker fills with their
  own progress. Success is stealth against the mark's perception; mastering a
  mark makes it never fail. Each job card has a stealth bar: it fills with your stealth toward the job's perception
  ("STEALTH 88 / 161", the success chance at the right in red under 70%, gold under 85%, green above) and turns gold
  ("UNSEEN" with a closed eye and the double-loot bonus) once stealth reaches it; hovering it shows the sum. Under it,
  the Stature lost if caught. Getting caught hurts Stature (thieving's own health bar; never regenerates: only tea or a knock-out refills it). The coin skill.
  The tea you drink is chosen from a cup icon top right of the scene (like the censer and compost bin): it shows your
  Stature as a bar along its bottom and the tea's count, and pulses "!" when you drink none but hold tea.
  The first time you get caught, the cup glows bright gold with a bobbing arrow pointing at it; that stays (across
  sessions) until you click the cup once.
  Marks that carry metal drop its ore (at about 62% of Mining's rate) and only rarely a finished bar.
  Stealth needed follows a curve: level and proficiency alone master the early and mid jobs (only ever doing the
  Farmer reaches 100% around level 55), while the top jobs need nearly a full set of stealth gear even at 99.
  **Stealth gear**: rare finds from marks, chests and break-ins (one of each), at least one for every gear slot (Burlap
  Hood +1 ... Shadow Key +8, 14 in all). It only counts while worn in your Thieving gear set (pocket items in a pocket),
  equipped from the bank or the Gear window, and needs the Thieving level of the job that drops it.
- **Cartography**: survey a 60×45 world map tile by tile. The first map (Homeland, 20×15, with town) sits in its
  middle; fog hides everything you haven't reached, and charting a tile lifts it 3 tiles around. Past Homeland the land
  goes on with no border: a tile there needs Cartography 40 + 2 per step from Homeland's edge (and at least its terrain's
  level), so it takes more surveys too. The map opens fitted to Homeland: drag to move, scroll or pinch to zoom, a
  button brings Homeland back; a minimap (bottom right) shows the whole world. The header counts land charted ("171 / ?":
  how much there is stays a mystery) and sea charted. Eleven tiles hide a surprise: charting that
  exact tile turns up a special place to work in another skill (three each in Woodcutting and Mining, two each in Foraging and
  Thieving, one in Fishing). Nothing names it or hints at it before it's found; the tile just takes 25% more surveys than the land
  around it. Five of them have a twist: the **Wild Hive** (Foraging 22: honeycomb, a food; its bees calm down, so it gets 5% faster
  every minute you stay, up to 25%, and leaving starts that over), the **Smuggler's Stash** (Thieving 45: a break-in nobody guards, so
  you're never caught, but it pays about half; stealth adds nothing), **Driftwood Cove** (Woodcutting 62: every tide brings 1-2 logs of
  any kind up to Yew), the **Crystal Geode** (Mining 62: any of the five gems) and **the Dragon's Hoard** (Thieving 88: a
  heist that pays close to the Royal Treasury's rate, but being caught costs a full minute's stun and hits up to 310). Points of
  interest give one-time rewards (the Abandoned Shack teaches Construction; the Old Barn is in the forest east of
  camp, Homeland tile 12,11, Cartography 10). Each is drawn on the map as a place of its own once its tile is charted,
  with a small gold sign in the corner until it's explored. Makes parchment from bark and draws treasure
  maps, scouting reports and sea charts on it.
  **Combat's areas** are on the map too, for looks only: a landmark each, further out as they get harder (the Training Yard
  beside town, the Deep Quarry and Hollow Marsh in the far west, Frostreach, Drake's Spire and the Astral Rift on the northern
  continent). Once an area is open in Combat, its name stands by it and a dotted trail leads there from the one before (gold on
  land, white over water). The map never opens an area or starts a fight.
  The map is the whole page (no list of lands): click a tile and a drawer on the right shows its land, any
  hidden place found there and a big Survey / Explore button; click it again to survey. Until you first click a tile you can
  survey, one glows with "Click this tile" over it; after that it never shows again. While that tile is being surveyed, a click
  anywhere on the drawer works faster. The Map table (parchment from bark,
  2 from Birch Bark or 4 from Inscription Bark, at level 25; then treasure maps (25, 2 parchment), scouting reports (30, 1 parchment
  makes 2) and sea charts (40, 2 parchment), no glyphs) opens from a MAP TABLE button in the header. A tile queue lines up tiles to chart in order,
  across lands (up to 40); once it's done, Auto explore carries on as usual (on: the nearest tile; off: stop). Both are small
  buttons in the map's top left corner, AUTO and QUEUE.
  **Shop**: the Spyglass is gear, not a tool upgrade: five tiers (Bronze 10, Iron 20, Steel 40, Duskite 60, Starsteel
  80; the tools' coins and bars), sold on the shop's Gear shelf and worn in the weapon slot of the Cartography gear set.
  Only the worn one counts: Bronze +10% speed and 3% fewer surveys to chart a tile, up to Starsteel +50% and 15%
  fewer. Buying a better one puts it straight on. Under Upgrades: Signal Flags (level 20, 5 levels, from 8K ×1.6:
  points of interest need 8% fewer surveys a level), Drafting Table (25, 10 levels, from 6K ×1.6: +2.5% a level that
  a Map table draw makes two) and Fixative Ink (25, 10 levels, from 5K ×1.6: +2% a level to keep a draw's materials).
  XP per survey and per draw is unchanged.
  **The sea** is charted by Sailing (Chart the Waters, Sailing 40: 5s, 27 XP, 3-8 coins, no cargo): sea
  next to charted land or water gets a blue edge on the map; click it to set sail. A skiff works the near waters (2 tiles
  of land); the deep sea needs a ship, Sailing 60. Reaching land you can't walk to is a **landfall** ("Land
  sighted to the south!"): Cartography can then survey that island.
  **The edge of the world** (a flat-earth joke): an ice wall rings the whole map, just outside it, and past it lies the
  firmament, a starry glass dome. Fog hides both until the map's border near them is charted; the camera can pan out
  over them, and zoomed right out they fill the screen to its edges. Click the wall: the drawer shows The Ice Wall (THE EDGE, LV ?, SURVEYS 0 / ?) and SURVEY ANYWAY tries it
  (Cartography 70; open once anything on the map's border is charted; 8s, 64 XP, 10-18 coins). It never
  charts. Each try you say something in a speech bubble over the pennant (a new line each time, never the same twice
  running; a toast when the map isn't on screen). The first try gives a Suspiciously Flat Pebble and the Edge of the
  World achievement. One gap, The Crack (east wall, rows 20-23), lets the sea run through into the sky: once the sea
  there is charted, your ship can sail into The Firmament (Sailing 60, a voyage that also shows in
  Sailing's list; 8s, 60 XP, 8-18 coins, no cargo or sea charts). The first voyage gives a Chip of Firmament and the
  Solid, Rude achievement. Either item also turns up now and then (1 in 200) on later tries.

## Processing skills
- **Smithing**: bars, then gear, lockpicks, nails (for Construction: Copper 5, Bronze 15, Iron 20, Steel 35; five from a bar), lockpicks (for Thieving's chests: Copper 4, Bronze 13, Iron 23, Steel 33, Duskite 53, Starsteel 73). Every metal's gear sits 2-8 levels after its bar (astralite 92-98, its platebody 99), and nothing needs a bar you can't smelt yet. You work in one living forge that follows the time of day, over running lava: at a furnace the ore melts, is poured and the bar is stacked on a pallet; at an anvil a white-hot bar is beaten into the item's shape as it cools, then hops into a crate (five fill either). Behind the recipe list are the lava works under the forge: a lava fall feeds a river, and a paddle wheel in it drives a chain of buckets up a shaft to your furnace (the river flows, the falls pour, the wheel turns, the buckets climb and embers drift up off the lava) in the scene above (it follows your furnace when hired smiths move it). The forge in the scene has shelves of bars and candles high on its walls and a vent in the floor glowing with the lava below; no hearth, as each smith works at their own furnace. With Settings → Graphics → Living light on, the lava works are redrawn in full detail, lit by the lava itself:
  every slab of rock is lit on the side facing it, two falls break over ledges and steam, dark crust drifts on the river, veins throb,
  full buckets glow as they climb, embers rise and arches show a deeper cavern with falls far off. On the bank are a quay with metal bars,
  a crucible, lanterns, obsidian and a basking salamander. It still slides under your furnace and shows as bright as Woodcutting's places
  (45%). In portrait the lava works stand upright.
- **Cooking**: fish, crops, eggs and milk into food; herbs into teas. With Settings → Graphics → Living light on, the pantry is redrawn close up and lit by the hour, from dawn to candlelit night: two walnut dressers of fruit in jars, cheeses, wine and bread, each lit from the window's or a candle's side. The round window looks out on a garden and a cottage, candles and lanterns flicker, herbs, garlic and a ham sway on a rail, a pie steams on the tiled counter under the window's beam (dust drifting in it) and a mouse runs out for a bite of cheese. It shows as bright as Woodcutting's places (45%), in portrait too. In portrait the pantry, the crafting workshop, the farm and the barn have their own upright living scenes, as the other living skills do. Meals (dishes of more than one thing) sell for
  about 3x their ingredients. Egg and milk dishes: Omelette 25, Custard 42, Cheese 48, Fish Pie 52; the Pig's truffles bake into Truffle Pie 57. Dishes can burn into Burnt Food (one item for every dish;
  half XP, ingredients lost): 30% at the recipe's level, gone 25 levels later or at recipe proficiency 51 (the two
  add up). Teas never burn. Burnt Food is a small offering to Morvaine and goes in Farming's compost bin. The Smoke
  Ring (grown in a Charcoal Patch) worn in the Cooking gear set's ring slot makes dishes burn 25% less often; it
  takes the slot a Sapphire band (speed) would.
  Butchery: one animal from the bank (never one in a pen) → raw meat and bones at the animal's Husbandry level (Hen 2 Raw
  Chicken + 1 Bones ... Yak 10 Raw Yak + 3 Bones; Pig, Cow, Yak and Bison also give a hide). The meat comes double 10% of the
  time at the recipe's level, +0.5% a Cooking level, up to 30%; a rare variant gives double everything. Butchering
  never burns; the meat dishes can.
  The scene above the recipes is one living inn kitchen for them all, following the time of day; only the station changes:
  a pan on the range, a cauldron, a brick oven, a tea table or a butcher's block. The food, in
  proportion to the cook (a dish is about a head and a half wide), cooks as the action runs, then hops onto a serving table that five dishes fill; a burnt one goes up in black smoke. Behind the list is a close-up of a fancy pantry wall (no floor): walnut
  shelves of preserves, wine, cheese and bread either side of bare wallpaper, with only the window between them, kept
  as dark and calm as the forest and the mine so the cards read over it. One small round window high up follows the
  time of day: its sky, the sun or moon crossing it, and the single ray of light it casts, which swings with it; the
  room dims a little at night.
- **Crafting**: uses what others leave over: totems, bows and staves, leather and robes, jewellery.
  The scene above the recipes is one living workshop for them all: the piece takes shape on the bench and hops into a crate.
  Thread spins from flax, or two from each of Husbandry's wool. With Settings → Graphics → Living light on, the
  workshop is redrawn in full detail and follows the time of day, as bright as Woodcutting's places (45%): the lantern swings
  on its chain and the shadows swing with it, the candles flicker, the spinning wheel turns with its treadle, herbs sway and
  dust hangs in the window's beams. Outside are fields, a cottage and a turning windmill under drifting clouds, with stars at
  night; a moth circles the lantern after dark. The cat still wanders about, and naps on its own cushion.
- **Fletching**: strings bows, makes 8 tiers of arrows and, from a Hunter's fangs, barbed ones (60, 75, 90). The scene above the recipes is one living bowyer's workshop, open onto an archery range: each bow is strung and bent, each arrow shaved, feathered and tipped, and a rack or barrel fills over five. With Settings → Graphics → Living light on, the page's backdrop is a bowyer's workshop on a bright afternoon, whatever the game's hour, as bright as Woodcutting's places (45%): sun slants through a window onto the floor with dust drifting in it, trees sway and a robin looks about over the archery range outside, bows of five woods hang on a rack, feathers sway on a drying line (one now and then drifts down), a copper glue pot steams over glowing coals and a lantern swings from the beam.
- **Inscription**: basic glyphs from bark (5 from Birch Bark, 10 from Inscription Bark), combination glyphs from two basics, top glyphs
  from two combinations (2 of each and a Silverbark make 10); finishes staves. An hour of Sorcery uses glyphs that take 1 to 2 hours
  to gather and write, about the same as an hour of Archery's arrows. Its scene, in the farm scenes' style, is one tower library for every recipe that follows the
  time of day: a star gate with a galaxy turning in it, a rune circle glowing in the floor, floating candles and crystals,
  writing flowing through the air, books that reshelve themselves and an owl. You conduct with open hands: the piece hangs
  over an altar in a magic circle of its own colour, the glyphs it uses circling it, and a quill writes on it by itself.
  Done, a pillar of light takes it into a case that five fill. Behind the list is a mystical library: bookshelves floor
  to ceiling, tall windows, books flying across. There only the windows follow the time of day: their sky, the sun or moon
  arcing across them, and the light rays they cast, which swing with it.
  With Settings → Graphics → Living light on, the library is redrawn in full detail and follows the time of day, as bright as
  Woodcutting's places (45%): every book is drawn on carved shelves among glyphs, scrolls, crystals and globes, and the windows,
  the floating candles and the grimoire light them and throw their shadows. The windows, each with a rune in coloured glass, look
  out on one valley (a waterfall, a castle over a lake, a town), so one sun or moon crosses them. Books flap across the room, one
  leaves its shelf, flies a round and puts itself back, the grimoire floats over the rug turning its pages while runes rise off
  the turning ring, a quill writes by itself at a desk, and an owl looks about. Upright phones get their own room with one window
  (no desk).
- **Herblore**: 14 potions, brewed at six living places that follow the time of day (cottage, charcoal burners, deep wood, physic garden, sun terraces, moon circle): the recipe's herbs go in, you stir, dip a flask and set it on a rack that five fill; one combat and one skilling slot, a dose used per action or attack; with Auto-drink on, the next is drunk from the bank when one runs out. With Settings → Graphics → Living light on, the backdrop is an apothecary's cellar under a stone vault, as bright as Woodcutting's places (45%): the cauldron bubbles green over a crackling fire under a copper hood, steam curls, herbs sway, potions glow on the shelves, the still drips, clouds cross the moon over a garden and a lamplit glasshouse, spores drift out of a glowing mushroom grotto, the wet floor mirrors it all and Bubbles the toad blinks. While you brew, the ladle stirs itself, the brew turns green, violet and gold, five ingredients circle over the pot, a ring of runes turns round it, sparks wind up into the hood and the brew's light tints the room.
- **Devotion**: choose one of 7 gods as patron. Burning their offerings fills favor (fades over time); at 25/50/100%
  their blessing works in part or in full. Extras: relics, incense (one stick in the censer, lasting 25-30 Devotion actions; making incense doesn't count), and an altar where Husbandry animals start a Rite
  (full blessing for hours). The temple behind the pyres is bare grey stone with a blank statue until you choose a
  patron; then it takes their colours and light, the window shows their sky, the statue becomes them (glowing softly
  in their light) and their things fill the hall (Solenne's wheat, Aurel's gold balance, Meridane's nets and water, Varkhul's anvil and chains,
  Pellwick's dice and lanterns, Korrath's banners and spears, Morvaine's veils and grave-candles). The statues are
  carved in detail (faces, hands, robes with folds, the things they hold). With Settings → Graphics → Living light
  on, the temple is redrawn in full detail, as bright as Woodcutting's places (45%): arches between carved pillars,
  stained glass round the window, offerings and candles on the altar, all lit by the window's light and the braziers'
  flickering fires, which throw shadows and shine in the floor. Dust drifts, the hangings sway, smoke curls up, and
  each god adds their own: Solenne's sunflowers, butterflies and drifting chaff; Aurel's treasure chest, glinting coins and
  tipping scales; Meridane's coral, fish and rippling water light; Varkhul's tool racks, glowing cracks and embers;
  Pellwick's masks, lanterns, spinning coin and black cat; Korrath's drums, helms and streaming banners; Morvaine's
  urns, raven, cold candles and falling ash. With no patron there's ivy, rubble and a robin in a cold brazier.
  The scene above the list is your patron's living shrine at the time of day (a forgotten one in the woods before you choose). Five burns finish a rite: each lays a log and throws on the offering, which flashes in the god's colour, the fire grows, and on the fifth their sign rises from it before it burns down. Incense is made at a bench there, five to a bowl.
- **Construction**: mostly cosmetic. **Learned at the Abandoned Shack**: until then the skill shows
  LOCKED in the sidebar ("Found on the map"), its page says where to find it (Open Cartography), and Home is
  hidden from the sidebar's Activity section until then. The shack is a Cartography point of interest on the fields
  north-west of camp (tile 7,10, Cartography 5; Hale mentions it at the end of the tutorial). Exploring it (reward:
  Learn Construction, a home, 300 coins, 20 Planks) plays the NEW SKILL moment and makes the shack your Home, in ruins
  (holes in the floor, gaps in the walls, a hole in the roof, an empty doorway). Its first four recipes are one-time
  repairs, in order: Mend the floor (Lv 1, 6 Planks), Patch the walls (3, 10 Planks), Fix the roof (6, 8 Planks + 15
  Bronze Nails), Hang a new door (9, 12 Planks + 6 Bronze Nails); each shows on the shack when done, and the action
  stops after it. Planks can be sawn meanwhile; furniture recipes and furnishing wait for all four, then the shack
  is the Hall. Saves that already had Construction XP or furniture placed keep their house (claimed and repaired).
  With Settings → Graphics → Living light on, the backdrop is a building site that grows with your level, in a valley with
  a lake, snowy peaks, a village and a windmill: an ivied ruin at 1, the footings at 10, the timber frame at 20, walls going in at
  35, the roof at 50, the finished house and its garden at 65, a workshop wing, fence and well at 80 and a manor with a flagged
  tower at 99. The time of day moves on with it, from a misty dawn over the ruin to a starry dusk at the manor, whatever the
  game's hour. It shows as bright as Woodcutting's places (45%). Builders hammer and saw and a treadwheel crane lifts beams,
  stone, then tiles while it's going up; then the chimney smokes, hens peck, a cat sleeps, the windows glow and the flag waves.
  The scene above the list is one builder's yard in the open air at the time of day (a brick kiln, sawyers, a lumber rack, a tent
  and fire, Mortar the Badger digging), with your own house going up behind you at those same eight levels. Planks are sawn off a log,
  bricks moulded, glass rolled out as it cools, furniture and repairs framed and boarded, hearths laid course by course, paintings,
  the statue and the rug coloured in; each takes shape in five steps from the item's own look, then hops onto a pile or a hand cart
  (five fill either; a repair leaves none).
  Then it builds planks (from logs), bricks, glass
  panes and furniture (with Smithing's nails; Lv 1 Wooden Stool ... Lv 99 Golden Statue) from other skills' materials. Furniture goes in
  your **Home** (top bar house icon; in portrait a More tile; open any time): your house cut open on its hill, in a window as big as the
  Cartography map. Drag to look around, scroll or pinch to zoom, from one room to the whole house. Its four rooms are 17
  columns wide, with 6 rows of wall and 7 of floor, so pieces stand in front of and behind one another. Your character lives there: they walk in when you open a room, wander about, and stop to watch the
  pointer while it's over the room; they also hurry out of the way of the piece you're placing. The Hall is open from the start; an Oak Door (16) opens the Workshop, a Trapdoor (30) the Cellar, a
  Staircase (50) Upstairs. **Furnish** (or a click on any piece) opens a side window, like the map's: what's picked at the top, the
  list of furniture below (yours first, then what you can build, then what needs a higher level). Drag a piece into a
  room, or click it and then a spot (green fits, red doesn't); drag a placed piece to move it, or click it to move, flip
  or take it down (back to the bank, free). Missing pieces are built from there too: it starts Construction, which
  carries on until stopped. A locked room shows the door it needs. Displays give effects: a **Ribbon Board** (25, 3 pegs;
  Grand Ribbon Board 60, 6 pegs) holds monster ribbons. Every monster drops its own ribbon (1 in 500 kills, once);
  hung at home it gives +5% damage against that monster (the Carpenter's Gloves raise it by half). **Decor** (tabs in the same side window): wallpapers (Whitewash 5,000, Green Stripes
  15,000, Red Damask 40,000, Oak Panelling 80,000, Marble 200,000, Gilded 500,000) and floors (Flagstones 5,000,
  Checker Tiles 20,000, Parquet 60,000, Marble 150,000, Royal Carpet 300,000), bought once with coins, then used in any
  room for free (or the room's own put back). Looks only.

### Arcana (utility magic)
Non-combat magic; Sorcery is the combat one. Spells cost glyphs. Three groups:
- **Wells**: each cast adds to a big store for another skill (shown as a small well button on that skill's scene).
  The skill drinks from it while it works, offline too.
  | Spell | Lv | Glyphs | Per cast | Cap | Effect while it holds |
  |---|---|---|---|---|---|
  | Hydrate Plots | 1 | 1 Water | 20 | 6,000 | crops grow 20% faster, +10% harvest; each growing plot drinks 1 a minute |
  | Kindle the Forge | 20 | Fire + coal | 10 | 3,000 | Smithing 10% faster; 1 per action |
  | Quicken Roots | 28 | Mud | 8 | 2,000 | herbs and trees grow 15% faster |
  | Fair Winds | 30 | 2 Air | 5 | 1,500 | Sailing 15% faster; 1 per action |
  | Scrying | 45 | Storm | 6 | 1,200 | surveys 15% faster; 1 per survey |
  A full store stops the cast.
- **Alchemy**: pick a recipe and idle it: Copper → Tin (20), Sand → Glass (22), Logs → Coal (25), Bones → Compost (28),
  Iron → Silver (45), Silver → Gold (55). Each costs more than it gives in coins: it trades coins for time.
- **Philters**: a finished Herblore potion and glyphs → a philter for the same two belt slots (a potion or a philter, never
  both). It loses the potion's boost and bends a rule instead. Time and XP as a potion of its level; sells for a quarter more
  than what goes in. Hired workers use no doses.
  | Philter | Lv | Slot | Made from | What it does | Doses |
  |---|---|---|---|---|---|
  | Storm | 57 | combat | Lavender Focus + 4 Storm | what a killing blow has left over strikes the next monster | 300 |
  | Mist | 64 | combat | Barkskin Tonic + 4 Steam | 1 in 8 enemy attacks passes through you | 300 |
  | Mirror | 70 | skilling | Thyme Haste + 5 Smoke | after every 11 actions your reflection does a 12th: no time, materials or dose (XP and loot, no pet roll) | 200 |
  | Midas | 77 | skilling | Moonleaf Fortune + 5 Magma | what you and your workers gather also pays 20% of its price in coins | 200 |
  | Void | 84 | combat | Glowcap Fury + 4 Void | monsters fall at 10% HP (a kill gives the same XP) | 400 |
  | Star | 92 | skilling | Starfruit Swiftness + 4 Soul | pets, wish orbs and drops under 5% are 25% likelier while you work | 300 |
- Pet: Glimmer the Moon Moth. Outfit: Arcanist. Gloves: Arcanist's Gloves (each cast fills 25% more).

## Combat
- **Idle fights**: pick a monster; you attack, it attacks, food is eaten below 40% HP.
- **HP**: 100 at Hitpoints 1, +10 a level (1,080 at 99). Monster max hits (by monster level) and food heals (by size) are scaled to match the old balance.
- **Styles**: the weapon picks it. Melee (sword), Archery (bow, uses arrows), Sorcery (staff, uses glyphs). Damage per
  second is about the same. Each monster is weak to one style (+15%).
- **Tier 0 weapons**: Oddly-Shaped Bow (a slingshot, Archery), The Stick You Found As A Kid (a wand, Sorcery), Undeniably Legendary Heroic Item (a wooden sword, Melee). Worn at 1, never crafted: rare
  drops (2%) from the Training Yard dummies (Wooden, Armoured and Straw Dummy), one of each at most. The bow and stick use no arrows or glyphs, and get no ammo bonus, so they hit weaker than the crude bow and staff with ammo.
- **Training supplies** (shop only; bought with coins, never made or dropped; consumables in the Supplies tab, gear in
  its style's Gear shelf on the Skills tab): rations in the Hitpoints
  section (Hardtack, Trail Biscuit, Trail Ration, Field Ration, Soldier's Ration: heal 10/20/30/40/50, 2/4/6/8/10
  coins); Training Arrows (Archery, max hit +2, accuracy +2, 2 coins) and Training Glyphs (Sorcery, 2 coins), cast as
  Training Bolt (level 1, max hit +2, accuracy +2), both below the first crafted tier, so wooden arrows and Air Bolt win
  when you have them; a Training Sword (Melee, accuracy 6, max hit 3: between the wooden sword and copper, 15 coins);
  and a training armour set per style (plate for Melee, leather for Archery, robes for Sorcery: head 10, body 25, legs 15
  coins), each piece about half its tier 1 piece's bonuses, with no armour tier (it counts as none). Each set has its
  own look: a quilted padded cap, jacket and trousers (Melee), a headband, target vest and leg wraps (Archery), and a
  novice's floppy cap, patched smock and baggy trousers (Sorcery). Gear starts at ×1, other supplies at ×10 (any amount can be picked).
- **Gear**: 11 slots (weapon, shield, head, body, legs, gloves, boots, cape, amulet, ring, ammo), plus 2 pockets for totems and pocket items. Plate, swords, leather, robes, bows and staves come in a tier every 10 levels (1 to
  90), each armour set in five pieces: head, body, legs, gloves (plate's are gauntlets) and boots; the Astral Bow and Staff are worn at 95. Every basic tier
  can be made from skilling alone. Style armour adds attack only for its style; defence always counts and
  soaks a share of each hit. Each skill keeps its own gear in 3 loadouts, put on when you start it (the top-bar Gear button opens on the shown skill's
  loadouts, else on the last skill you visited or put gear into); combat has 3 per
  style (Melee, Archery, Sorcery), and a style's loadouts only take that style's weapons. In the bank, Equip opens on the gear's own style set (a bow or leather on
  Archery, a sword or plate on Melee, a staff or robes on Sorcery). The Combat panel, top to bottom:
  a header like a skill page's for the style you fight with (its level, XP bar and proficiency), the fight scene (you wear
  your equipped weapon, helmet, body, legs, shield, cape, boots and gloves, your outfit hidden under them, and every tier has its own shape; in armour without its gloves or boots your hands are bare and your shoes plain brown; with a sword you stand on guard,
  blade up and shield out front, raise it over your head and chop down, the shield swinging back as you turn and up to block when hit; your
  the enemy is drawn to its size, from a chicken or a goblin about as tall as you to giants and titans twice your height, with its own wind-up, blow,
  flinch and death; the drake's fire and the Hollow Star's beam reach you from where they stand; your
  nameplate at its top left: HP with the eat line and swing, then your food and an Eat button that eats one now), then the loadout bar: one bar of four (Rotation, Style, Food,
  Gear), each showing what's set (e.g. "Melee · Cautious", "+25% def") and opening its popup (the rotation; Melee/Archery/
  Sorcery, stance or spell and skill tree; food; the style's loadouts, pick from the bank per slot). It comes out from under the
  scene, and the pack button at the scene's bottom left puts it away or takes it out; it starts out, and is out again when the game reloads. Then the
  Areas and Dungeons tabs, centred, with your Slayer task at the right; the route from town in one sideways row (a locked area
  shows its kills, "14 / 20 kills", and a small bar once you've started), which is how you pick an area: click one and its monsters slide out from under the route in a box of
  their own, headed by the area's name and flavour (and why it's locked); click it again and they go back in; click another and they swap. Behind them
  stands the picked area itself, as bright as Woodcutting's places (45%) and moving with Settings → Graphics → Living light on: recruits spar in
  the Training Yard, an egg hatches at Wyvern Crags, a frost giant walks behind Frostreach's peaks (phones held upright see
  each place in a tall scene of its own). Monster
  cards: the LV tag on the icon's top edge, the armour tier it suggests ("TIER 2") on its bottom edge (dim gold: your
  armour is enough; bright gold: 1 tier behind; red: 2+ behind; none on monsters that need no armour), HP / ATK / DEF / XP-per-kill chips, a "tale of the tape" (YOU · VS · IT: hit
  chance, damage and speed for both sides, a gold gem on the side with the edge), the monster's HP while you fight it,
  then the Loot box across the card, and Fight (Retreat while fighting) with "+ Queue" beside it. No time-per-kill estimate.
- **Bows and staves, tier by tier** (Archery and Sorcery; 8 logs each, with feathers for a bow or bones for a staff): one wood a tier. Woodcutting fells it; a monster around that
  level drops some of the logs too. Bows are carved at the tree's level (from 5) and strung by Fletching, staves 2 levels later and finished with glyphs by Inscription.

  | Tier (worn at) | Wood | Tree | Monster | A staff's glyphs |
  |---|---|---|---|---|
  | 1 (1) | Wooden | 1 | the Wooden Dummy | 10 Air |
  | 2 (10) | Oak | 15 | Bandit (11) | 10 Earth |
  | 3 (20) | Willow | 24 | Skeleton (22) | 10 Fire |
  | 4 (30) | Hickory | 34 | Troll (34) | 10 Mud |
  | 5 (40) | Maple | 45 | Wyvern (49) | 10 Storm |
  | 6 (50) | Mahogany | 52 | Harpy (54) | 10 Smoke |
  | 7 (60) | Yew | 60 | Wraith (66) | 10 Magma |
  | 8 (70) | Ebony | 70 | Will-o'-Wisp (71) | 14 Magma |
  | 9 (80) | Ironwood | 75 | Frost Giant (78), Phoenix (88) | 8 Void |
  | 10 (90) | Elderwood | 90 | Elder Drake (89), Rift Stalker (93) | 8 Soul |

  Swords take 1 to 10's metals the same way; Starforged's Skyshard Ore comes from Mining and, a little, from the Frost Giant.
- **Horn weapons** (Hunter): the Horn, Titanhorn and Starhorn Bow and Staff, worn at 30, 50 and 70, take 60, 150 and 300 horn. The same bonuses as
  the Hickory, Mahogany and Ebony ones, for far more work; 10%, 15% or 20% of their attacks use no arrow or glyphs.
- **Barbed arrows** (Hunter's fangs, 60, 75 and 90): hit softer than the metal arrow of their level, but each hit bleeds for 4% of its damage more over
  3s. A bow fires the best arrow you hold; click one in the Gear popup to fire that one while it lasts, and again to go back.
- **Capes, boots and gloves** (Crafting's Hunting Gear, from a Hunter's catch): no stats, one effect each, for any style. Half an hour to 2.5 hours of
  hunting a piece.

  | Wear | Piece | Crafting | Made from | Effect |
  |---:|---|---:|---|---|
  | 10 | Harefoot Boots | 18 | 120 Leather Hide | the next monster comes 1s sooner |
  | 20 | Foxtail Cape | 28 | 150 Fox Pelt, 60 Leather Hide | 3% double loot |
  | 20 | Boar-Tusk Gloves | 29 | 150 Pigskin, 50 Fox Pelt | your first hit on each monster does +50% |
  | 40 | Mirecroc Boots | 48 | 200 Croc Hide, 15 Fang | 4% less damage taken |
  | 40 | Ramhorn Gloves | 49 | 250 Horn, 100 Pigskin, 10 Titanium Bars | +2% critical chance |
  | 60 | Golden Fleece Mantle | 68 | 1,000 Fur, 1 Golden Fleece | 8% double loot |
  | 70 | Frostpaw Boots | 78 | 200 Frost Pelt, 300 Fur, 10 Starforged Bars, 1 Ghost Pelt | monsters attack 6% slower (not in Cautious) |
  | 80 | Sabreclaw Gloves | 88 | 800 Fang, 300 Fur, 10 Starforged Bars, 1 Sabre Tooth | hits bleed for 5% more |
  | 90 | White Stag Cloak | 95 | 1,500 Horn, 400 Fur, 250 Musk, 1 Moonlit Antler | heals 2% of the damage you deal |
- **Combat style pages** (Melee, Archery, Sorcery): one window with Abilities / Skill tree tabs, on a slightly
  see-through card. The Abilities tab fits one screen: the rotation strip, then the **ability chain**, one sideways row
  (‹ › to slide it) of every unlock in proficiency order, the style's abilities and the rotation slots that open at 20,
  50 and 90, joined by a gold line through ◆ nodes ("P 25") that fills as proficiency climbs. It opens slid to the next
  unlock, which has a blue edge and a progress bar. Dragging an ability: its icon lifts as a gold tile that leans as it
  moves with a ◆ trail; open slots pulse; near a slot the tile is pulled in and the slot grows, glows and spins a ring;
  dropped in, the icon slams into place with a flash, a ring and a burst of ◆ sparks. Dragged off the strip it puffs
  to dust; dropped anywhere else it springs back. A locked ability's icon shakes. Behind it (and behind the Hitpoints page) an abstract looping backdrop, not a place: Melee's
  crossed swords clash (sparks, shockwaves, slashes, embers); Sorcery's magic circle of runes turns (stars, orbiting
  motes); Archery's arrows of light strike a target (wind, leaves); Hitpoints' pixel heart beats over a heart-monitor
  trace (blood cells). 4 s loops.
- **Combat skill trees**: one per style, 9 talents, a point every 3 levels; free to reset. Drawn as a tree: the style's
  icon splits into 3 branches; click a talent to see it, + Rank spends a point. A **side node** is a
  diamond hanging off a talent: Archery's Recover Arrows (beside Scavenger) and Sorcery's Spare Glyphs (beside Transmute) let 14% of shots or casts
  a rank cost nothing, 70% at rank 5; with a horn weapon or the Staghorn set 90% at most. Empty sockets mark where more may go later.
- **Hitpoints page**: its **Survival tree**, in the same place and size as the style trees. A Vitals button at the tree's
  top left opens a popup (HP with the auto-eat line, the after-kill eat line, damage taken, food healing, auto-eat line,
  knock-out time, share of combat level; base values, the tree's bonus in green). The tree has the same
  look and rules as the style trees (a point every 3 Hitpoints levels), but always on, whatever style you fight with.
  Endurance: Thick Hide (+3% max HP), Hardy (−2% damage taken), Last Stand (−6% damage taken under 25% HP). Recovery:
  Steady Breath (after each kill, eat up to 8% above the auto-eat line, whole bites only, at most 90%), Hearty Appetite (+6% food healing), Light Eater
  (4% chance a bite isn't used). Grit: Shake It Off (−8 s knock-out at 0 Stature), Watchful (auto-eat 3% sooner),
  Undying (4% chance to live through a killing blow on 1 HP, once a fight). Per rank, 5 ranks each. Caps: at most 50%
  less damage, auto-eat line at most 70%, knock-out at least 10 s.
- **Abilities** (every style): landing hits raises that style's proficiency (1-99). Each style unlocks 7 abilities (at
  5, 15, 25, 30, 45, 60, 80) and rotation slots (2, then at 20, 50, 90). Switch them on, or drag their icons onto rotation slots
  (dropping on a full slot swaps; drag one off the strip to remove), on the style's page; in a fight the first ready one fires on your attack, else a plain attack. Cooldowns 8-45 s.
  - Melee: Heavy Strike (200%), Shield Bash (stun: skips an enemy attack), Rend (bleed), Whirlwind (3 hits), Riposte
    (strikes back after a miss), Execute (300% under 25% HP), Battle Cry (+20% damage and accuracy for 10 s).
  - Archery: Power Shot (200%), Pinning Shot (stun), Volley (3 arrows at 70%), Aimed Shot (can't miss, 150%), Hunter's
    Mark (no shot; +20% damage taken for 10 s), Kill Shot (300% under 25% HP), Barrage (next 4 shots 50% faster).
  - Sorcery: Arcane Bolt (200%, 2 casts), Frost Bind (stun), Ignite (burn), Chain Lightning (3 bolts at 70%), Ward
    (absorbs the next 2 hits), Soul Siphon (150%, heals half the damage), Meteor (400%, 4 casts).
  - Archery and Sorcery abilities use ammo: an arrow or a cast's glyphs each, more where listed (Volley 3, Chain
    Lightning 3, Meteor 4), none for Hunter's Mark, and none at all with a tier 0 weapon.
- **Armour sets** (Crafting's Hunting Sets, from a Hunter's catch): three sets worn at 60, one a style, with the same stats as Starsteel, Stonehide and
  Mothsilk. Wear all three pieces and fight with that style, and the set does something more. Two to three hours of hunting a set; only the body needs a rare find.

  | Set | Style | Head (66) | Legs (67) | Body (68) | All three |
  |---|---|---|---|---|---|
  | Bearhide | Melee | 300 Fur, 15 Fang | 600 Fur, 30 Fang | 900 Fur, 45 Fang, 1 Great Claw | 8% less damage taken |
  | Wolfpelt | Archery | 75 Fang, 100 Fur | 150 Fang, 200 Fur | 225 Fang, 300 Fur, 1 Dire Pelt | +3% critical chance |
  | Staghorn | Sorcery | 100 Horn, 20 Musk, 50 Fur | 200 Horn, 40 Musk, 100 Fur | 300 Horn, 60 Musk, 150 Fur, 1 Crowned Antler | 15% of casts use no glyphs |

  The number by each piece is its Crafting level. The bonus adds to gear that does the same: 12% less damage with Mirecroc Boots, 35% free casts with the best
  horn staff. A Hunter's set stays three pieces: wear Starsteel, Stonehide or Mothsilk gloves and boots with it for a full set's defence, or a Hunter's pair for its effect.
- **Gloves and boots**: one pair of each in every plate, leather and robe set, for 1 bar, hide or fabric each (and 1 thread, but for plate). They have defence and nothing else.
  A set's defence is split over its five pieces at about 3 head, 8 body, 5 legs, 2 gloves, 2 boots, and comes to what the first three alone gave before, so three pieces have
  about 80% of it. Hunter's gloves and boots are the other choice for those two slots: an effect and no defence.
- **Armour tiers**: every helmet, body and legs piece has an armour tier, 1 to 10 (one every 10 levels), shown on the
  item: copper, leather and linen robes are tier 1 (worn at 1), then bronze/hard leather/cotton 2 (10), iron/snakeskin/wool
  3 (20), steel/pigskin/thistledown 4 (30), titanium/crocskin/lotus 5 (40), duskite/frostfur/sea silk 6
  (50), starsteel/stonehide/mothsilk and Hunter's three sets 7 (60), starforged/shadowhide/nightbloom 8 (70), aurorite/mammoth/emberweave 9 (80),
  astralite/rifthide/astral 10 (90). Rare pieces carry their own (Bone Helmet 3 with 10 defence, Golem Helm 5 with 18, Frostplate 7 with 51). From the Goblin
  (tier 1) on, each monster suggests a tier (a label only); tier 4 is the Giant Spider's and the Troll Cave's, 6 the Snow Wolf's and the Harpy's, 7 the Gem Moth's too, 8 the Will-o'-Wisp's, 9 the Phoenix's too. Your tier is the
  average of your helmet, body and legs, rounded down (an empty slot, a skilling outfit or thieving gear counts as 0). Gloves and boots don't count, so a pair with an effect never lowers it.
- **Leather, tier by tier** (Archery; coif, gloves and boots 1 hide each, chaps 2, body 3, and 1 thread each): one animal a tier. Hunter catches it; monsters around that level drop it too, slower.

  | Tier (worn at) | Set | Made from | Hunter's beast | Monsters |
  |---|---|---|---|---|
  | 1 (1) | Leather | Leather Hide | Wild Hare 6 | Cow (3), Goblin (5); butchered cows |
  | 2 (10) | Hard Leather | Thick Hide | Badger 10 | Bandit (11), Wild Ox (14); butchered yaks and bison |
  | 3 (20) | Snakeskin | Snakeskin | Marsh Adder 18 | Barrow Viper (24) |
  | 4 (30) | Pigskin | Pigskin | Wild Boar 22 | Troll (34); butchered pigs |
  | 5 (40) | Crocskin | Croc Hide | Mire Crocodile 36 | The Troll Cave: Cave Hound (38), Troll Digger (42), Old Mossback (46), its chests |
  | 6 (50) | Frostfur | Frost Pelt | Snow Fox 50, Snow Leopard 76 | Snow Wolf (52) |
  | 7 (60) | Stonehide | Stony Hide | Stoneback Lizard 62 | Stone Golem (63) |
  | 8 (70) | Shadowhide | Shadowhide | Shadow Panther 70 | Wraith (66) |
  | 9 (80) | Mammoth | Mammoth Hide | Woolly Mammoth 80 | Frost Giant (78) |
  | 10 (90) | Rifthide | Rift Hide | Rift Bison 90 | Rift Stalker (93) |

  Fox Pelt (Red Fox) is Hunter's alone, for its own gear. Troll, Wyvern and Drake Hides still drop: burnt as offerings, and the last two go in potions.
- **Robes, tier by tier** (Sorcery; hat, gloves and boots 1 fabric each, bottom 2, top 3, and 1 thread each, all by Crafting): one fabric a tier, no glyphs. Crafting weaves every fabric from
  a fibre another skill gathers (2 of flax or cotton, 3 of the others); monsters around that level drop some of the fibre too.

  | Tier (worn at) | Set | Woven from (Crafting) | Skill | Monster |
  |---|---|---|---|---|
  | 1 (1) | Linen | Flax (5) | Foraging 1 | Cow (3) |
  | 2 (10) | Cotton | Cotton (10), or a Hunter's fur | Foraging 15 | Bandit (11) |
  | 3 (20) | Wool | Wool (25) | Husbandry 20 | Skeleton (22) |
  | 4 (30) | Thistledown | Thistledown (35) | Foraging 28, the Thistle Patch | Troll (34) |
  | 5 (40) | Lotus | Lotus Stem (45) | Foraging 44, the Lotus Pond | Giant Spider (39) |
  | 6 (50) | Sea Silk | Clam Beard (55) | Fishing 52, the Clam Bed | Harpy (54) |
  | 7 (60) | Mothsilk | Moth Cocoon (65) | Foraging 64, Moth Cocoons | Gem Moth (63) |
  | 8 (70) | Nightbloom | Nightbloom (75) | Foraging 72, the Nightbloom Dell | Will-o'-Wisp (71) |
  | 9 (80) | Emberweave | Ember Cotton (85) | Farming 80, a vegetable plot | Phoenix (88); seeds from it and the Elder Drake |
  | 10 (90) | Astral | Rift Cocoon (93) | Foraging 90, Rift Cocoons | Astral Titan (98) |

  Plain Cloth is also what furniture takes.
- **Surviving a fight** comes from gear stats, not the tier: armour soaks defence / (defence + 2 × the monster's combat
  level) of each hit, so the same set blocks less against stronger monsters. A monster's hit rolls between a minimum
  (10% of its max at level 1, rising to 40% at 99) and its max. In a fight you eat on your own (auto-eat, Steady Breath)
  at most one bite every 3 seconds, so a monster that hurts you faster than that knocks you out whatever food you carry.
  The Eat button is quicker: ready 1.5 seconds after your last bite, so eating by hand can keep you up for longer.
  At its level, with level-fitting fish: its tier's set costs a little food; one tier behind about 1.2-1.6x as much; two behind about 1.5-2.6x, and early on (Skeleton) it can kill; no armour dies within
  minutes from the Bandit on. Leather and robes soak less than plate: a leather set has 75% of its defence, 90% from tier 5;
  robes 60% at tier 1, rising to 80% from tier 5. With a shield they hold at the suggested tier. Robes without a shield are a hard fight early (Bandit to Troll), not a deadly one.
  The Deadly tag means an hour of it will likely knock you out.
- **Areas**: 11 areas from the Training Yard to the Astral Rift. Kills of any of an area's monsters (20-25 in total) open the next. The page shows the area you pick behind its
  list, fading from one to the next. With Settings → Graphics → Living light on, that scene and the fight's
  backdrop come alive, each area with its own light, which also falls on you and your foe: torches and a brazier in the
  yard, a low sun past the turning windmill, shafts through the pines, grave light, cloud shadows, storm light, swinging
  lanterns, drifting wisps, the aurora, lava and the rift.
- **Slayer**: a combat skill trained by hunting what a wanted poster asks for. Its page is a wooden board of posters: the
  big one is your task, up to three more hang beside it. HUNT starts it (WATCH and RETREAT while you're at it).
  - A task takes about an hour: a number of kills of one monster from the areas you've opened (the five toughest up to 5
    levels above you), or from Slayer 20 a number of runs of a dungeon you've found. The first poster comes by itself
    once the Town Outskirts are open. Every kill the poster wants gives Slayer XP (0.2 per HP, whatever style you use), on top of combat XP.
  - About half the posters say why the target is wanted: a line of its own (five each, four jokes and a serious one) or now
    and then one that fits anyone. Only words. The line stays with its poster.
  - A finished task pays Slayer bounty points (10, a dungeon's 15) and the poster marked NEXT takes its place: the one you picked, else
    the first that isn't Deadly. A hunt started from the Slayer page goes straight on to it, offline too. Swap takes a poster
    now instead; the old one goes back on the board with its count kept.
  - Bounty points buy: fresh posters (5), tearing one down so it's never posted again (40, up to 3; putting it back up is
    free), Slayer's Charm (150; a pocket item, +10% damage to what your poster wants) and the Bounty Hunter outfit (400, a look). No XP or drop
    boosts: the Reaper sells those.
  - Levels: dungeon posters at 20, each dungeon's boss at a level of its own (Old Mossback 35), the Dread Hunter mastery outfit at 99.
    Pet: Snare the Bloodhound. A monster your poster wants wears a red WANTED tag on the Combat page.
- **Dungeons**: places Cartography finds on the map; exploring one opens it (at once if you already had). They're the
  Dungeons tab of the Combat page, beside Areas (the tabs show once Cartography does). A run is 10 fights, the boss, then
  a chest, and runs repeat until you leave, offline too. Knocked out or gone: the run ends without the chest. Below the
  boss's Slayer level a run ends after the 10 fights with a smaller chest. Over the fight, a gem per fight, the boss and the
  chest show how far you are. Their monsters live nowhere else; no Slayer level is needed to go in. One so far, more to come:
  - **Troll Cave** (Cartography 36, armour tier 4): Cave Hounds (combat 38, weak to Archery), Troll Diggers (42, Sorcery) and
    Old Mossback (46, Melee, Slayer 35). About 9 minutes a run at its level. Chest: 600-1,200 coins, 3-6 duskite ore, 2-3 troll
    hide, and 1 in 60 Mossback's Tusk, the hardest-hitting amulet worn at 40. The small one: 250-500 coins, 1-3 ore, 1 hide.
- **Death**: the Reaper takes one piece of what you wore (buy it back for 25% of its value). Wearing nothing: −50%
  combat XP for 10 minutes of fighting.
- **The Reaper's Hall** (after the quest Beyond the Tear): every kill gives souls, one per armour tier of the monster
  (Goblin 1, Rift monsters 10; about 400 an hour in the Rift). Spend them with the Reaper: Mark for Death 500 (one
  monster's drops under 5% twice as likely for 100 kills), Reaper's Hunger 300 (+10% combat XP for an hour of
  fighting), Borrowed Time 250 (a killing blow leaves you at 1 HP; hold up to 3), Soul Ward 800 (the next death takes
  nothing), his Keep bought back for souls (the coin toll / 40). Relics, once each: Reaper's Scythe 20,000 (melee, 95),
  Gravecloth outfit 6,000, Grave Edges card frame 3,000, Lantern Shade pet 30,000 (+3% XP to every combat style).
  Souls sell for 40 coins each. The page is his shop, laid out like the Shop but sinister: a cabinet of black wood and bone with boons and
  protection, relics, and the gear he took behind bars. Prices hang on toe tags (teal edge = you can pay, grey = not yet, tick = yours). The
  thing you pick lies on his counter, over a card with its price and what you'd have left. With Settings → Graphics → Living light on, the
  whole page is his room: a torn awning, a window on the tear, souls drifting into jars, and the Reaper with his raven; off, a still
  picture of the counter hangs over the card. On upright phones there is no counter and no Reaper: the cabinet is the whole page, a list with a line
  per thing (picture, what it does, what you hold of it, a tag that buys it), what he took from you behind bars at the end; a tap on a line opens its card.

## Goals and collection
- **Pets**: one per skill, about one per 30 hours of training it (Farming: while the field grows; Husbandry: while animals are in the pens, counted once however many plots or animals); +3% XP in that skill. On the Pets panel, a found pet
  can be trained with coins: three levels (10,000, 50,000, 250,000), each +1% XP, up to +6%. Training never makes
  pets come faster.
- **Wish orbs**: 7 unique collectables, about one per 40 hours of any play.
- **Achievements**: levels, actions, kills, pets, completion, coins; each pays coins once: a skill's levels 10 / 25 / 50 / 75 / 99 pay 50 / 250 / 2,500 / 15,000 / 100,000, its 100 / 1,000 / 10,000 actions 25 / 250 / 2,500, total level 50 / 100 / 250 / 500 / 1,000 pays 500 / 1,000 / 5,000 / 20,000 / 100,000, and Trader and Big spender 1% of the coins sold or spent. The page is a hall of banners: one per skill, unrolled down to the step being worked on (the rolled-up rest is right behind that step) and gold-fringed when all are done; monsters are trophies on shields (dark until the first kill, gold-edged at 100); one-off ones are small feats below. Picking one shows its steps, rewards and dates, beside the closest unfinished ones ("Next up").
- **Daily tasks** (a page in the sidebar's Activity section): 3 a day (15-30 minutes each; no "train" task for Farming or Husbandry, whose field and pens count time on their own), plus a bonus for all three. Finished ones you didn't claim pay by themselves at midnight. Rewards don't depend on playing every day (no login streak). The page is the guild's framed cork notice board: the tasks are parchments pinned to it (the pay until one is ready, then a ribbon to claim, a DONE stamp after), the bonus is on a plank with a wax seal per task claimed, and old notices fill the corners (only decoration). With Settings → Graphics → Living light on, the page shows the adventurers' guild hall, short of the sides and faded at the top and bottom like a skill's backdrop: the same papers hang on its notice board, between a tall window at the time of day and a coat rack whose cloak, scarf and satchel sway, over the clerk's desk with a sleeping cat, candles, an hourglass and a quill writing in the ledger.
- **Bank and Shop rooms**: with Settings → Graphics → Living light on, both pages stand in a room that follows the time of day. The Bank is a stone vault (deposit boxes, a round steel door, the items in an iron rack, gold and chests along the floor); the Shop is a general store (a striped awning, tabs on chains, a window on the street, a lantern, and a shopkeeper with his sleeping cat behind the counter; what you pick lies on the counter in front of him; upright phones show the store without him). Off: plain pages; the Shop keeps its wooden cabinet.
- **Quests**: story quests with talk, train, hand-in, boss and choice steps; rewards include coins, items, speed
  bonuses and new nodes. Five steps worked on a skill page show a place of their own behind the list instead of the skill's room, as
  bright as the plants' (45%): the Hollow Reeds at night with green lanterns bobbing towards a drowned lighthouse, the lighthouse's
  flooded stair with its lamp-headed Lightkeepers, the feather trail to the old mill, Odda's coop seen from the straw as Grubb creeps
  out with his sack, and the Spire's slopes where glowing starstone leans towards the rift. They move with Living light on and stand
  still with it off; phones held upright keep the skill's tall picture. The animated strip over the list goes there too, always moving: you
  wade waist deep cutting reeds off a green lantern (every fifth go it floats away and the reeds close again), pick a Lightkeeper's bag from
  behind a crate and freeze when its lamp swings round, gather feathers off a burrow until eyes open in it, lift coins off Grubb from the
  straw, and break up glowing starstone whose light flies home to the rift before the next piece falls. The feather trail follows the time of
  day; the other four are always at night. The quest log is a list of parchment notices on pins (darker while locked, stamped DONE when finished); the
  picked one slides out and its quest is written in ink on a big sheet beside it (over the list on upright phones): requirements and
  rewards side by side, then the journal and the current step. With Settings → Graphics → Living light on, a guild hall comes alive behind the
  quest log, redrawn in full detail and as bright as the skills' rooms (45%): a fire crackles under a steaming kettle, a lantern
  swings and the shadows swing with it, guild banners sway, and notices flutter on the quest board with red thread run between
  their pins. A stained-glass window looks out on a castle with a dragon circling it, a shelf holds a keepsake from each quest, and
  a hound sleeps and dreams by the hearth. It is always day there. Upright phones get their own room, lit by a hearth just out of
  view. Four so far (start, mid, two endgame). Beyond the Tear is named by Hale at the end of the
  tutorial and waits in the log until the Astral Rift and combat 90: beat the Titan at the Threshold, meet the Reaper.
  Dialogue can quote your real combat level and max hit. Dialogue lines (quests and the tutorial) write themselves
  out letter by letter with a soft talking blip (lower for NPCs, higher for you) and a small bubble jiggle; a click
  finishes the line. A quest step's lines type once a session, then just show. A quest's train steps work a quest-only node: it gives
  its skill XP like a normal node of its level, plus a little loot (about a third of a normal node's: its skill's own
  material and/or coins).
- **Logs**: Statistics (everything is counted), a record book in green leather with a bookmark per chapter: Overview, Graphs (the last
  7 days: XP by skill, coins, total level), Skills, Combat, Monsters, Work and Items. Completion (every item, monster and pet, in an
  album of ten chapters: found ones are mounted, missing ones a faint shape with where to get them).

## Helpers
- **Action queue** (a button under the profile: time left, step 3/5, filling as the run goes): line up to 4 hours of actions; buy more on the queue panel, one hour at a time (500 × n² coins for
  the nth hour: 500, 2,000, 4,500 ... 200,000; 1.435M for all), up to 24 hours. Steps already planned past the cap
  (older saves) keep their time; nothing new fits until they run down. Each step has a time cap and a goal, and ends at whichever comes
  first: time only, a level, a count (actions or kills, N of any item collected, N of an item used up), or until an
  item drops (or any gear piece; "only if new to me"; a stealth gear piece you own is skipped). The panel shows a
  24-hour timeline (solid to each goal's expected finish, faded for the rest of its cap), the running step with you at work in its scene (when the next one starts you walk off the right edge into its place, about
  6 seconds, only for show), with the page wearing that place's background (the skill's if the node has none), its goal and
  cap, and estimates: time to the goal, or for a find the chance per action and within the cap.
- **Active play**: clicking the node (or the animal you are tending in a pen) or the action bar advances your own swing by 15%, at most 1 second, so a 2-minute craft takes about 120 clicks, not 7 (the icon square at the bar's left instead opens the skill being trained, or Combat); hired and temp workers keep their own pace. When idle, the bar reads "Idle: Click to resume last activity" and clicking it starts the last action again. In the work scene each worker
  stands over a thin bar of their own swing (red while stunned, purple while knocked out). A one-time tip says so once
  the first job starts (in the tutorial: the first tree).
- **Tutorial**: "First Day", 9 steps with Foreman Hale, who welcomes you to Lemrov, the starting town; sidebar entries open as you go.
  A new profile first sees Hale's offer, animated in over the whole screen (nothing else can be clicked): the rewards
  (a centred REWARDS header that folds away: 1,000 coins, 150 of them extra for finishing, and what the work leaves you
  with: 10 Normal Logs, 4 Copper Bars, a Copper Sword, 9 Shrimp, 1 Burnt Food, a Hen) and **Accept quest** or
  **Decline tutorial**. Declining asks again, listing what is lost and that First Day can't be taken later; it opens
  everything at once with no rewards. Steps: 10 logs, 5 copper ore, 5 copper bars, catch and cook 10 shrimp, smith a
  copper sword, beat 3 straw dummies, sell something, buy and tend a hen, then the farewell.
  You collect only what a step needs: the job stops at the count (extra drops are cut) and that node can't be started
  again until you talk to Hale. The first shrimp always burns (so you meet burning) and the other nine never do. While
  the tutorial runs, Mining hides the Tin and Clay rocks and Smithing hides the Copper Sword except on the sword step.
  It looks like a day passing: each step's dialog shows its place at its own hour, whatever the real time is, with Hale and
  you standing in it: the offer at his camp at dawn, logs in the forest at dawn, ore in the mine and bars at the forge in the
  morning, shrimp at the shore at noon, the sword at the forge in the afternoon, the dummies in the Training Yard and the
  sale in the shop in the evening, the hen at your pen at dusk, the farewell at the camp at night under the tear. Whoever
  speaks is lit; lines show one at a time in one box; at a hand-in what you made flies over to Hale. A trail of nine
  pictures from sun to moon shows how far you are, and the sidebar card shows the step's place (Hale waves when he's waiting).
- **UI tour**: once First Day is over (finished, skipped or declined), Hale asks "Want a tour? I'll make it
  quick, I promise." (No thanks / Sure). Three quick stops, each lighting up part of a skill page with the rest dimmed
  and a line from Hale (Skip, Next, Got it): the animation bar ("This animation bar. Character do thing here."), the
  nodes ("These are nodes. Player click to do thing."), then every spot a click speeds up: the animation bar, the node
  being worked and the action bar ("Player click to speed up node tasks."). Settings → Help → UI tour takes it again.
- **Feedback** (test builds only): a speech-bubble button right of Settings (in the ☰ menu on phones in portrait)
  screenshots the page you're on and opens a box for a note. Send posts the note, the screenshot (its Attach chip
  turns it off) and the error log, if it has any errors, to the developer's Discord. Settings → Help → Feedback
  button hides or shows it. Builds made without a webhook file have neither the button nor the setting.
- **Welcome back report**: after time away, a window says how long you were gone and whether your action still runs, or in red why it
  stopped. Then levels, xp, items and kills in total; a card for each level-up, pet, hidden place or proficiency; small cards for skills that
  only got xp; what each foreman brought; the loot (used-up items in red); and small tags for the rest: daily tasks, overtime or a temp worker
  ending, a blessing's tier, new abilities, quest steps, a Soul Ward used. If you earned achievements, a trophy button at the top left
  has a red number: click it to see them, again to go back. It always comes first: a window you left open waits behind it.
- **Notifications** (phones and tablets): the first time a profile opens, a "Notifications" question asks whether the
  phone should tell you, while the game is closed, when your **queue finishes**, you're **defeated in combat**, the
  **24-hour offline limit** is reached, one of your own **crops is ripe** (farmhands' plots never wait, so never
  notify), or your **animals need care** (one drops under 50% happy). Yes turns all five on (and the phone asks for permission), No turns them off; closing it unanswered asks
  again next visit. Settings → Alerts turns each one on or off, per profile. Times are worked out when you
  leave by running a copy of your profile forward with the same rules as offline progress, so a death time is a likely
  time; coming back cancels the rest.

## Title screen and loading screen
- **Loading**: the city's gate seen from the road outside, at the real time of day: two towers, a raised portcullis over oak doors, the
  town and its castle behind, two guards and two burning braziers. The wordmark drops in over the doors and a bar fills under it.
- **Title**: the adventurer you picked is at work in their own place, at the time of day (idle, in combat or surveying: standing in the
  keep's hall, castle stone with two tall windows whose light falls across the wall and floor and changes with the hour). Their card shows that place, their level, name and what they were doing; the others show their place, skill and level. Up to 5
  adventurers.

## The wiki and Settings open over your page
Both are windows the size of a page, not pages of their own: what you were doing stays where it was behind them, and is
there again when you close them (the X, the back button, a click beside them, or their own button).
On an item's wiki page, each node under "Where to get it" says GO: one click takes you to that node on its skill's page,
scrolled into view and lit up for a moment. Nodes too high for you show too; ones you haven't found yet don't.

## Settings
Six tabs, each row saying what it does. The title screen's gear opens them too, without what needs an open profile.
A search box in the header finds settings by any word (name, what they do, their choices or tab) and shows every tab's
matches together.
- **General**: full numbers, the skill bar's side in landscape (left, right, or along the bottom with a tab per section; hidden while the
  screen is upright), text size (Small, Normal, Large: about 10% each way, and text, buttons and pictures grow
  together), portrait mode (phones), and asking before "Sell all".
- **Graphics**: a preset (Low: no scenes; Normal: the usual; Full: living light too) that sets the scene switches under
  it: backdrops, living light, day and night, particles. Battery saver (phones) runs at 30 frames a second instead of
  60. Reduce motion turns off shake, slides and living light, whatever their own switches say, and holds the pictures
  behind pages still (backgrounds you bought too).
- **Sound**: mute, master, music, effects. The menus sound like parchment: a sheet flicked over for a page, a scroll
  for a window, a crinkle for a fold, two dull pats for a skill you haven't learned, and a tiny bell under the mouse.
  One press makes one sound; ordinary buttons (Buy, Sell) click.
- **Alerts**: which messages show while you play (level-ups, proficiency, daily tasks, new areas, queue steps, items,
  xp), for every profile; and this profile's phone notifications.
- **Saves**: save to a file (iPhones and iPads: the share sheet; Android: its own "save to" screen) or copy a code,
  restore an automatic copy, and import a file or a code as a new profile. Every 3 days without a copy, a reminder.
- **Help**: tips, the UI tour, the changelog, feedback, the error log, resetting the settings (never your saves).

## Looks
Your character's outfit, weapon and colours change nothing but how you look (Appearance → Character). Colours are free.
- **Worn gear shows on you**: all of it but jewellery and pocket items in fights and in the Gear window, where you stand in the area you
  fight in. While you work a skill, its outfit, gloves and stealth gear (not the knife or lantern) show over the Adventurer look; if you
  picked another outfit in Appearance, or any part of one, you see that instead.
- **Everyday outfits**: 11. Adventurer is free, Gravecloth comes from the Reaper's Hall, the rest are bought in the shop's Cosmetics tab.
- **Mix and match**: an outfit is four parts, head, body, legs (with boots) and hands, and each can come from a different outfit. Owning an
  outfit gives you all its parts; Full set puts on all four. A robe covers the legs, so the 9 robes give a head, body and hands only.
  Colours are shared: one tunic colour for every cloth part, and so on.
- **Weapons**: the sword and shield and empty hands are free, the rest are bought in the same tab.
- **Mastery outfits**: 25, one per skill, unlocked by reaching level 99 in it (Woodcutting: Elderwood Warden, Mining: Deepvein
  Delver, Questing: Living Legend...). Gold trim marks them all. Their colours are fixed except the skin. Most hold a golden
  tool of their trade; Warlord (Melee), Dragonscale Hunter (Archery) and Stormcaller (Sorcery) hold a weapon, Phoenix Heart
  (Hitpoints) nothing. What an outfit holds is free while you wear any part of it; you can show another weapon you own instead. A pop-up tells you when you earn one.

## Money
Coins come from selling (Shop → Sell, or the Trading Post), Thieving, combat, wages, dailies and achievements. They go to tools,
encyclopedias, treatises, workers, crew drills, abundance, temp workers, overtime, outfits, gloves, farm plots, pen slots, potion vials, compost,
training supplies (rations, training ammo and gear), cosmetics, pet training, action queue hours, home decor and Trading Post goods.
The shop has four tabs: Supplies, Skills, Cosmetics (every frame, background, cursor, character outfit and look weapon sold for coins;
Appearance only equips them; character colours are free, and so are the Adventurer outfit, the sword and shield and empty hands) and Sell items. All four look alike: a wooden cabinet whose goods stand on shelves with a price tag each, and a card with the picked one in full and its Buy or Sell button. Tags have a gold edge when you can buy that upgrade or gear now, are grey with a lock and the level needed when you can't yet, and have a green tick when it's yours. The buttons over the shelves pick a skill (Supplies), a kind of cosmetic, or how to sort what you sell. An upgrade's card shows your speed now and with it.
The Skills tab has two pages. **Ready to buy** (it opens here when there is something new): every upgrade you can buy now, from every skill, the one you're training first, then the cheapest. **All skills**: a named wooden drawer per skill, lit and with a number while it holds new things; inside, what's unlocked first, then what's still locked.
On upright phones the Skills tab is a list: a line per thing (picture, what it does, a price tag that buys it), a tap on the line opens the whole card, and locked things are folded into one line. The other tabs keep the shelves with a short card under them. There is no shopkeeper on upright phones. A background is a full scene behind every page, eight of the 12 moving; while one is on, the pages' own backdrops (a skill's forest or forge, the Combat, Daily tasks and Quests scenes, the Bank, Shop, Trading Post and Reaper's Hall) are off, and Plain stone brings them back. One search box at the top right filters all four by name.

## Buying by the amount
Shop supplies are bought by the amount: the price (coin) and how many you have (chest), ×1 / ×10 / ×50 / ×100 / ×500 to pick from, a
Custom bar that turns into a box to type any amount, and Buy at the bottom ("Buy - 150g") for the picked amount.

## Trading Post
Found on the Cartography map: a site on the grassland west of camp (level 3, 100 coins), which Hale mentions at the end
of the tutorial. Exploring it adds a Trading Post entry under Activity. One stall per gathering or processing skill (an item
belongs to the skill whose lowest-level node makes it):
- **Buy**: each stall sells every tier of its skill's goods at 2× their value, the same price for everyone, but not
  all at once: every 4 hours (midnight, 4 AM, 8 AM... local time) each stall restocks with a new pick of a third of its
  goods (at least 3), the same pick for everyone. Each good in the pick has a stock (what its node makes in 30 minutes
  at base speed: 800 normal logs, 650 copper ore). Over a few days every good comes round. Bought goods give no XP and
  don't count as gathered.
- **Sell**: a stall pays the shop's price for its skill's goods, +25% from level 40 in that skill, +50% from
  level 60. Always below the buy price, so nothing can be bought and sold back at a profit.

Every stall is a hanging sign, tagged +25% or +50% once it pays you more; the one you pick is a market stall with an awning in the skill's
colour. What's for sale stands in crates with a paper price tag, fuller or emptier as the stock runs down. Your own items stand on the
shelf under them, each with how many you have and a hanging tag with its name and what the stall pays for all of it. Your level in the
skill and what it earns you are on the counter. Beside the stall, top right, the merchant stands behind a counter of his own (a parrot on his
strongbox, an arch looking out on the bazaar at the hour it is). Pick anything and it lies on the counter beside him, with its card as the
counter's front: five amounts drawn as growing piles (×1 to ×500; selling: 10, 100, Half, Keep 1, All) or, on wide screens, any amount you type, then Buy or Sell.
**Sell all** sells the stall everything it buys, except locked items and your combat food and tea; it asks once first.

On upright phones there is no merchant and no row of signs; the page has two halves. **For sale** shows every stall at once, gathering beside
making: a small stall each with its name, +25% or +50%, and its dearest goods (three and how many more, or all when there are four or fewer).
A tap opens the stall, with its card under it and a way back. **Your items** is one wall with everything of yours the stalls buy, stall by stall: the
best rate first, then the most worth, each with its own Sell all. While some stalls pay you more, those at the shop's price are folded into one line at
the foot. The tag beside Your items is what the stalls that pay more would give for all of it.

With Settings → Graphics → Living light on, the market shows behind the page and follows the time of day: two
striped stalls, a horse and covered wagon, a windmill, hens by day, lanterns and fireflies after dark.

## Paused
- **Gathering yield**: more than one item per gathering action; off (×1) for now.
