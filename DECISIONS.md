# Decisions

Choices the owner made, and why. Newest first. Claude adds an entry whenever the owner decides something
(picks between options, approves or rejects a mockup, sets a rule or a direction).

Entry format:

```
## YYYY-MM-DD: Short title
- Decision: what was chosen.
- Why: the owner's reasoning (their words where possible; "not given" if they gave none).
- Rejected: the other options, if there were any.
```

## 2026-12-28: Skill pages: one fold button, and the group tiles in a box
- Decision: the "expand all" and "collapse all" buttons become "a singular button that toggles the collapse"; the group tiles
  "sit on a background box that is as wide as the nodes".
- Why: not given.
- Claude chose while building: with some cards folded and some not, a press folds the rest. The button is off while no group is
  open. The box is the node cards' own dim-gold card with the blurred scene in it.

## 2026-12-27: The queue page shows you at work, walking from step to step (mockups/queue-scene)
- Decision: the running step's card gets the animation strip, you walk to the edge and into the next place when a step pops, and the page
  takes the node's background (its skill's when it has none). Scene change: "Build slide across".
- Why: "this could make for fun afk visuals".
- Rejected: fading to black between places.
- Claude chose while building: the strip is the skill pages' and Combat's own scenes (workers, pet, gear in fights, day and night, loot), so
  its tags with the step's name and the next one are left out: the card under it says both. The step's icon is gone from the card. The
  timeline and card scroll with the list, or a small screen had no room left for the steps. Boats slide without a walk, as you're aboard. Reduced motion, or a step that
  changed while the page was closed, cuts straight to the new place.

## 2026-12-27: Skill page headers are a row of tiles, one open at a time (mockups/group-tabs)
- Decision: option A: every group of a skill is a small tile with its picture, name and unlocked count, side by side. "clicking on opens
  up that header but you can only have one open at a time".
- Why: "so you dont have to scroll vertically to see them".
- Rejected: B, tiles with the picture only (name on hover) and today's wide header kept for the open group.
- Claude chose while building: the page opens at the group you're working in, else the one left open, else the first with something
  unlocked. Clicking the open tile closes it. Upright phones show six tiles to a row. Groups that make nothing or only coins show
  their first node's picture and Charted Land a map, so tiles in a row don't look alike. Devotion's gods and altar, the farm field and
  the pens keep their wide headers, as they aren't lists of nodes.

## 2026-12-27: The wiki and Settings open over the page, and wiki sources go to their node
- Decision: "make it so the settings and wiki arent their own individual tabs, but rather open up a tab sized window that can be
  closed", and in the wiki "click on the nodes that the items come from to immediately go to that skill and node".
- Why: "so the player doesnt lose the spot they were in".
- Claude chose while building: both keep their buttons (sidebar, top bar, search), and pressing one again closes its window. The
  dimmed page shows round the edge. GO is only on nodes: monsters, shops and quests still open their wiki page, and so does a node
  you can't get to yet (the tutorial, Construction before the shack). The node's own wiki page is still there through search.
  (mockups/page-windows)

## 2026-12-27: Achievements pay fewer coins
- Decision: "use the suggested numbers". Skill levels 10 / 25 / 50 / 75 / 99 pay 50 / 250 / 2.5K / 15K / 100K (was 100 / 1K / 10K / 50K / 250K); 100 / 1K / 10K actions
  pay 25 / 250 / 2.5K (was the count itself); total level 50 / 100 / 250 / 500 / 1000 pays 500 / 1K / 5K / 20K / 100K (was 5K / 10K / 25K / 50K / 100K); Trader and Big
  spender pay 1% (was 10%). Pets, completion, kills, quests and the rest are unchanged. Coins already paid stay.
- Why: "Gold coins seem too abundant from achievements."
- Rejected: only fixing total level, Trader and Big spender; also removing the level 99 coins.

## 2026-12-27: No skill ranks: levels only
- Decision: Apprentice, Practitioner and Master are gone from every skill, Mining and Smithing included. "Levels only": each thing opens at its own level, and
  materials are the only other gate (you mine ore to smelt bars). Workers open at 60, the third farm plots and pens at 60, the deep sea at Sailing 60. Nothing to buy first.
- Why: "I don't think I want the rank unlocks for skills. It feels way too convoluted. Gating skills should work like mining and smithing if done at all imo."
- Replaces: "Rank items are bought in the Shop, not made" (2026-12-25), and the rank parts of every older entry (rank cards, the Ranks popup, the sidebar ◆, career names).
- Claude chose while building: a temp worker opens at 40, and Trading Post stalls pay +25% from 40 and +50% from 60, where the ranks were. Sailing's groups are named by
  boat (Dock chores, Crew jobs, Your skiff, Your ship). Coins already paid for ranks aren't refunded.
- The 17 pictures nothing used any more were deleted with their drawing code ("Delete"). The altar, skiff and ship are still shown, so they stay.

## 2026-12-26: Tend All looks as in its mockup
- Decision: "Build Tend All": the gold ribbon in the YOUR PENS bar with + QUEUE beside it and a red "3 NEED CARE" tag
  (mockups/husbandry-tend-all). It covers every pen at once, the breeding pen too.
- Why: not given beyond the entry of 2026-12-25 below ("Husbandry asks less and says more").
- Claude chose while building: on 4:3 screens and phones the "Harvest in" tag makes room for the buttons (the pen's own bar has it).

## 2026-12-26: Parchment belongs to Cartography, and maps take no glyphs
- Decision: parchment is made at Cartography's Map table (level 25, still 1 bark) instead of in Inscription, and the three maps cost
  parchment alone. "yes build it without ink".
- Why: the owner asked what parchment was for, and as only Cartography uses it: "I don't think parchment belongs in inscription then?",
  "I don't think maps should even have glyphs tbh".
- Rejected: ink in place of the glyphs (another item with a single use, and Fixative Ink is already an upgrade); parchment in Crafting
  beside Inscription Bark.
- Level 25 was Claude's suggestion, in the plan the owner approved: with the first map, so it never opens with nothing to use it on. If maps turn out too cheap, raise their parchment.

## 2026-12-26: The Cartography map points at a tile instead of explaining itself
- Decision: the "Click a gold-edged tile" text goes. A tile is highlighted with hover text saying to click it, across
  sessions, until the player does; then it never comes back. The auto explore and queue controls are compact and in the top
  left; the zoom buttons line up.
- Why: not given (asked for from a phone screenshot, where the text ran into the zoom buttons).
- Claude chose while building: any tile that can be surveyed or explored counts as the click, not only the highlighted one;
  saves from before this see it once too; the text about what's being surveyed stays, as it says something new; Start and
  Clear show only with tiles queued.

## 2026-12-25: Husbandry asks less and says more
- Decision: "Build all four", after being offered: one button that tends every animal (and can be queued), needs that fall 3x
  slower, crops that feed 3x as much, and clear warnings (Hale's line about care, an alert when animals are unhappy). The button's look
  waited for its mockup (approved 2026-12-26).
- Why: a friend of the owner's didn't like Husbandry, and the owner asked whether it was them "just not able to get it or if its just not fun". Measured
  before: tended twice a day it gave 26% of its produce, twelve animals took twelve separate starts a visit, four bison
  ate what 37 plots grow (there are 5), and nothing said that an animal was hungry.
- Now, measured the same way: twice a day 65-67%, once a day about 40%, one start, 4.2 plots.

## 2026-12-25: Monster drops follow a curve by level
- Decision: the owner's shape: "low tier stuff to be common at low level combat enemies and then slowly dissipate until its
  basically non existent after t60 at at t40 start introducing mid-tier items from basically non existent until 99 where its
  abundant. high tier items will be introduced at t60 and max out at moderately abundant at 99". On Claude's numbers (share
  of the skilling rate: low 50% at level 1 to none at 60; mid none at 40 to 50% at 99; high none at 60 to 25% at 99):
  "Use these numbers", "do it".
- Why: "that way skilling high tier nodes will always be better than combat".
- Replaces "Monsters drop much less of the basic materials" and, for these materials, the 75% cap. Low-level drops went up
  about five times; level 60+ monsters lost coal, sand and silverbark.
- Claude chose while building: tiers are low 1-39, mid 40-59, high 60+; a 2% trace just under a tier's start (the Giant
  Spider keeps its Lotus Stem); the Training Yard follows the curve too, so the Wooden Dummy's hand-set logs went up (the
  Straw Dummy's bark is as set); high monsters gained a mid material (Wraith pike, Will-o'-Wisp catfish, Frost Giant salmon,
  Phoenix gold, Elder Drake titanium, Rift Stalker sea bass, Astral Titan duskite); the Troll lost its pike; the Wild Ox
  gained iron so its loot stays worth more than a Goblin's; coins are unchanged.

## 2026-12-25: Rank items are bought in the Shop, not made (mockups/rank-items-shop)
- Decision: a skill's rank item (Mine Cart, Rowboat...) is bought with coins from that skill's drawer in Shop → Skills, and gives
  the rank at once. "Yes, build it with those prices": Practitioner 5,000 at level 40, Master 25K at 60, Sailing's Ship 25K. The 20
  recipes are gone. Old saves keep their ranks, a rank item in the bank gives its rank for free, spares pay out in coins.
- Why: the way rank items are presented confuses players, and buying is simpler. They aren't needed for skills to feed each other (the
  game does that anyway); they only make the skill system a bit more unique. In the shop they work as an unintended
  "tutorial": one per skill, so players see it and wonder "what's this", with no dialogue.
- Replaces: mockups/rank-items-clear (clearer cards, or building the item in the Ranks popup).

## 2026-12-25: Monsters drop much less of the basic materials
- Decision: "Cut other monsters too", after being offered: each logs, ore, fibre and fish drop becomes 1 to half its old
  most, on at most 25% of kills (about a third of before), and told that it breaks the rule that a monster gives its main
  material at 50-75% of the skilling rate. That floor is gone; the 75% cap stays.
- Claude's call, not the owner's: the Goblin's coins went from 4-15 to 6-22 (same chance) so its loot is still worth more
  than a Cow's.
- Coins: "Leave coins as they are". The loot value this takes away is not made up in coins; the Goblin's raise stays.
- Rejected: 0 as the lowest roll of those drops. Raised ("i wanted 0 as a base for those"), then "Keep current drops".
- Why: not given.

## 2026-12-25: The Straw Dummy drops Basic Bark, not Logs
- Decision: "make straw dummies drop basic bark instead of logs". The Wooden Dummy keeps its Logs, but fewer: "make logs 0-2 for the wooden dummy at 25%", then "fix all monster drops similar to
  that, where they drop 0-x of something at under 50% chance", "in terms of the basic materials". So it is 1-2 at 25%: no other
  monster drop could be 0 (the game requires at least 1).
- Amount: "make it x1 and 25%", after being told the side-source cap (75% of Woodcutting) would mean about 9%. At 25% it is about twice
  a Normal Tree's Basic Bark an hour: an exception for this drop.
- Why: not given.

## 2026-12-25: Bandits drop fewer Oak Logs
- Decision: "make bandit drop 0-1 oak logs". They already dropped 2-4 on 20% of kills, so the chance stays; the owner then asked for
  0-x drops under 50% to be fixed, so it is 1 on 20%.
- Why: not given.

## 2026-12-25: Basic weapons come from skilling too
- Decision: "I want a base 1-90 range that can be obtained solely by skilling like the armours we just reworked", for the weapons of every style. On Claude's check and
  list: "Go with the list" (chosen over the same list with new arrows for 30, 50 and 70).
- Why: swords had all ten tiers, but bows and staves had only Hunter's horn weapons at 30, 50 and 70: effect gear, 18 to 86 minutes of work each where a wooden one takes 3 to 5.
- Approved list (tree's Woodcutting level; monster that also drops the logs):
  - Willow (worn at 20): the tree opens at 24, was 30; the Skeleton. **Hickory** (30): 34; the Troll, in place of Willow. **Mahogany** (50): 52; the Harpy.
    **Ebony** (70): 70; the Will-o'-Wisp.
  - Bows are made at the tree's level and staves 2 later. Stats are the horn weapons' of that level, without the ammo saving; horn stays as the effect option.
  - Skyshard Ore, the one basic metal no monster dropped, comes from the Frost Giant too, in place of part of its Starsteel Ore.
  - The new woods are for bows and staves only: no totems, pyres or planks. The monster-only weapons (Troll Club, Wraith Blade, Drakefang, Reaper's Scythe) stay as extras.
- The looks: "Build it", on `mockups/basic-weapons` (six bows and staves, each with an outline no other tier has), and the whole list was built the same day.
- Claude chose while building: the new trees' times and XP sit on the curve of the trees around them; Hickory staves take 10 Mud glyphs, Mahogany 10 Smoke, Ebony 14 Magma. The trees'
  places: an archers' green (Hickory), a jungle temple (Mahogany), a waterhole at sundown (Ebony).
- The new drops keep to "Monsters drop much less of the basic materials", decided the same day in another session: brought in line when the two were merged (built at about 62% of the
  skill's rate, now 1 to half that stack on 25% of kills, Starsteel 20%), and the Skeleton's coins stay as they are.

## 2026-12-25: Armour sets get gloves and boots (mockups/gloves-boots)
- Decision: every plate, leather and robe set gets gloves and boots, five pieces in all. The owner said yes to a mockup of tiers 1, 5 and 10 first, made after the new
  basic sets were in.
- Why: "it feels more complete as a player to gear up a full set". Effect gear (Hunter's gloves and boots) stays useful because they plan "an enchantment feature to
  arcana", with "something that turns items into enchantments to apply to another piece of gear".
- Rejected: Claude's first advice, to keep the two slots for effect gear only.
- Order: gloves and boots, then enchanting in Arcana, then effect gear from drops only one monster has.
- Details (Claude's proposals, seen by the owner before the go-ahead): a set's defence is split over the five pieces and its total stays the same (plate at bronze's scale: 3, 8, 5, 2, 2;
  it was 4, 10, 6), so monsters need no change; a glove or boot takes 1 bar, hide or fabric; Hunter's three sets stay three pieces, and its gloves and boots keep an effect and no
  stats; its Crocskin Boots become Mirecroc Boots. For enchanting: same slot only, one a piece, the item is used up, and it can be taken off again for glyphs.
- Looks: the owner approved the mockup the same day, "yes, build all 60 pieces into the game". The other seven tiers of each style follow it. Built.
- Claude's calls while building: the Bone Helmet, Golem Helm and Frostplate lose defence by the same split, or one rare piece would beat its set's; gloves and boots don't count towards your
  armour tier, so effect gear never lowers it.

## 2026-12-25: Basic gear comes from skilling, combat only adds to it
- Decision: every style has basic gear "that can be crafted from obtaining skilling", one tier every 10 levels up to 90. Combat stays "a source of materials to
  supplement the Skilling grind". Drops only one monster has are for later gear "with effects or enchantments or something".
- Why: "I don't like the idea of a fabric that is basically just cloth that already exists being used as a crafting material, especially when it's only dropped from
  enemies" (about Shroud). Six leather tiers and seven robe tiers had no skilling source.
- Approved, from Claude's list (skilling source; monsters that also drop it). It replaces parts of the two 2026-12-24 lists below. **New set**, * new to gather:
  - Leather: 1 Leather (Wild Hare; Cow, Goblin), 2 Hard Leather (Badger*, Hunter 10; Bandit, Wild Ox), 3 Snakeskin (Marsh Adder*, 18; Barrow Viper), 4 Pigskin (Wild
    Boar; Troll), 5 **Crocskin** (Mire Crocodile; Troll Cave), 6 Frostfur (Snow Fox*, 50; Snow Wolf), 7 **Stonehide** (Stoneback Lizard*, 62; Stone Golem),
    8 Shadowhide (Shadow Panther*, 70; Wraith), 9 **Mammoth** (Woolly Mammoth*, 80; Frost Giant), 10 Rifthide (Rift Bison*, 90; Rift Stalker).
  - Robes, all woven by Crafting: 1 Linen (flax; Cow), 2 Cotton (cotton; Bandit), 3 Wool (rabbits, Husbandry 20), 4 **Thistledown** (Thistle Patch*, Foraging), 5 **Lotus**
    (Lotus Pond*, Foraging 44; Giant Spider), 6 **Sea Silk** (Clam Bed*, Fishing 52; Harpy), 7 Mothsilk (Moth Cocoons*, Foraging 64; Gem Moth), 8 **Nightbloom**
    (Foraging* 72; Will-o'-Wisp), 9 **Emberweave** (Ember Cotton*, Farming 80; Phoenix), 10 Astral (Rift Cocoons*, Foraging 90; Astral Titan).
  - Stats, wear levels and Crafting XP stay with the tier; armour a player owns becomes the new set of its tier. Troll, Wyvern and Drake Hides keep dropping (offerings and
    potions use them); Wyvern Scales, Spider Silk, Harpy Feather, Wispweave and Phoenix Plume stop until the effect gear exists.
- The owner's change: "swap thisledown and wool so wool is t30 instead". The list had Thistledown at tier 3 and Wool at tier 4, so Claude took it as Wool tier 3 (worn at 20)
  and Thistledown tier 4 (worn at 30), and asked the owner to confirm, as "t30" could also mean worn at 30.
- Tier 10: "open tier 10 by skill level alone". The Rift Vein, Rift Bison and Rift Cocoons open at level 90; The Hollow Star gets another reward than the Rift Vein.
- The looks of the 8 new sets (`mockups/basic-gear`) and that reading of the swap: "this is fine, build it". Built the same day.
- Details (Claude's choice): the Thistle Patch opens at 28, as 30 is Marsh Herb Beds'. The Hollow Star gives +5% Mining speed for good in the Rift Vein's place, also to players
  who finished it. The Rift Bison lives in a new hunting land, the Riftlands. Bog Hide is called Croc Hide. A fibre or a scale that stopped dropping became its tier's new
  material. Robes from tier 4 sell for less, as their cloth is woven now, not a rare drop. Weaving gives about three quarters of sewing's XP, or Crafting would take under 400 hours to 99.

## 2026-12-25: Robes line up with leather: Crafting levels, XP and early defence
- Decision: "yes, make both changes", on Claude's proposal: robes take the Crafting levels and XP of the leather of their tier, and early robes block more.
- Why: "How can we bring this in line with the other styles?" Robes opened 1 to 6 Crafting levels after leather, and tiers 1 to 3 had half of plate's defence
  where later ones have 80% (leather goes from 75% to 90%).
- Details (Claude's choice): proposed as about 60% climbing evenly to 80%. It climbs 60, 63, 65, 74, 80%, a little slower in the middle, because at an even climb some
  robes tied the leather piece of their tier, and robes block the least. Tiers 5 to 10 keep their defence.

## 2026-12-25: Archery and Sorcery save ammo through their skill trees
- Decision: "Archery and sorcery should have a ammo preservation chance for the skill tree".
- Why: counting the work of making your own ammo, Archery took about 940 hours to 99 and Sorcery 780, over the 250 to 500 the owner wants.
- Rejected: Claude's suggestion of making arrows and glyphs about 3 times cheaper.
- Details (Claude's choice): the trees' first side nodes, in the sockets left for them, so no talent is lost: Recover Arrows beside Scavenger, Spare Glyphs
  beside Transmute, 14% a rank to 70%, at most 90% with horn weapons and the Staghorn set. With it Archery takes about 460 hours and Sorcery 410, ammo included.

## 2026-12-25: Pen rounding, Golden Rams, misplaced levels and the balance tool
- Decision: "Fix 2, 3, 4, 5" of Claude's list of open issues: pens rounded produce down, Golden Rams paid too much, some levels didn't line up, and
  `Tools/Balance` tested Archery and Sorcery with no weapon.
- Why: four Golden Rams made about 70,000 coins an hour where most level 50 work makes 3,000 to 16,000; the Gold Ring, Willow Staff, Glowcap Brew and
  Starbloom Tonic opened long before their ingredients; amulets and the Willow Bow came long after they could be worn.
- Details (Claude's choice): the Golden Fleece keeps the owner's price of 2,500 but takes 18 harvests to grow; what a harvest leaves over is kept for every animal.
  Levels moved, not recipes, and never the level gear is worn at. A test now holds the rule (CONTENT_RULES "Levels line up").

## 2026-12-25: Every skill takes 250 to 500 hours to 99
- Decision: "I want exp rates to be between 250-500h for a 99."
- Why: "The higher end is for things with a lot of utility like crafting, where players will be using it a lot."
- Details (Claude's choice): hours are counted as in the audit the owner answered: base speed, no upgrades or boosts, every material gathered and made
  by you; combat counts the fighting alone. A test holds every skill to it. Crafting went from 90 to about 475, Fletching 241 to 410, Cooking 263 to
  400. Farming and Husbandry fit it both ways: chores alone just under 500, everything full just over 250. Combat's three styles changed by one number, so
  Archery and Sorcery (about 260) stay quicker than Melee (350). Construction and Devotion (320-340) stay at the low end: few other skills use what they make.

## 2026-12-25: Sorcery is much cheaper to keep up
- Decision: "rebalance the sorcerery to be much less to sustain".
- Why: from the audit: at high levels an hour of casting took about 40 hours of gathering and writing glyphs, against about 2 for Archery.
- Details (Claude's choice): the same bark makes 5 times the glyphs; spells cost what they did. It now matches Archery's arrows level by level (a test holds
  it), and each glyph sells for less so Inscription earns about the same coins.

## 2026-12-25: The Trading Post replaced the Exchange; Construction is basically done
- Decision: "Exchange is off because it's now the trading post. Construction is basically done, that was leftover." The docs no longer call one paused
  and the other a work in progress.
- Why: as above.

## 2026-12-24: The Eat button waits 1.5 seconds, auto-eat 3
- Decision: "Make it so the manual eat cool down is only 1.5 seconds" and "Put auto eat at 3s" (both were 4, one shared wait).
- Why: not given.
- Details (Claude's choice): Steady Breath waits as long as auto-eat. The Deadly tag counts auto-eat only. Any bite, by hand or not, starts both
  waits over. At 3 seconds, monsters that swing every 3 to 3.4 seconds gave you a bite for every hit, so you could beat them with no armour, against the
  2026-12-17 rule that no armour dies. The 7 of them now swing every 2.9 seconds with a lower max hit, but for the Frost Giant (food used in their tier's armour is about the same).

## 2026-12-24: The last item icons go in the game: furniture, animals, workplaces, boats, maps, ribbons (mockups/item-icons)
- Decision: "Yes, put them in and merge", to the 93 icons of sheets 22 to 25. The rooms of the house keep the furniture drawings they had, as said with the sheets.
- Why: not given. (Told with the sheets: an icon fills its frame, so in a room a stool would stand as big as a wardrobe.)

## 2026-12-24: Chickens and Goblins drop less loot
- Decision: "Goblins and chickens give way too much loot", so both are cut.
- Why: the owner's complaint. An hour of either was worth about 5,200 coins, against 3,100 for the Cow and 3,300 for the level 14 Wild Ox, and Chickens
  gave the most items an hour of any monster.
- Details (Claude's choice): Chicken to about 2,300 coins an hour, Goblin to about 3,200, between the Cow and the Wild Ox (`EarlyLootStaysSmall` test).
  Smaller and rarer stacks of nearly everything; shrimp and logs leave the Chicken, tin ore, iron ore and cabbage seeds the Goblin. The Goblin's copper ore
  stays as its signature material, and both keep the raw meat the owner asked for (15-30% a kill).

## 2026-12-24: The session streak is removed
- Decision: Remove the "session streak" mechanic. The "SESSION STREAK: n" count beside the target in the work scenes is gone. Combat's kill streak ("×12") stays, as it wasn't named.
- Why: not given.

## 2026-12-24: The jewellery, totem and lockpick icons go in the game (mockups/item-icons)
- Decision: "Build and merge", to the 64 icons of sheets 19 and 20.
- Why: not given.

## 2026-12-24: The potion, glyph and relic icons go in the game (mockups/item-icons)
- Decision: "Yes, put them in, merge both, and start the jewellery", to the 55 icons of sheets 16 and 17. They and the food icons go to `main`; jewellery,
  totems and Thieving's finds are drawn next.
- Why: not given.

## 2026-12-24: The food, fish and farm icons go in the game (mockups/item-icons)
- Decision: "Yes, put them in and start on the potions", to the 123 icons of sheets 12 to 14. Potions, incense, glyphs and relics are drawn next.
- Why: not given.

## 2026-12-24: Food icons: no plate behind cooked food (mockups/item-icons)
- Decision: "No plate behind cooked food". A cooked fish or cut is the raw one browned, with the grill's bars on it. Applies to every cooked food icon.
- Why: not given (said on seeing the cooked fish drawn on a round white plate).
- Rejected: the plate behind every cooked fish and roast.

## 2026-12-24: The robes' fabrics are drawn again (mockups/item-icons)
- Decision: "Use the folded fabrics and put them all in": set B of `10-fabrics` (each cloth a folded square; Harpy Feather and Phoenix Plume are feathers),
  and the 36 leather and robe icons and 4 hides go in the game with them.
- Why: "The fabrics look bad", of the first ones, where every fabric was a different thing.
- Rejected: the first fabric icons; set A, a bolt with a length hanging off it.

## 2026-12-24: The material icons go in the game, the newest leather and robes are drawn next (mockups/item-icons)
- Decision: "Yes, draw the 36 and put the 89 in". The wood, ore, bar, gem, hide, cloth and Hunter icons are in. Snakeskin, Pigskin, Shadowhide
  and the nine new robes, with their hides and fabrics, are drawn next (the entry above).
- Why: not given (the new sets stood out next to the redrawn ones).
- Details (Claude's choice): 88 went in, as the Tanned Hide is gone (the Fox Pelt took its place and is in the new sheet). Bog Hide is crocodile skin,
  because only the Mire Crocodile gives it.

## 2026-12-24: The weapon and armour icons go in the game (mockups/item-icons)
- Decision: "Yes put them in and start the next group", to the 219 new weapon and armour icons. That includes: no glow round the top tiers, and
  one boot, glove or arrow where the old icons showed a pair or a bundle.
- Why: not given.

## 2026-12-24: Every other item icon is redrawn in the new look (mockups/item-icons)
- Decision: "Yes draw them", to redrawing all the item icons the shop's round left out (634), weapons and armour first, with a sheet of each group
  shown before it goes in the game.
- Why: not given (they are to match the standard below).

## 2026-12-24: One look for all item and gear icons (mockups/shop-icons)
- Decision: "A for everything except the gloves and outfit, do B for those." And: "make sure to note that this is the standard for all item and gear icons".
  The rules are in `CONTENT_RULES.md`, "Item and gear icons".
- Why: "I like the shaded style but for icons and such I want them to be a little easier to read".
- Rejected: set B for the tools, upgrades and crew (piggy bank, open book, hats, whistle); set A's outfit and gloves; the first round's detailed icons.
- Details (Claude's choice): the other skills' tools, outfits and gloves, the spyglasses and Cartography's upgrades were redrawn to match in the same go.

## 2026-12-24: Shop icons keep the shading but read at a glance (mockups/shop-icons)
- Decision: icons get the shaded style in a simpler form: few tones, big shapes, one clear object. (The pick: the entry above.)
- Why: "I like the shaded style but for icons and such I want them to be a little easier to read. Try some simpler mockups".
- Rejected: the first round's detailed icons, as drawn.

## 2026-12-24: Sorcery's robes, one fabric a tier, by Crafting alone
- Decision: "Build and merge with the new names and looks", on a proposal of one fabric a tier: 1 Linen (flax), 2 Cotton, 3 Shroud (Skeleton), 4 Wool (Husbandry),
  5 Spider Silk (Giant Spider), 6 Harpy Feather (Harpy), 7 Mothsilk (Gem Moth), 8 Wispweave (Will-o'-Wisp), 9 Phoenix (Phoenix), 10 Astral (Astral Titan; its look stays).
  Glyphs come out of robes: a hat takes 1 fabric, a bottom 2, a top 3, and 1 thread each.
- Why: magic armor should be "of similar design" to the leather rework; "I think it should just use crafting for the gear since ranged only uses crafting too".
- Rejected: keeping the old names and looks and changing only the materials; glyphs staying in the recipes.
- Also approved, from the proposal: robes a player owns become the set of the same tier; Cloth stays for furniture, workplaces and the Cotton set; Skeletons lose the
  extra coins the leather change gave them.
- Details (Claude's choice, not yet approved): Wool Cloth takes 8 Wool, so it takes about as long to get as the fabrics round it. Linen and Cotton robes sell for less
  than Apprentice and Initiate did (Cloth's price is used elsewhere, so it stays). The Astral Titan's coins went down a little for the silk. The new enemies' levels, numbers
  and other drops (mushrooms, feathers and bird nests, gold ore and gems, silverbark, ironwood and coal), all within the side-income rules. The looks of the nine sets, the
  fabrics and the five enemies.

## 2026-12-24: Archery's leather, one animal a tier
- Decision: "Build and merge", on a proposal made from the owner's own list: 1 basic leather ("Add cows as a killable enemy in the second combat
  area"), 2 hard leather ("Add an animal with a thicker hide"), 3 snakeskin, 4 pigskin, 5 troll hide, 6 frost fur, 7 wyvern (scales and hide),
  8 undecided, 9 drakehide, 10 rift hide.
- Why: the sources should follow the progression of the sets; "I don't want studded leather".
- Also approved, from the proposal: tier 8 is Shadowhide from the Wraith; the Snow Wolf gives frost fur (Frost Giants come 25 levels too late);
  the ox and the viper for tiers 2 and 3; trolls drop the pigskin; armour a player owns becomes the set of the same tier; the Tanned Hide is the
  Fox Pelt; Bog Hide is only the Mire Crocodile's.
- Details (Claude's choice, not yet approved): Boar-Tusk Gloves take 150 Pigskin, not the 200 proposed, because a boar takes 20s to catch now (its
  hide sells for more), so the hunting is as long as before. Ramhorn Gloves take Pigskin too: no beast gives Thick Hide any more. The new
  animals' other drops (flax, clay, silver ore, fur, a little beef), and the looks of the animals and the three new sets.

## 2026-12-24: Combat's strip and monsters slide out as drawers (mockups/combat-drawers)
- Decision: "1 full, 2 fitted".
  - The strip (Rotation, Style, Food, Gear) comes out from under the scene, as wide as the page and with its numbers. A button at the bottom left of the
    animation bar toggles it, and it starts in view.
  - The Route from town box is how you choose the area. Clicking an area's icon slides its monsters out from under the box, clicking it again retracts them.
    Their box is fitted to their cards.
- Why: the strip starts in view "so the player never misses it and toggling it off is their choice"; the headers were to be "simplified in terms of ease of
  access", the monsters "in their own box rather than appearing as a header section".
- Rejected: a small strip with names only; a monsters' box as wide as the page.
- Details (Claude's choice, told to the owner with the mockup): the monsters start out; a hidden strip comes back on reload, as the eye button's list does; the
  route loses its own fold arrow; the strip no longer scrolls away with the list. Told after building: the First Day step that asks for a kill takes the monsters out
  once if they were put away.

## 2026-12-24: The Shop's new Skills tab is built; Trading Post and Reaper's Hall follow it in portrait only
- Decision: "Build the shop but keep the trading post how it is except in portrait mode, make it work like the shop and remove the clerk from
  view in the portrait mode only. Same with the reaper"
  - Shop: the Skills tab of `mockups/shop-phone`, upright and on wide screens.
  - Trading Post: wide screens stay as they are. Upright: the portrait half of `mockups/trading-post-skills`, no merchant.
  - Reaper's Hall: wide screens stay as they are. Upright: works like the Shop, no Reaper.
- Why: portrait had "too many small icons and such to click through", and a keeper there is "too much wasted space. But only on portrait."
- Rejected: the Trading Post's new landscape (`mockups/trading-post-skills`, `wide-*`).

## 2026-12-24: No shopkeeper on upright phones (mockups/shop-phone)
- Decision: the Shop has no shopkeeper in portrait, with any setting; the shelves get the room. Landscape keeps him, with the picked thing and
  the buy box lined up with his counter. Built the same day with the new Skills tab.
- Why: "it's too much wasted space. But only on portrait."
- Replaces: the counter between the shelves and the card on upright phones (2026-12-23, Claude's choice then).

## 2026-12-23: Welcome back report, new layout (mockups/welcome-back)
- Decision: "Build it in the game", after commenting on a mockup of the report:
  - The name is plain text, not on a wooden plank, and the line under it ("Your adventure continues") is gone.
  - Proficiency sits beside the level-up and fills the rest of its row; the small skill cards go in the row under it.
  - The "Your action" section is gone; whether the action still runs, or why it stopped, is a tag beside the time away.
  - Achievements are behind a trophy button at the top left with a red number; clicking swaps the window to their list and back. "Hide it
    when empty".
- Why: "i dont like the wooden plate. just do normal text. this is player facing."; "Your action" was "redundant" with the proficiency card.
- Details (Claude's choice): news the report used to leave out (overtime, temp workers, blessings, abilities, rotation slots, quest steps, Soul
  Ward) is small tags under the loot; the red number stays after you look (both told to the owner before building); the shack found while away
  gets a card like a hidden place; foremen are cards above the loot; "2% to 11" sits beside LEVEL UP, not the name, so long names fit.

## 2026-12-23: The Star Philter may go over the side-income limit
- Decision: "Leave Star as it is". While one is open, another skill's rare drops can pass 75% of their home skill's rate: bird nests (up to 84% from
  Woodcutting, 78% from Thieving) and the Wizard Tower heist's diamonds (77%).
- Why: not given beyond the choice. It was put to them as a level 92 philter that runs out, with the rule still holding at normal rates.
- Rejected: keeping Star's drops under 75%.

## 2026-12-23: Arcana makes philters, magical potions (mockups/philters)
- Decision: "Build all six philters", as the mockup shows them: Storm, Mist, Mirror, Midas, Void and Star, each made with Arcana from a finished
  Herblore potion and glyphs. That includes the two asked about: Star makes pets, wish orbs and rare drops 25% likelier, Midas pays coins.
- Why: potions should come from more than one source: "herblore could produce more grounded potions and alchemy in arcana can produce magical ones".
- Details (Claude's choice, not yet approved): Midas pays for what your hired workers gather too (as a Fortune potion's extra does), not for plots, pens
  or foremen. Mirror's free action comes after every 11th of yours; it gives XP and loot but no totem bonus and no pet roll. Storm's leftover never
  crits, bleeds or heals.

## 2026-12-23: The eye button goes beside the minimise arrow (mockups/eye-button)
- Decision: "A, by the arrow": top right of a skill page's header, left of the button that minimises it, with a gold edge while the list is
  hidden. Replaces bottom right over the scene from 2026-12-15.
- Why: not given beyond the pick (they asked for a better place). Claude recommended it: both buttons hide part of the page, and it stays put
  when the header is minimised.
- Rejected: B, in the header's icon row; C, the corner of the animation bar.

## 2026-12-23: The eye button forgets on reload
- Decision: a skill's hidden list comes back when the game is reloaded; it is remembered per skill only while you play. Replaces "saved per
  skill" from 2026-12-15.
- Why: "so players are never confused and it saves per session".
- Details (Claude's choice): entering a profile counts as a reload, so switching adventurers brings the lists back too.

## 2026-12-23: Hunter part 3: three armour sets (mockups/hunter)
- Decision: "Build Hunter part 3". Bearhide, Wolfpelt and Staghorn, with the design's materials, stats and bonuses.
- Why: not given beyond the go-ahead; they had said Hunter's gear can sit at the same tier as other gear and "just" have "cool effects".
- Details (Claude's choice, not yet approved): the bonus counts only while you fight with the set's own style, as its accuracy and max hit do. It adds to
  gear that does the same (Crocskin Boots, Ramhorn Gloves, a horn staff). Crafting levels 66 to 68, a group of their own called Hunting Sets, a piece
  sells for 1.2 times its materials. "Equip best" picks a set's piece over one with the same stats, but better stats still come first.

## 2026-12-23: The daily board is always a board (mockups/daily-board)
- Decision: with Living light off, the Daily tasks page is a framed cork notice board with the tasks pinned to it, as mocked up ("Build the
  board"). Built the same day. It replaces three plain cards.
- Why: it follows the rule below: "the daily task board would be something the character can interact with".
- Details (Claude's choice): the papers, stamp, plank and seals are the ones from the Living light page; the old notices round them are only
  decoration; the board also shows while a bought background is worn. With Living light on the page is as before.

## 2026-12-23: Player-facing and character-facing UI
- Decision: every piece of UI is one of two kinds. "Player-facing UI", which only the person playing the game sees, looks like Combat's
  "Route from town" box. "Character-facing UI" is what the player's character would see and could interact with, such as the daily task board.
- Why: "this is UI that only the player, as in the person playing the game, would see"; "character-facing UI is UI that would be seen by the
  character the player is using. for example the daily task board would be something the character can interact with".
- Details (Claude's choice): character-facing UI is drawn as the object it is, with Living light off too; it's decided per box, not per page; the
  examples in README "UI style". Looks approved earlier stay until a new mockup is approved.
- Open: whether player-facing pages lose their wooden title planks and ribbons, and which kind the parchment tips, the wiki, completion
  log and Statistics books, and the Bank are.

## 2026-12-23: Hunter part 2: rare finds, capes, boots and gloves (mockups/hunter)
- Decision: "Build Hunter part 2". The six rare drops and the nine pieces, with the design's numbers.
- Why: not given beyond the go-ahead.
- Later, on the owner's word: part 3 (the three armour sets), which is what the Crowned Antler, Dire Pelt and Great Claw are for.
- Details (Claude's choice, not yet approved): Crafting levels 18 to 95, a group of their own called Hunting Gear, a piece sells for 1.2 times its
  materials. Frostpaw Boots do nothing in the Cautious stance, which waits for the monster's swing (slower monsters would only slow you down).
  "Better in the bank" only marks a piece that does more of the same thing, never a different effect. Daily tasks skip recipes that take 40 or
  more of one material.

## 2026-12-23: Softer keep doors after the slam
- Decision: once the doors are shut, the change to the adventurer's colours and the Welcome back card should both come in gently.
- Why: "the animation after the doors close when selecting a profile is a little stiff. first off the UI color switch is really fast. and
  the "welcome back" pops up very suddenly".
- Details (Claude's choice): the colours ease over 0.8 s, the card fades in over 0.6 s as they finish; the portrait fades and settles instead of
  popping from nothing; the doors stay shut about a second longer.

## 2026-12-23: Hunter goes in the game, part 1 first (mockups/hunter)
- Decision: "Build Hunter part 1". The design and the page's look are approved; part 1 is the skill itself: beasts, bait, materials, shop, ranks,
  pet, horn weapons and barbed arrows.
- Why: not given beyond the go-ahead.
- Later, on the owner's word: part 2 (the rare drops, capes, boots and gloves), part 3 (the three sets).
- Details (Claude's choice, not yet approved): the horn weapons are the Horn, Titanhorn and Starhorn Bow and Staff (Crafting 42 to 76). Trapper's Gloves
  make a beast's chance drops 25% more likely, as the rare drops they were meant for come in part 2. The page has no rare-drop line until then. On a phone only
  you show in the scene, as a trap and its beast fill it; the tag counts the crew. The places behind the cards are
  borrowed from Combat and Foraging, as in the mockup.

## 2026-12-23: Hunter keeps bait: the right one makes catches quicker (mockups/hunter)
- Decision: Hunter has a bait system. You need a specific bait for quicker catch times. A check box next to the bait turns it off, and
  it is off by default.
- Why: "i do like the idea of a bait system. you need a specific bait for quicker catch times"; "add a check box next to the bait to disable it, and
  keep it disabled by default".
- Details (Claude's choice, not yet approved): one bait per beast, all items the game already has (Raw Salmon for the Great Bear, Willow
  Logs for the River Beaver). 20% less time a catch; one bait lasts 5 catches; each beast remembers its own
  box. A slot top right of the scene is the same switch for the beast being hunted.

## 2026-12-23: Hunter gear is made from lots of materials, not trophies (mockups/hunter)
- Decision: Hunter's gear takes a significant amount of certain materials, and maybe a rare drop from specific animals. No trophies.
- Why: "i dont want gear to be made with trophies, i wanted it to be made with a significant amount of materials of certain types, and
  maybe a rare drop from specific animals". The trails that led to trophies weren't clear either ("i dont get the trail stuff").
- Rejected: a guaranteed trophy from two hours on one beast (the alpha) as the way to make each piece.
- Details (Claude's choice, not yet approved): trails, alphas and trophies are gone altogether (bait came back: the entry above). Pieces cost about half an hour of
  hunting (wear 10) to 2.5 hours (wear 60 and up). Six beasts from level 55 have a rare drop, about one every 3-5 hours, each used in
  one piece; sets need it for the body only.

## 2026-12-23: Hunter's design is the base for its page (mockups/hunter)
- Decision: go on from the written design (13 beasts, trails and alphas, trophies, new materials and gear) to a mockup of the page.
  The page's look isn't approved yet and nothing is built.
- Why: not given ("Mock up Hunter page").
- Details (Claude's choice): beasts are grouped by place. The first pictures had trails and trophies; see the entry above.

## 2026-12-23: Hunter (planned skill): no rate rule on feathers or hides, normal tool upgrades
- Decision: three rules for the Hunter skill being planned (nothing built yet). Monsters keep their hide drops when Hunter gives hides
  too, with no side-rate rule on hides. Feathers have no side-rate rule from any skill or monster. Hunter gets the five shop tool
  upgrades like every other skill. Its gear may sit at the same tier as other gear and differ by its effects.
- Why: "monsters can have hides, feathers dont have a true "source" so theres no rule for it. hunter shouldnt skip the upgrades";
  "im completely okay with having gear as certain tiers as others and just having cool effects".
- Rejected: Claude's suggestion that Hunter skip the tool upgrades to save starsteel bars.
- Details (Claude's choice): no drop rate changes; the tests stop holding feathers and hides (`NoSideRule`), and a monster that drops
  feathers needs no other signature material.

## 2026-12-23: Five new hidden places (mockups/hidden-nodes)
- Decision: build ideas 1, 3, 4, 5 and 10: Wild Hive, Smuggler's Stash, Driftwood Cove, Crystal Geode, The Dragon's Hoard.
- Why: not given.
- Rejected: for now, 2 Cold Forge, 6 Wild Herd, 7 Forgotten Garden, 8 Ghost Ship, 9 Ice Hole.
- Details (Claude's choice): which tile each is on (README "Hidden nodes"); the numbers; honeycomb sells for 9 and heals 62; the cove also
  gives basic bark, as every log tree does; the Hoard's rare find is 2-4 starsteel bars; the stash pays about half a guarded strongbox and
  stealth adds nothing; a foreman's crew gets none of the hive's extra speed.

## 2026-12-23: Charted-land nodes become hidden surprises, one tile each
- Decision: the six nodes Cartography opens in other skills are each found by charting one exact tile, which takes 25% longer. That is
  the only sign that the tile is special.
- Why: "make it so theyre specific hidden surprises that a single tile exploration gives. make those ones take 25% longer as the only
  'indicator' that theyre 'special'".
- Rejected: the old rule (chart 2 to 12 tiles of a land), which the locked card spelled out.
- Details (Claude's choice): which tile each is on (README "Hidden nodes"); longer means 25% more surveys, not slower ones; no list, wiki
  page or log names one before it's found; they don't count toward a skill's 100% proficiency, only add to it; saves that had already
  opened one keep it.

## 2026-12-23: Trading Post: the merchant stands where the other shops' keepers do (mockups/trading-post-clerk)
- Decision: keep the page mostly as built, but move the clerk to the Shop's and the Reaper's shop's spot: top right behind a counter, over the
  card; on phones, between the stall and the card. Built the same day ("Build it").
- Why: "keep mostly how we have it but adjust the clerk to be in the same spot as the reaper shop and the basic shop as well".
- Details (Claude's choice, in the mockup): the signs hang over the stall only, so on narrower screens just the picked one is named; the
  stall on phones is about a third lower to make room for him, and short phones leave him out. Built: he moves without Living light too, as
  part of the stall (Reduce motion holds him still).

## 2026-12-23: Quest steps get the strip over the list too (mockups/quest-strip)
- Decision: build all five mocked-up strips: the five steps with a place of their own show it, and their own thing to work, in the animated
  strip at the top as well.
- Why: not given ("Mock up the top strip", then "Build all five strips").
- Rejected: nothing.
- Details (Claude's choice, in the mockup): four are always at night, as on their pages; the feather trail follows the hour. Each tells a small
  story over five goes. In the build: coins from the reeds fly to you without filling the basket, and when you stop, the strip goes back to
  the last ordinary node.

## 2026-12-23: Quest steps get places of their own (mockups/quest-backdrops)
- Decision: build all five mocked-up backgrounds: Wade the Hollow Reeds, Slip past the Lightkeepers, Follow the Feathers, Stake out the
  Coop and Dig up Fallen Starstone each show their own place behind the skill page while you work them.
- Why: not given ("can you mockup a background change for some of the nodes in quests?", then "Build all five").
- Rejected: nothing. The other five steps weren't mocked up: four are done at your own bench, and Chart the Rift's Edge is on
  Cartography's map.
- Details (Claude's choice): as bright as the plants' and jobs' places (45%); a still with Living light off; no upright versions for phones,
  as with the plants and jobs.

## 2026-12-23: The Reaper's Hall becomes a sinister shop (mockups/reaper-shop)
- Decision: his Hall is laid out like the Shop and the Trading Post, but looks more sinister. Built as the mockup shows ("Build the Reaper's shop").
- Why: "make it similar to the shop and trading post but make it more of a sinister looking shop".
- Rejected: today's page with solid cards (A), and tiles with a card beside them (B), both in mockups/reaper-solid.
- Details (Claude's choice, in the mockup): the Reaper as shopkeeper with a raven, a torn black and blood-red awning, black wood with bones and
  teeth, toe tags for prices, his Keep as a barred shelf. In the build: with living light off, a still picture of his counter hangs over the
  card; a full Keep goes on to more barred shelves.

## 2026-12-23: The Shop is a store: cabinet, counter and shopkeeper (mockups/shop-rework)
- Decision: build the mockup as shown, shopkeeper included: one layout for all four tabs, goods on a cabinet's shelves with price tags, the
  picked thing on the counter with its card under it, and the store behind it redrawn.
- Why: "can you mockup a rework for the shops background and UI?", then "Build the shop".
- Replaces: Supplies starting folded (2026-12-22): everything stands on two shelves now, with a button per skill. The Skills tab's tiles
  and the phone's folding lists (2026-12-22) are shelves too.
- Details (Claude's choice): without living light the cabinet and card stay, on the plain page, and the card shows the picture. On upright
  phones the counter sits between the shelves and a shorter card, a short phone drops the counter, and the search box opens from a
  magnifier. "Sell all unlocked" no longer repeats the coins, which stand beside it.

## 2026-12-23: Trading Post: the deal card as the Shop's Skills card, your items on the shelf (mockups/trading-post-rework)
- Decision: in the mockup's market stall (option A), the card for the picked good looks like the Shop's Skills card (solid, ◆ rules, a strip of
  boxes, two numbers, the ribbon). Your items stand on the shelf with hanging paper tags, as in the Shop rework's Sell tab; what's for sale stays
  in crates. Built the same day ("Build it"), with a new Sell all button and without the line under the title.
- Why: "the blurry boxes are starting to not fit the ui design well in many areas but theyre necessary for the node design"; then, with a
  picture of the Skills card, "make it look like this and make "your items" look like items"; then, with a picture of the Shop rework, "mockup the
  sell icons to look like this (the buy is fine since its a trading post they should be in crates)".
- Rejected: option B, the trader's ledger (an open book); the deal card as frosted glass, a wooden board or a paper slip; your items as the
  bank's tiles.
- Details (Claude's choice): the strip's boxes are the amounts, as growing piles; a tag shows what the stall pays for all you have of it.

## 2026-12-23: Tip boxes as pinned notes (mockups/tip-boxes)
- Decision: build look B: each "New to you" tip is a pinned parchment note with a brown ink drawing of the moment. The line under
  GOT IT ("Each tip shows once. Turn tips off in Settings, Help.") goes.
- Why: not given ("build b, remove the text under the "got it" button though").
- Rejected: A, a wooden plank over a colour scene; C, three pictures in a row; D, a small card in the corner.
- Details (Claude's choice): the words are unchanged, with the key ones in red ink; the notifications question keeps its old look.

## 2026-12-23: Combat headers and route on solid bars, tabs centred (mockups/combat-headers)
- Decision: build option A: the route from town and the area's name on solid bars, as the group headers on skill pages, with the
  Areas / Dungeons tabs centred.
- Why: "the headers are hard to see in combat and the area selection as well"; "make the "area/dungeon" buttons centered and clean up the
  ui in minor ways".
- Rejected: option B, titles on wooden planks and a dark plate under each area.
- Details (Claude's choice, in the mockup): "kills" after a locked area's count with a small bar once it's started; the flavour line (and
  why it's locked) under the area's name; "+ Queue" beside Fight; the Slayer task at the right of the tabs, shortened with "..." when
  there's no room (4:3 screens); Gear a little wider so its three chips fit on one line.

## 2026-12-23: Slayer, and dungeons found with Cartography (mockups/slayer)
- Decision: build both together: Slayer as a board of wanted posters, and the Troll Cave as the first dungeon, on a Dungeons tab of the
  Combat page.
- Why: not given ("Build both"). Earlier: "i want to add the "slayer" skill, but im not sure how to go aboutit", "what if we added
  dungeons that can be found in the cartography skill".
- Rejected: Slayer tasks first, the dungeon later.
- Details (Claude's choice, told to the owner): a Swap button on each poster, torn posters go back up free, a smaller chest below Slayer
  35, a WANTED tag on monster cards, dungeon steps in the queue. Lakeheart Cave and Whitepeak Summit, in the mockup's list, aren't
  built or shown yet. All numbers are first guesses from the kill rates. The cave's three monsters are drawn in the new enemy style, with moves of their own.

## 2026-12-23: Slayer bounty points, and why they're wanted
- Decision: Slayer's points are called "Slayer bounty points", and a Slayer task has a chance of a random line saying why its target is
  wanted, "most funny, some serious".
- Why: not given.
- Details (Claude's choice): half the posters have one; five lines per monster and dungeon (four funny, one serious) and eight that
  fit any monster. The full name shows on the page's total and in messages; prices and headings on the Slayer page say "bounty points".

## 2026-12-23: All 19 enemies redrawn, bigger, with real moves (mockups/enemies-redraw)
- Decision: build all 19 as mocked up, and draw the player smaller in fights to make room.
- Why: "can you upgrade the combat enemies visuals"; on size: "if the player needs to "shrink" to make room for bigger enemies, thats fine";
  then "Build all 19".
- Details (Claude's choice, in the mockup): fighters are drawn at 2x in place of 3x, the size of the living backdrop's pixels; the
  icons are head-and-shoulders portraits; the drake and the Hollow Star strike from a distance.

## 2026-12-23: The areas behind the Combat page redrawn, at 45% (mockups/combat-areas-fancy)
- Decision: build the eleven redrawn areas, at 45% strength like the other redrawn pages (option B). The same places as before.
- Why: the owner asked for "the same thing but fancier and upgraded", then picked the brightness ("Build at 45%"). Claude had
  recommended 45%.
- Rejected: showing them at 20% (option A); a drake circling over Drake's Spire: "i want the dragon to stand on the volcano like
  the original, not fly back and forth"; redrawing the strip you fight in, at the top of the page, to match ("Leave the strip").
- Details (Claude's choice): the people, beasts and buildings added to each area, as listed with the mockup, and the upright
  scenes for phones, drawn with the build.

## 2026-12-23: Mix and match outfits, in four parts (mockups/outfit-parts)
- Decision: build the mockup: an outfit is a head, a body, legs with boots and hands, each picked on its own.
- Why: the owner asked for parts "so players can mix and match", then "Build mix and match".
- Rejected: feet as a fifth part (too few pixels to notice).
- Details (Claude's choice): owning an outfit gives all its parts, prices and level 99 unlocks unchanged; a robe covers the legs, so it gives
  none; a mastery outfit's golden tool is offered while any part of it is worn; colours stay shared (one tunic colour for every cloth part).

## 2026-12-23: Skill bar on the left, right or bottom; the bottom one is sections (mockups/skill-bar-side)
- Decision: build the landscape-only "Skill bar" setting (left, right or bottom) with bottom look B: a tab per section, the picked one's
  skills beside it.
- Why: not given ("Build with bottom B"). Earlier: "i want the bottom ones to accomodate for new skills in the future".
- Rejected: A (every icon in one bar, which Claude recommended).
- Details (Claude's choice): one line of skills while everything fits, a second line once it doesn't, sideways scrolling only past that,
  worked out from the content list so a new skill needs no layout work.

## 2026-12-23: Fishing's waters redrawn, at 45% (mockups/fishing-fancy)
- Decision: build the redrawn waters, shown at 45% (option B). Only with living light on, as the other redrawn skills.
- Why: "make the fishing backgrounds the same thing but fancier and upgraded"; why B over A: not given ("Build B at 45%").
- Rejected: A, the new art at the old 20%.
- Details (Claude's choice, told to the owner): Leviathan's Pool gets a water of its own (it shared the Abyssal Trench's). The waters
  still take all of the time of day's light, so they are darker and bluer at night. The stills with living light off are unchanged.

## 2026-12-23: Achievements leads the Collection section
- Decision: Achievements is the first entry under Collection in the sidebar, above Pets and Completion log.
- Why: not given.

## 2026-12-23: No black bar under the feet at work
- Decision: remove the black bar under the characters' feet in the work scenes too, as fights already had.
- Why: not given ("Remove the black bar").
- Rejected: leaving it, which would have saved redrawing about 100 MB of outfit pictures.
- Details (Claude's choice): a soft shadow takes its place, as in fights, so nobody floats. The solid black strips under dock jobs,
  barn jobs, farm chores, spells and rites became soft shadows too: beside the new feet they read as the same bar.

## 2026-12-23: Worn gear redrawn, and shown wherever you wear it (mockups/worn-gear)
- Decision: build the whole mockup: a shape of its own for every tier of armour and weapon, matching icons, gear that never showed
  (skilling outfits, skill gloves, stealth gear, capes, boots) drawn on you, and you in the Gear window.
- Why: not given ("Build all of it").
- Rejected: building only the gear shown in fights.
- Details (Claude's choice): while you work, your skilling outfit shows over the default Adventurer look only; an outfit picked in
  Appearance wins (proposed to the owner, who didn't change it). Jewellery stays undrawn: at this size it would be a pixel or two. The
  Cutpurse's Knife and Shuttered Lantern don't show at work, as your hands hold the job's tools.

## 2026-12-23: Menu sounds are parchment, with a bell on hover (mockups/ui-nav-sounds)
- Decision: build set B (Parchment) for every menu sound, but with set C's (Chime) hover sound.
- Why: not given ("build parchment everything but chimes hover sound"). The hover sound was open to change too ("you can change
  the hover sound too").
- Rejected: A (Timber: wooden knocks and latches); C (Chime: small gold bells) for the rest.
- Details (Claude's choice): one press makes one sound, so these replace the click and never add to it. Ordinary buttons keep
  the click. Tabs, filter chips and entries in a book's list share the tab tick; links and Back in a book turn the page.
  The mockup's tabs rose very slightly in pitch from left to right; the game's don't: on paper it
  is hardly a pitch.

## 2026-12-23: The bank card's lists are centred and start folded
- Decision: in the bank only, an item's "Where to get it" and "Used for" are centred, fold up, and start closed.
- Why: not given.
- Details (Claude's choice): every item you pick starts closed, so nothing is remembered between items. Hover cards stay as they were.

## 2026-12-23: Settings centred, with a search box
- Decision: the settings tabs and cards sit centred under the "Settings" header, and the page gets a search bar.
- Why: not given ("can you center the settings box and tabs under the "Settings" header. and add a search bar").
- Details (Claude's choice): the box sits right of the header, as the Shop's does. It searches every tab at once and shows
  the matches together, so you don't need to know which tab a setting is on.

## 2026-12-23: No node name on the animation bars
- Decision: the chip at the top right of a skill's animation bar that named the node you're using is gone, in every skill.
- Why: not given ("remove the chip that says what node youre using on the top right of the animation bars").
- Details (Claude's choice): Farming's and Husbandry's chips stay: they show the time to the next harvest or baby, not a node.

## 2026-12-23: Statistics as a record book
- Decision: build look A: Statistics as an open book like the wiki's, with a bookmark tab per chapter.
- Why: not given ("Build A, record book"). The ask was a look "that matches recent things like the quest window ui rework and wik
  window rework".
- Rejected: B, parchment sheets pinned up like the quests (`mockups/statistics-book`).
- Details (Claude's choice): green leather like the completion log's album (the wiki's book is brown). XP, coins and total level show at the same
  time. Each skill has a second, darker colour for paper. Hitpoints is left out of the shares of your time: it trains
  along with your combat style, so fighting would count twice. "Paid out" is everything ever paid; what isn't counted by name is one
  line, "Shop and fees".

## 2026-12-23: Food in Cooking's scene is in proportion to the cook
- Decision: food being cooked is drawn small (about two thirds of the old size, shrimp half) and never leaves the bar.
- Why: "make it so the cooking food isnt so big in the animation bar. the shrimp is massive and cuts off".

## 2026-12-23: The completion log is a collector's album (mockups/completion-rework)
- Decision: build look A: the wiki's open book in green leather, finds mounted on the left page, the picked one on the right.
- Why: the owner wanted it to match "recent things like the quest window ui rework and wik window rework". Why A over the others:
  not given ("Build A, the album").
- Rejected: B (a pinned notice per chapter, like the quest log) and C (a curio cabinet with a drawer per chapter).
- Details (Claude's choice): ten chapters instead of Items / Pets / Monsters, pages that turn, a "Missing only" button, and a contents
  page behind the red ribbon. As before, items and pets not found yet stay "???" but say where to get them.

## 2026-12-23: Combat areas on the Cartography map are looks only (mockups/combat-areas-map)
- Decision: the Cartography map shows the base combat areas in the order you reach them, as scenery. It doesn't open areas or start fights.
- Why: the owner: "i wanted the cartography map to only visually match the combat area progression for base combat". The two didn't line up before (Hollow Marsh was next to town on the map, five areas weren't on it).
- Rejected: pins on the map with each area's monsters and a Fight button (Claude's suggestion).
- Decision: built with the trail (option A, "Build with trail"): a dotted line to each area once it's open. Why: not given.
- Rejected: the places without a trail (option B).
- Details (Claude's choice): the landmarks are always on the map, under the fog; an area's name and its trail show once it's open in
  Combat. Names hide when zoomed far out, where they would pile up.

## 2026-12-23: Achievements as a hall of banners
- Decision: build option B: a banner per skill on the keep's wall, monsters as trophies, the picked one's steps and Next up at the right.
  The rolled-up end of a banner is always right behind the step being worked on, never between two steps.
- Why: "build B, but make sure the rolled up portion is always behind the current one theyre working for, some of them look like the
  rolls are randomly in the middle between tiers". (The mockup had moved the roll along with progress inside a step.)
- Rejected: option A (a row per skill with diamonds and squares, `mockups/achievements-layout`).
- Details (Claude's choice, told to the owner): Collection and Wealth have two big banners each; what is neither a step nor a
  monster is a small "feat" tile under the wall; progress inside a step shows as a bar in the card, not on the banner.

## 2026-12-23: Thieving's marks match the player's style
- Decision: the ten people you pickpocket are redrawn like the player characters: pixel by pixel, with floating hands.
- Why: not given ("update the thieving NPCS to look like the modern character designs"). Replaces "Townsfolk keep their look" in the
  2026-12-22 floating hands entries.
- Details (Claude's choice): each keeps their hat, colours and what they carry, so they are still known at a glance. Quest
  portraits and the Bandit monster are not part of this.

## 2026-12-23: Quests on parchment, as pinned notices (mockups/quest-parchment)
- Decision: build look A: the quest log as parchment slips on pins, the picked quest on a big pinned sheet.
- Why: "i want the quest descriptions to show up on parchment and the quest list to show up as something that matches". Why A over
  the others: not given.
- Rejected: B (rolled scrolls with ribbons and seals) and C (one ruled guild ledger with a charter).
- Details (Claude's choice): it shows with living light on or off, and the ink colours don't follow the player's own colours.

## 2026-12-23: Rare babies at 15%
- Decision: a plain pair's baby is a rare 15% of the time, up from 3%.
- Why: the owner took Claude's suggestion ("Raise rares to 15%"). With babies taking 4 to 12 hours, 3% meant about 5 to 17 days for
  a kind's first rare; 15% makes it about 1 to 3 days.
- Rejected: keeping 3%.
- Unchanged: 25% with one rare parent, always with two.

## 2026-12-23: Breeding takes 4 to 12 hours a baby
- Decision: a pair has a baby every 4 to 12 hours, instead of a chance at every 10-minute harvest (about 2 an hour at best).
- Why: "breeding should be good income but take longer than normal harvests. like 4-12 hours to get a breed". An audit had found a
  tended White Bison pair making about 277K coins an hour.
- Rejected: cutting what bred animals sell for (Claude's suggestion).
- Details (Claude's choice, told to the owner): the wait is a sure one that fills up, not a dice roll, so it always lands in the
  range; happiness and maxed needs decide where in it (12h neglected, 5h happy, 4h happy and maxed), for every animal alike;
  taking a parent out starts over, so rares can't be swapped in at the last moment.

## 2026-12-23: Audit fixes: crew XP, farm time, queue estimates; the Thieving pet waits
- Decision: fix three bugs from the gameplay audit: workers cutting your XP (clicking, Thieving knockouts), Farming time and pet
  rolls counting twice during a chore, and queue estimates for Thieving crews. Leave the Thieving pet alone for now (stunned time
  doesn't count towards it, so it takes longer than other pets).
- Why: "fix 1. fix 2. fix 3. leave 4 alone for now."; no reason given for leaving the pet.
- Rejected: none.

## 2026-12-23: Devotion's living light temple redrawn, at 45% (mockups/devotion-fancy)
- Decision: build the redrawn temple into the living light setting, for no patron and all seven gods, wide and upright, at 45%
  strength (option B: the cards' own frosted glass stays at 20%). Same scene as before.
- Why: the owner asked for it to be "as detailed as sailing and woodcutting" and "basically be the same scene, just better
  details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice, listed with the mockup): arches, stained glass, the god's sign carved round the walls, altar
  offerings and candles, and extra things for each god. Korrath's sword, Varkhul's hammer and Meridane's trident sit lower so the
  top edge doesn't cut them off; Solenne also holds a sickle, Pellwick a hand of cards, Meridane a pearl. The still temple
  (setting off) is unchanged.

## 2026-12-23: The title screen's keep hall (mockups/menu-bricks)
- Decision: build option B, the keep hall: castle stone, two leaded windows the light comes from and a flagstone floor, for adventurers with no scene of their own.
- Why: the owner asked for "a better visual for the background brick texture and the rays of light", then picked it ("build the keep hall"); no
  reason given for B over A. Claude had recommended B, as the light then has somewhere to come from.
- Rejected: A, the same bricks redrawn with light that falls on them.
- Details (Claude's choice, told to the owner): the adventurer is about 7% smaller so their pixels line up with the wall's; the hall keeps its own colours
  whatever the background colour theme (the keep doors, now the same stone, still take it); no gold bar under the feet.

## 2026-12-23: Inscription's living light library redrawn, at 45% (mockups/inscription-fancy)
- Decision: build the redrawn library into the living light setting, wide and upright, at dawn, day, dusk and night, at 45%
  strength (option B).
- Why: the owner asked for it "as detailed as sailing and woodcutting", "basically the same scene, just better details", then
  picked the brightness ("Build it at 45%"). Claude had recommended 45%, as the detail gets lost at 20% and the other redrawn
  skills show at 45%.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice, listed with the mockup): the windows share one valley, so there is one sun or moon and not three; rune
  glass in the windows; glyphs, scrolls and crystals on the shelves; a desk with a quill that writes by itself, a basket of scrolls,
  a pile of tomes and an owl; a book that puts itself back; runes rising off the rug. The still library is unchanged.

## 2026-12-23: Questing's living light guild hall redrawn, at 45% (mockups/questing-fancy)
- Decision: build the redrawn guild hall into the living light setting, wide and upright, at 45% strength (option B).
- Why: the owner asked for "the same thing but fancier", then picked the brightness ("Build it at 45%"). Claude had recommended
  45%, as the detail gets lost at 20% and the other redrawn rooms show at 45%.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice, listed with the mockup): a shelf with a keepsake from each quest, a stained-glass guild star, banners
  and shields, red thread between the notices, a chest and a carpet; a dragon circles the castle. Always day, and no hearth in the
  upright room (its glow only), both as before.

## 2026-12-23: Thieving's ten job places redrawn, at 45% (mockups/thieving-places-fancy)
- Decision: build the ten redrawn job places into the living light setting, at 45% strength like the alley (the cards' own
  frosted glass stays at 20%). The same ten places as before, wide only.
- Why: the owner asked for the mockup after the alley was built ("Mock up job places"), then picked the brightness ("Build
  them at 45%"). Claude had recommended 45%: at 20% the background went nearly dark whenever a job started.
- Rejected: showing them at 20% (option A).
- Details (Claude's choice): the people, animals and buildings added to each place, as listed with the mockup. With the
  setting off, jobs still keep the still alley.

## 2026-12-23: Thieving's living light alley redrawn, at 45% (mockups/thieving-fancy)
- Decision: build the redrawn alley into the living light setting, wide and upright, at 45% strength (option B: the cards'
  own frosted glass stays at 20%). Same scene as before.
- Why: the owner asked for it to be "as detailed as sailing and woodcutting" and "basically be the same scene, just better
  details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): the clock tower, the lookout with a rope, the WANTED bills, the ivy and the loot sacks are new,
  pointed out in the mockup. The still alley (setting off) is unchanged.

## 2026-12-23: Foraging's 13 plant scenes in detail, at 45% (mockups/forage-scenes-detailed)
- Decision: build the 13 redrawn plant scenes as shown, at 45% strength (option B: the cards' own frosted glass stays at 20%).
- Why: the owner asked for "the 13 plant scenes in the same detail" as the tent, then picked the brightness ("Build at 45%").
  Claude had recommended 45%, the same as Woodcutting's trees, as 20% hides most of the detail.
- Rejected: showing them at 20% (option A).
- Details (Claude's choice, shown in the mockup): landmarks added to the same places (a cottage, a village spire, a barn and
  cart, a windmill, a cock, a hare, a lighthouse, sailing boat and puffins, willows, a stag), and the marsh warmer. As with the trees, they
  replace the stills too, so living light off shows the same picture still, and they take half of the hour's tint.

## 2026-12-23: Farming's living light farm redrawn, at 45% (mockups/farming-fancy)
- Decision: build the redrawn farm into the living light setting, wide and upright, at 45% strength (option B: the cards'
  own frosted glass stays at 28%).
- Why: the owner asked for the background to be "as detailed as sailing and woodcutting" and "basically be the same scene,
  just better details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 28% hides most of
  the detail.
- Rejected: showing it at 28% (option A).
- Details (Claude's choice): the cards' glass stays the farm by day but takes the time of day's light, as over the still
  farm (a little greyer at dusk than the mockup's, which used the dusk farm). The still farm (setting off) is unchanged.

## 2026-12-23: Husbandry's living light barn redrawn, at 45% (mockups/husbandry-fancy)
- Decision: build the redrawn barn into the living light setting, wide and upright, at 45% strength (option B: the cards' own
  frosted glass stays at 20%). The same barn with everything in its place, still following the time of day.
- Why: the owner asked for it "as detailed as sailing and woodcutting", and "basically be the same scene, just better details",
  then picked the brightness ("Build B at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): the cat keeps its round but is solid, as the owner asked of Crafting's, and walks at that cat's pace,
  so the round takes 77 seconds instead of 24. The upright barn gains door leaves, a window, the rope, a dozing cat and a hen,
  as shown in the mockup. The still barn (setting off) is unchanged.

## 2026-12-23: Foraging's living light tent as detailed as Woodcutting and Sailing (mockups/forage-tent-detailed)
- Decision: build the detailed tent into the living light setting, wide and upright, in place of the plainer one of the day
  before. Every prop stays where it was, and so do the 45% strength and half of the hour's tint.
- Why: the owner asked to "make it as detailed as sailing and woodcutting", as "basically the same scene, just better
  details", then approved the mockup ("Build it in game"). This replaces "something like arcana" (below) for the tent.
- Rejected before, still so: 11 baskets and props overlapping. The room between the props stays.
- Details (Claude's choice): three small additions, a potted ivy, a patch on the canvas and birds outside. The still tent
  (setting off) and each plant's own place are unchanged.

## 2026-12-23: Smithing's living light lava works redrawn, at 45% (mockups/smithing-fancy)
- Decision: build the redrawn lava works into the living light setting, wide and upright, at 45% strength (option B: the
  cards' own frosted glass stays at 20%). Same scene and layout as before.
- Why: the owner asked for it to be "as detailed as sailing and woodcutting" and "basically be the same scene, just better
  details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): the river now flows left, so the wheel turns the right way to lift full buckets; the quay,
  lanterns, obsidian and salamander are small additions, listed with the mockup. The still lava works (setting off) are unchanged.

## 2026-12-22: Fletching's living light workshop redrawn, at 45% (mockups/fletching-fancy)
- Decision: build the redrawn workshop into the living light setting, wide and upright, at 45% strength (option B: the
  cards' own frosted glass stays at 20%). The same room with the same props.
- Why: the owner asked for it "as detailed as sailing and woodcutting" and to "basically be the same scene, just better
  details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): a few props moved so none overlap; small additions, pointed out in the mockup as easy to drop
  (a log pile, a bow's drawing, a hank of strings, a shelf under the bench, green lower panels, an archery range and a robin
  outside). The still workshop (setting off) is unchanged.

## 2026-12-22: Mining's living light is a crystal cavern, at 45% (mockups/mining-cavern)
- Decision: build the mockup into the living light setting, wide and upright, at 45% strength (option B), in place of the
  lantern-lit wall. The cards' own frosted glass stays at 20%.
- Why: the owner asked for "an upgrade to the mining skills background live light image", "as detailed as sailing and
  woodcutting", then approved it ("Build it at 45%").
- Rejected: showing it at 20%, as the wall was (option A).
- Details (Claude's choice): what stands in the cavern, and that it looks the same at every hour, as it is underground. The still
  tunnel (setting off) is unchanged.

## 2026-12-22: Cooking's living light pantry redrawn, at 45% (mockups/cooking-fancy)
- Decision: build the redrawn pantry into the living light setting, wide and upright, at 45% strength (option B: the cards'
  own frosted glass stays at 20%).
- Why: the owner asked for it to be "as detailed as sailing and woodcutting" and "basically be the same scene, just better
  details", then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice, listed with the mockup): a garden view in the window, tiles behind the counter, a lantern in each
  dresser and a copper pan on the rail; upright, three copper pans and no lanterns. The still pantry (setting off) is unchanged.

## 2026-12-22: Crafting's living light workshop redrawn, at 45% (mockups/crafting-fancy)
- Decision: build the redrawn workshop into the living light setting, wide and upright, at 45% strength (option B: the cards'
  own frosted glass stays at 20%).
- Why: the owner asked for it "as detailed as sailing and woodcutting", "basically ... the same scene, just better details",
  then picked the brightness ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): props added to fill bare spots (wall timbers, dyed yarn, an apron, a rope coil, a trunk, bench
  drawers, a cushion for the cat), pointed out in the mockup with the offer to take any out. The cat shows at 55% over the
  brighter room (30% over the still one), so it is still easy to spot. The still workshop (setting off) is unchanged.

## 2026-12-22: Herblore's living light cellar redrawn, at 45% (mockups/herblore-fancy)
- Decision: build the redrawn cellar into the living light setting, idle and brewing, wide and upright, at 45% strength
  (option B: the cards' own frosted glass stays at 20%).
- Why: the owner asked to "make it as detailed as sailing and woodcutting", then picked the brightness ("Build it at 45%").
  Claude had recommended 45%, as most of the new detail is lost at 20%.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): the still room (setting off) is unchanged. On a PC the cards still cover most of the cauldron,
  as before, which the mockup pointed out.

## 2026-12-22: Arcana's living light sanctum redrawn, at 45% (mockups/arcana-fancy)
- Decision: build the redrawn sanctum into the living light setting, wide and upright, at 45% strength (option B: the
  cards' own frosted glass stays at 20%).
- Why: the owner asked for it to be "as detailed as sailing and woodcutting", then picked the brightness ("Build it at
  45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): always night, as before. The upright one leaves out the brazier, globe, candelabra and telescope,
  for room. The still sanctum (setting off) is unchanged.

## 2026-12-22: Foraging's living light tent redrawn at Arcana's level of detail, at 45% (mockups/forage-tent-fancy)
- Decision: build a redrawn forager's tent into the living light setting, wide and upright, at 45% strength (option B: the
  cards' own frosted glass stays at 20%), with the detail lowered from the approved mockup to "something like arcana".
- Why: the owner first asked for "a more detailed base foraging live light background behind the nodes", then, while it was
  being built, "can you lower the detail so its something like arcana". Claude took that to mean a calm wall,
  a few big plain props with room between them and one glowing centre.
- Rejected: the busy first version (every surface textured, 11 baskets, props overlapping); showing it at 20% (option A).
- Details (Claude's choice): the still tent (setting off) and each plant's own place are unchanged, and the tent takes half
  the hour's tint, as the trees' places do, since it has a sunset of its own.

## 2026-12-22: Construction's living light house redrawn, at 45% (mockups/construction-fancy)
- Decision: build the redrawn house into the living light setting, wide and upright, at 45% strength (option B: the cards'
  own frosted glass stays at 20%). Same eight builds at the same levels.
- Why: the owner asked for the background to be "as detailed as sailing and woodcutting", then picked the brightness
  ("Build it at 45%"). Claude had recommended 45%, as 20% hides most of the detail.
- Rejected: showing it at 20% (option A).
- Details (Claude's choice): the time of day moves on with each build (dawn at the ruin, dusk at the manor), pointed out in
  the mockup with the offer to keep it all daytime. The still workshop (setting off) is unchanged.

## 2026-12-22: Construction's scene is one living builder's yard (mockups/construction-strip)
- Decision: build the mockup: one open-air yard for every recipe, following the time of day, with the player's own house going up behind at the skill backdrop's eight levels. Six kinds of work, every piece made from the item's own sprite, a pile or hand cart that fills over five.
- Why: the owner asked for "a rework of the construction animation bar that matches the new live light standard", then approved the mockup ("Build it in game").
- Details (Claude's choice): low pieces are built on a table, so one hammer motion fits every size. The Potted Fern is potted (with the bricks' motion) and the Red Rug is dyed on an easel. On a phone with a crew nobody has a pile, for want of room.

## 2026-12-22: Woodcutting's own forest as detailed as its trees' places
- Decision: the living light forest behind the tree list (shown while you chop nothing) is redrawn to the detail of the 11
  tree places below, and the great oak's foot is redrawn as part of its trunk.
- Why: the owner asked to "update the base woodcutting living light background to match the detail of the new ones", and
  said the oak's base "doesnt fit with the tree".
- Details (Claude's choice): a waterfall, a felled pine and a sleeping fox; 45% strength like the tree places, as 20% hid
  most of the detail. Still pines only, with no bare trunks in front (the 2026-12-21 rule).

## 2026-12-22: Shop Skills tab is shelves of tiles with a card (mockups/shop-skills-fit)
- Decision: build option B: a shelf of small tiles per group (Upgrades, Crew, Gear) and the picked one's card at the right, like the Sell tab.
- Why: the owner asked for a layout "so it doesnt have to scroll down", then picked B ("this one"); no reason given for B over A.
- Rejected: A, a grid of same-size cards that keeps every Buy button on the page. Claude had suggested A, as B takes two clicks to buy.
- Details (Claude's choice): it opens on the first thing you can buy, and training gear keeps its amounts (×1 to ×500) on the card. Upright phones keep the folding list.

## 2026-12-22: Shop Supplies start folded
- Decision: every header on the shop's Supplies tab starts collapsed.
- Why: not given ("make supplies start with every header collapsed").
- Details (Claude's choice): one you open stays open next time, like the game's other folds; open or closed choices from before are dropped, so everyone starts folded.

## 2026-12-22: Title screen and loading screen redrawn (mockups/menu-rework)
- Decision: build the mockup: the title screen keeps its parts and places but shows more of the scene on one pixel size, and each slot shows its adventurer's place and skill; the loading screen is the city's gate at the time of day.
- Why: the owner asked for "a visual rework of the existing main menu and loading screen that is mostly just a better looking version of what already exists", had the loading screen's gates redrawn to "look more like city gates from the outside instead", then approved it ("Build it in game").
- Rejected: the first loading screen, which looked at the gates from inside the keep.
- Details (Claude's choice): the planks, ribbon and settings gear are the ones built since the mockup. An idle or fighting adventurer stands in front of the keep's bricks, as before. Paved places, rooms and boats get no grass in front.

## 2026-12-22: Settings rearranged, with new options (mockups/settings-layout)
- Decision: build the whole mockup: six tabs (General, Graphics, Sound, Alerts, Saves, Help) with explanations always showing, a gear on the title screen, and the new settings (text size, graphics preset, reduce motion, battery saver, proficiency, daily and area alerts, import from a file, sharing the save file on phones). The preset only sets the scene switches. Text size scales the whole UI, not just the text. Android gets its own "save to" screen where iOS gets the share sheet.
- Why: the owner asked to "see what can be improved, reorganized, added", then approved the mockup ("Build all of it"). The preset, text size and Android details were Claude's choices while building.
- Rejected: none given.

## 2026-12-22: The audit's three design questions
- Decision: finished daily tasks not claimed by midnight pay out automatically ("pay auto"); an animal taken out of a pen and put back keeps its needs ("keep stats"); short actions' daily amounts stay as they are ("leave be").
- Why: not given.
- Details (Claude's choice): the bonus pays too when all three were finished. In the bank animals are only a count, so one that lived in a pen goes back in before a new one, and is the last to be sold or butchered.

## 2026-12-22: Store the graphs as changes, and fix the audit's clear bugs
- Decision: the statistics graphs save only the skills whose XP moved between samples, with old saves still loading, and the clear bugs from the code audit are fixed. The audit's three design questions (unclaimed daily rewards at midnight, needs of an animal taken out and put back, daily amounts for short actions) are still open.
- Why: the owner asked "the graphs take that much info?" (two thirds of a save), then: "yes, fix the graph storage and the clear bugs".

## 2026-12-22: Hewn oak title planks and rolled banner buttons (mockups/plank-ribbon)
- Decision: build plank A (one hewn oak board, rough sawn ends, nails) and ribbon B (a banner whose ends curl into rolls, no tails) for every plank and ribbon in the game.
- Why: not given. The owner asked for mockups of the plank title bar and the ribbon button, then picked "plank a ribbon b".
- Rejected: planks B (iron-bound) and C (walnut guild sign, gold rim), ribbons A (folded satin, tails) and C (pointed pennant). Claude had suggested plank C with ribbon A.
- Details (Claude's choice): sizes stay as they were (the mockup's ribbons were a little taller).

## 2026-12-22: First Day plays out in scenes, dawn to night (mockups/first-day-living)
- Decision: build the mockup: every step's dialog is set in its own place at its own hour, with Hale and you in it, one talk box, and a trail of nine pictures in place of "STEP 1 OF 9". The offer is at his camp at dawn, the farewell there at night under the tear, and the sidebar card shows the step's place. Words, goals and rewards unchanged.
- Why: the owner asked for "a visual rework for the intro quest", then approved the mockup ("Build it in game").

## 2026-12-22: Sailing's backdrop redrawn in living light (mockups/sailing-backdrop)
- Decision: the harbour and every voyage get a redrawn place of their own, with new vessels, pier and mirrored water; portrait shows each voyage's place. The moving clouds, sun and moon, casting off and the slide between places stay. With the setting off the same places show, held still, since the redrawn vessels wouldn't match the old scenes.
- Why: the owner asked for "background art rework in living light style for sailing as well", then approved the mockup ("Build it in game").
- Rejected: none given.

## 2026-12-22: Achievements, pets and proficiency milestones are announced once
- Decision: no "Achievement" or "Pet found" banner over the skill scene. Achievements keep the plaque at the bottom; pets keep the full-screen moment (or the toast with it off). The scene banner (2026-12-21) now only shows proficiency milestones, and a milestone is a toast only when that scene isn't on screen.
- Why: the owner noticed achievements popping up twice in two different ways, then chose to remove the pet banner and to show milestones once too.

## 2026-12-22: Crafting's cat is solid and livelier, its rug redrawn
- Decision: the workshop cat must not be see-through, must look better as it moves and walk a little faster; the red rug on the floor is redrawn. Built as a grey tabby on its own solid layer, walking 14 px a second instead of 9, with a patterned, fringed rug; the scene above the recipes matches.
- Why: the owner: the cat "is semi transparent", "needs to look better during its animations and it needs to walk a little faster", and the red carpet "looks bad".

## 2026-12-22: A more detailed Cartography map (mockups/detailed-map)
- Decision: build the mockup: the same world painted at 32 px a tile instead of 10. Points of interest are drawn as places, with a small corner sign while open and none once explored, and show only once their tile is charted. The ice wall and the sky keep their old art.
- Why: the owner asked for "a more detailed version of the current cartography map", then approved the mockup ("Build detailed map").

## 2026-12-22: Woodcutting's trees each get a fancy place, at 45%
- Decision: build the 11 redrawn scenes behind the tree list (`mockups/tree-scenes-fancy`) as shown, at 45% strength
  (option B: the cards' own frosted glass stays at 20%).
- Why: the owner asked for the tree backgrounds to be made fancy; no reason given for the brightness (Claude had
  recommended 45%, as 20% hid most of the new detail).
- Rejected: keeping them at 20% (option A).

## 2026-12-22: A mastery outfit for level 99 in each skill (mockups/mastery-outfits)
- Decision: build the mockup: 23 outfits, one per skill, free and unlocked at 99 (skills already there count). Look only. Colours are fixed except the skin, gold trim is the shared 99 mark, and the trade's tool is an extra weapon choice while the outfit is worn.
- Why: the owner asked for "a character cosmetic for 99 in each skill as an unlock", "an outfit", then approved the mockup ("Build it in game").
- Details (Claude's choice): called "mastery outfits" because the shop's "skilling outfits" (+5% XP gear) already exist. Several earned at once share one pop-up.

## 2026-12-22: The Home is a map-sized window with a side window (mockups/home-window)
- Decision: build the mockup: the house cut open in a window the size of the Cartography map, rooms with 6 wall and 7 floor rows, and a side window like the map's for picking, placing and building furniture. It replaces the strip rooms and Edit mode.
- Why: the owner asked for "a larger window to work with "the size of the cartography map"" where the player "places furniture with a side window similar to the nodes", then approved the mockup ("Build it in game").

## 2026-12-22: The Reaper's Hall and the Trading Post get living light backdrops at 60% (mockups/hall-post-living)
- Decision: build both mockups at 60% strength with frosted cards (skill pages show theirs at 20%). The Hall has one scene; the Trading Post one per time of day. Part of the Living light backdrops setting.
- Why: the owner asked for "a living light background design for the reapers hall and trading post", then approved the mockup ("Build both at 60%"). Claude's reason for 60%: the cards cover most of both pages, so 20% would barely show.

## 2026-12-22: The Bank is a vault and the Shop a general store (mockups/bank-shop-living)
- Decision: build both mockups: living light rooms behind the two pages, which keep their layouts. The bank's grid stands in an iron rack with gold and chests below it; the shop's tabs hang from an awning, its sections sit on shelves, and a counter runs along the bottom. Shown only with living light backdrops on.
- Why: the owner asked for "nice backgrounds" for the bank and shop that "make sense and mostly keep their forms", then approved the mockup ("Build both in game").

## 2026-12-22: Backgrounds are full scenes, and replace the skill backdrops (mockups/backgrounds)
- Decision: build all 12 redrawn backgrounds. While one is worn, the pages' own backdrops (skills and the like) are off.
- Why: the owner asked to "redo the background options", approved the mockup ("Build all 12"), and added "make it so selecting a background disabled skill backgrounds".
- Details (Claude's choice): same names and prices, so owned ones carry over. It covers the Combat, Daily tasks, Quests, Bank, Shop, Trading Post and Reaper's Hall backdrops too; Plain stone brings them back. The work scenes and fights at the top of a page stay. Upright phones show a third of the scene. Previews in the shop are still pictures.

## 2026-12-22: No button cosmetics; outfits and look weapons are bought
- Decision: the ability to change how buttons look is removed. The character's outfits and weapons, free until now, become cosmetics sold for coins.
- Why: not given ("can you remove the ability to change the button cosmetics?"; "add the current character outfits and weapons as purchasable cosmetics").
- Details (Claude's choice): bought button looks are refunded at their price; the outfit and weapon worn now stay owned; the default outfit and weapon, empty hands and colours stay free; Gravecloth stays the Reaper's Hall's. Outfits 75K-300K, weapons 50K-250K.
- With mastery outfits (added the same day): those stay free at level 99, with whatever they hold.

## 2026-12-22: Fletching's scene is one bowyer's workshop (mockups/fletch-strip)
- Decision: build the mockup: one workshop for every recipe, open onto an archery range and following the time of day. Bows are strung, arrows shaved, feathered and tipped, and a rack or barrel fills over five. As close up as the other scenes.
- Why: the owner asked for Fletching's bar "to match the recent upgrades", adding "it doesnt need to be in many settings, only one", then approved the mockup ("Build it in game").

## 2026-12-22: Smithing's scene is one living forge (mockups/smith-strip)
- Decision: build the mockup: one forge for every recipe, a furnace and pallet for bars, an anvil and crate for gear. Still no hearth, tool rack or weapon wall behind the smiths (2026-12-18).
- Why: the owner asked for Smithing's animation bar "to match the recent upgrades", with "only one" location, then approved the mockup ("Build it in game").

## 2026-12-22: The wiki is an open book (mockups/wiki-book)
- Decision: build the mockup: the list on the left page (it turns pages instead of scrolling), the entry on the right with a picture of its place, bookmark tabs for the kinds, one page at a time on an upright phone. Replaces the results grid and slim card of 2026-12-20.
- Why: the owner asked for a wiki "that is a book with the list on the left page and the description on the right", then approved the mockup ("Build it in game").
- Details (Claude's choice): the flavour line replaces only summaries that repeat the page; crops, animals, thieving, gear, food and skills keep their rules text under it. A tab's count shows when you point at it.

## 2026-12-22: Sailing's scene is a living strip (mockups/sailing-strip)
- Decision: build the mockup: a place and motion for each of the 16 jobs, a shore that slides past on voyages, workers in their own skiffs, and one ship with you at the wheel and each hired sailor at a station. As close up as the other scenes; phones get a shorter ship so the whole of it fits.
- Why: the owner asked for "a rework for the sailing animation bar art to match the recent upgrades", then approved the mockup ("Build it in game").

## 2026-12-22: Cooking's scene is one living kitchen (mockups/cook-strip)
- Decision: build the mockup: one kitchen for every recipe, following the time of day, where only the station changes (range, cauldron, brick oven, tea table, butcher's block). The food cooks with the action, then hops onto a serving table; burnt dishes go up in smoke.
- Why: the owner asked for Cooking's animation bar art "to match the recent upgrades" and "it doesnt need to be in many locations, only one", then approved the mockup ("Build it in game").

## 2026-12-22: Upright phones show one worker and a "+3 WORKERS" tag (mockups/crew-portrait)
- Decision: in portrait only, a crew that doesn't fit the work scene shows you and the first worker, and a "+3 WORKERS" tag counts the rest. Landscape keeps the whole crew.
- Why: the owner asked how to fix the crowded crew on portrait, then: "do the +3 workers but only on portrait".
- Rejected: the crew sharing your target (Claude's pick), two rows, everyone at 2x.

## 2026-12-22: Devotion's scene is a living shrine per god (mockups/devotion-strip)
- Decision: build the mockup: the place follows the patron god, not the pyre. Laying a log, swinging the censer and throwing on the offering; the fire grows over five burns and the god answers on the fifth. Incense is made at a stone bench there. As close up as the other scenes.
- Why: the owner asked for Devotion's bar "to match the recent upgrades", then approved the mockup ("Build it in game").

## 2026-12-22: Inscription's scene is one magical library (mockups/inscription-strip)
- Decision: build the second mockup: one tower library for every recipe, magic over desk work (open hands conduct, the work hangs over an altar, the quill writes by itself).
- Why: the owner: "it only needs to be in one place, not many settings", then of the first version "i want inscription to be more magical", then approved the second ("Build it in game").
- Rejected: the first version (a scribe writing at a desk with a quill in hand).

## 2026-12-22: Arcana's spells are living strips (mockups/arcana-strip)
- Decision: build the mockup: a living place per well and a laboratory the six alchemy recipes share, the glyph over the hand, and a job that five casts finish. Workers have the floating hands, as the barn chores' do.
- Why: the owner asked for "a rework for the arcana animation bar art to match the recent upgrades", then approved the mockup ("Build it in game").

## 2026-12-22: Herblore's scene is a living strip (mockups/herblore-strip)
- Decision: build the mockup: six living places shared by the 14 potions, a brew that shows the recipe's herbs, the stir and the dipped flask, and a rack that five potions fill. As close up as the other scenes; a crowded phone shows only your rack.
- Why: the owner asked for Herblore's animation bar "to match the recent upgrades", then approved the mockup ("Build it in game").

## 2026-12-22: Crafting's scene is one living workshop (mockups/craft-strip)
- Decision: build the mockup: one workshop for every recipe, following the time of day, where only the bench work changes (wood, jewellery, leather, cloth, clay, glass). The piece takes shape on the bench and hops into a crate. As close up as the other scenes.
- Why: the owner: "since its just crafting it can be in a single workshop and not need many area changes, if any", then approved the mockup ("build it and merge").

## 2026-12-22: Workers and foremen get the floating hands too
- Decision: the hired workers, the foreman and the First Mate lose their arms for the player's big floating hands, bare. Townsfolk keep their look.
- Why: not given ("rework the foremen and workers to have the same type of hands"). Replaces "workers keep their look for now" in the floating hands entry below.

## 2026-12-22: Husbandry's barn chores are living strips (mockups/husbandry-chores)
- Decision: build the mockup: a living place and a motion for each of the five chores, and a job that five goes finish (barrow, cart, basket, horse, sheep), as close up as the other scenes. The pens keep their own scene.
- Why: the owner asked for the barn chores "in the new style", then approved the mockup ("Build it in game").

## 2026-12-22: Woodcutting's trees fit inside the bar (mockups/wood-strip/9-whole-trees.png)
- Decision: the tree being cut is redrawn short enough to show whole in the animation bar. You stay at 3x in the middle, workers at 2x.
- Why: the owner: "the woodcutting new style makes the trees far out of the animation bar at the top".
- Rejected: crowns that run off the top (the zoom entry below).

## 2026-12-22: Thieving's scene is a living strip (mockups/thieving-strip)
- Decision: build the mockup: ten living places shared by the 25 jobs, a motion for each kind of job (creep, pick, pry, spin), and a loot sack. Every break-in and heist gets its own front. It is as close up as Woodcutting, Farming and Fishing (entry below), not at the mockup's 2x.
- Why: the owner asked for "a living plot strip for thieving", then approved the mockup ("Build it in game").

## 2026-12-22: Foraging's scene in the farm strips' style (mockups/forage-strip)
- Decision: Foraging's animation bar takes the same look: a living place per plant, a plant stripped bare over five picks that grows back, each pick tossed into the basket (which fills with the real item) and weeds thrown away past it. No plate under the player. Drawn as close up as the other scenes (you at 3x, workers at 2x), per the zoom entry below.
- Why: the owner asked for "a living plot strip for foraging", then approved the mockup ("Build it in game"), knowing that five workers on a phone hide most of each other's plants.

## 2026-12-22: The title screen shows the new skill scenes
- Decision: the title screen plays the same scenes as the skill pages for Woodcutting, Fishing, Mining and farming chores, instead of the older small clips that were kept for it.
- Why: the owner noticed "the main menu still uses the old action animations for skills with updated looks".

## 2026-12-22: Faster art check
- Decision: CI skips the art check when it already passed on the same art and generator, and the generator draws on every core when it does run.
- Why: not given ("Build faster check", from the art efficiency audit). It took 4-8 minutes on every push, art changed or not.

## 2026-12-22: Compress the dimmed animated backdrops, on phones only
- Decision: on Android and iOS the living light and combat style backdrops shown at 20-45% strength are compressed to a quarter of the memory. Loops at full strength (fight bars, the Daily tasks hall) and everything on PC stay pixel-exact.
- Why: not given; picked "Phones only" after an art efficiency audit and a side-by-side page. Phones are where memory is short, and the PC format showed the clearer flaws.
- Rejected: compressing on PC too.

## 2026-12-22: Bank item moves float (mockups/bank-move)
- Decision: a dragged bank item lifts with a trail, the others slide aside to open its slot, and it lands with the Float animation (drifts down, soft ripple). No gold squares or sparks burst out when it lands.
- Why: the owner asked for "a fancy animation for moving items in your bank", then: "i like float, but i dont want the yellow squares to burst out after it lands".
- Rejected: Slam (crashes in, sparks) and Shatter (bursts into its pixels and rebuilds).

## 2026-12-22: Husbandry's scene in the farm strips' style (mockups/pen-strip)
- Decision: the scene shows the open pen as paddocks with your animals living in them, a place per pen, and a plate per slot that says what the animal needs. Barn chores keep their scene.
- Why: the owner asked for "a living plot strip for husbandry", then approved the mockup ("Build it in game").

## 2026-12-22: No coin counter in the shop
- Decision: the shop's header loses its coin counter; the top bar's stays.
- Why: "its at the top of the game window now".

## 2026-12-22: Cosmetics tab and a search box in the shop
- Decision: the shop gets a Cosmetics tab with every cosmetic that has to be bought, and a search bar at its top right. Only the shop sells them; Appearance equips.
- Why: not given ("add a cosmetics tab to the shop and put all the current cosmetics from the appearance menu in there if they need to be bought").
- Rejected: selling them in Appearance as well ("Shop only").

## 2026-12-22: Mining's mine zoomed in too (mockups/mining-strip/6-closer.png)
- Decision: the living mine is drawn like the other three: you at 3x in the middle, workers at 2x further back as they join.
- Why: after the zoom of the other three, Mining was the one left zoomed out; the owner chose "Zoom in Mining too".
- Rejected: you at the workers' size, and a phone's crew in two rows (the living mine entry below).

## 2026-12-22: Woodcutting's, Farming's and Fishing's scenes zoomed in (mockups/wood-strip/8-closer.png, farm-chores/7-closer.png, fishing-strip/8-closer.png)
- Decision: Woodcutting's bar is drawn at the size Mining had then: you at 3x in the centre, moving over as workers are added. It keeps its places, plates and tall trees (your crown runs off the top).
- Why: the owner: "its far too zoomed out. i want it to follow the other nodes like mining where it starts with you in the center and alters as workers are added".
  Then: "the issue is the same with the farming animation bar where its too zoomed out" (its chores and its plots), and "Zoom in Fishing too".
- Rejected: the 2x view with you left of the middle, from the entry below.

## 2026-12-22: Appearance is one window with Character and UI tabs
- Decision: the character column and the cosmetics card become one big window with two tabs, "Character" and "UI", opening on the character editor; the character faces forward in the preview.
- Why: the owner asked for it after seeing the page in Unity (reasoning not given).
- Rejected: the side-view preview and the character column beside the cosmetics.

## 2026-12-22: Daily tasks' guild hall sits like a skill backdrop
- Decision: the guild hall stops short of the page's sides and fades at the top and bottom, as the skill backdrops do. It stays at full strength (theirs are dimmed).
- Why: the owner asked for it to "share the properties of skill backgrounds where the sides dont touch the edges and the top and bottom are faded".

## 2026-12-22: No "YOU" bar under the player in the strips
- Decision: the player's plate goes from the animation bars (Woodcutting, Fishing, farming chores). Hired workers keep theirs.
- Why: not given ("remove the "you" bar under the player in the animation bars"). Mining, merged after, follows it too.

## 2026-12-22: Mining's scene is a living mine (mockups/mining-strip)
- Decision: build the mockup: Mining's work scene takes the plot strip's look, with the mine moving in lantern light, the ore in the wall, an ore cart, and a plate under each miner with the ore, seconds left and swing. You're drawn at the workers' size, as in the mockup.
- Why: the owner asked for "a living plot strip for mining", then approved the mockup ("Build it in game").
- Rejected: keeping you bigger than the workers (offered with the mockup).

## 2026-12-22: Mining strip mockup: no boarded-off spots (mockups/mining-strip)
- Decision: in the Mining strip mockup, workers you haven't hired leave no mark: no boards, locks or HIRE plates.
- Why: "the other spots dont need to be visually boarded off or anything".
- Rejected: boarded-off spots with the level that opens each hire. (Claude then spread the miners evenly, as today, so one alone stands in the middle.)

## 2026-12-22: Fishing's scene in the farm strips' style (mockups/fishing-strip)
- Decision: Fishing's animation bar takes the same look: a living water per spot, a cast, a bite that bends the rod, and the catch swung into a creel that fills over five. The Shrimp Spot hauls a pot.
- Why: the owner asked to "mockup fishing ones" after Woodcutting's bar, then approved the mockup ("Build it in game").

## 2026-12-22: Woodcutting's scene in the farm strips' style (mockups/wood-strip)
- Decision: Woodcutting's animation bar takes the farm strips' look: a place per tree at 2x pixels in the game's time of day, plates under the crew, and a tall tree with a deepening notch that falls on the 5th cut.
- Why: the owner asked for "a similar style for the woodcutting animation bar" after the farm chores, then approved the mockup ("Build it in game").

## 2026-12-22: Floating hands, new outfits and weapons (mockups/floating-hands)
- Decision: the player loses the arms for big floating hands (thumb and fingers), with all eleven outfits and the six look weapons redrawn pixel by pixel. Workers and townsfolk keep their look for now.
- Why: the owner asked "what if the characters didnt have arms and just had floating hands?", then for hands that look "more like hands", better weapons and redone outfits, and picked from the mockup ("Build with big hands").
- Rejected: arms with new hands, floating hands with short wrists, small and round hands. Replaces the arms of the entry below on the same day.

## 2026-12-22: Each farm chore has its own bar (mockups/farm-chores)
- Decision: the seven chores take the plot strip's look, each at its own place with its own motion, and a plate with their progress under you and each worker.
- Why: the owner asked for "animation bars for the other farming actions" after approving the plot strip, then approved the mockup ("Build it in game").

## 2026-12-22: Player characters redrawn with real arms (mockups/character-rework)
- Decision: build the mockup: a sleeve, cuff and hand on every arm, per-outfit hands (gauntlets, gloves, bone hands), arms and a gripping hand in the portrait, a trimmer tunic with longer legs and boots. The workers get the same arms and body, so the crew matches.
- Why: the owner asked to "rework the player character designs", as with no weapon "the arms look really long and detatched", then approved the mockup ("Build it in game").
- Rejected: fixing only the arms.

## 2026-12-22: Picked quest can be closed
- Decision: the picked quest's box beside the quest log has a close button, which leaves the right side empty again.
- Why: not given ("make it so we can close quest description boxes").

## 2026-12-22: Quest log folds, no quest picked by default
- Decision: the quest log folds from its title, and no quest is selected when the page opens, so the right side starts empty.
- Why: not given ("make the quest log collapsible from the header and make no quest selected by default so the right side is empty").
- Rejected: picking the quest in progress (or the first ready one) by default, as before.

## 2026-12-22: Daily tasks are notices on the guild board (mockups/daily-notices)
- Decision: with living light backdrops on, each task is a parchment pinned inside the notice board (three side by side, stacked in portrait), with the pay shown until it is ready, a gold ribbon to claim and a DONE stamp after; the bonus is a wooden plank with a wax seal per task claimed. Portrait loses its painted notices and the title's icon. Backdrops off, the page stays as it was.
- Why: the owner said the page "doesnt sit well with the background in either orientation", then approved the mockup ("Build it in game").

## 2026-12-22: Combat areas in living light (mockups/combat-areas-living)
- Decision: build the mockup's 11 scenes as the fight's backdrop, and also put a scene behind the Combat page itself that changes with the combat area chosen.
- Why: the owner asked to "do these for the animation bars but also make backgrounds for the skill window itself that change based on what combat area is chosen".
- Rejected: none given.

## 2026-12-22: Farming's plot strip redrawn (mockups/farm-strip)
- Decision: build the mockup: a living light farm at the plots' own pixel size, five fixed plot spots (unopened ones staked out with their level), a plate under each plot instead of the floating "+", and workers behind the plots on phones. The sun, moon and clouds move on the day/night cycle (the Sailing decision below), not fixed as in the mockup.
- Why: the owner asked for "a better look" for the bar that "looks good with all 5", then approved the mockup ("Build it in game").
- Rejected: none given.

## 2026-12-22: Questing gets the skill header and its own proficiency (mockups/quest-header)
- Decision: the Questing page's top looks like every other skill's, proficiency included. Each quest gives a fixed percent of Questing proficiency when finished, set by its complexity and requirements: The Hen Thief 2%, Beyond the Tear 3%, The Lantern in the Reeds 4%, The Hollow Star 6%. Its unlocks are all Questing XP. The picked quest's box starts level with the top quest in the list (a comment on the mockup: "make this line up with the top of the top quest").
- Why: the owner asked to "make the top of the questing tab look like other skills, even proficiency", with proficiency "awarded by the quest complexity and reqs needed", then said "Build it" to the mockup and those numbers. Fixed percents, so adding quests never lowers what a player has; 100% needs about 25 quests. XP only, as Questing has no nodes to speed up.
- The unlock sizes (+2% at 5%, +3% at 25%, +5% at 40, 50 and 75%, +10% at 100%) were picked by Claude; easy to change (Proficiency.QuestUnlocks).
- Rejected: splitting 100% over the quests that exist (everyone's percent would shrink with each new quest).

## 2026-12-22: Questing gets a living light guild hall
- Decision: the Questing page, which had no backdrop, shows a guild hall loop (mockups/questing-living) behind the quest list and quest with Living light backdrops on; off, the page stays as it was.
- Why: the owner asked for a living light mockup for the Questing tab and approved it ("Build and merge").
- Rejected: none given.

## 2026-12-22: Shop title strips are the gradient's dark end
- Decision: the title strips of the shop's section boxes and Skills columns show only the darker part of the gradient; the boxes keep all of it.
- Why: the owner asked to "make the shop titles the darker portion of the gradient only".
- Rejected: none given.

## 2026-12-22: Equipment box gradient on the Welcome back report
- Decision: the report and its boxes (stats, highlights, proficiency, action, foreman, loot) get the gradient, the report a step darker than its boxes; pet and good-news highlights keep their colours.
- Why: the owner asked to "add it to the welcome back screens".
- Rejected: none given.

## 2026-12-22: Equipment box gradient in Combat, Devotion, the altar and the Bank
- Decision: monster cards, the loadout bar, ability tiles, god, offering and altar cards, bank slots and the bank's item card get the gradient; bank slots a step darker, as there are many.
- Why: the owner asked where else it fits, then picked the first three groups offered ("do 1-3").
- Rejected: none given (collections, tasks and quests, the Reaper's store, and Home, Statistics and Queue were offered for later).

## 2026-12-22: Equipment box gradient on skill nodes
- Decision: node cards (with farm plots and pens) get the same gradient as the equipment slots and the shop's cards.
- Why: the owner asked to "apply this to skill nodes" after picking it for the shop.
- Rejected: none given.

## 2026-12-22: Equipment box gradient in the shop (mockups/shop-gradient)
- Decision: option B: the shop's item cards, section boxes and tabs all get the equipment slots' gradient, the section boxes a step darker. The Skills and Sell tabs' boxes and the Trading Post's shared cards follow.
- Why: the owner asked for shop backgrounds with "the gradient like the equipment boxes", then picked B ("do b, merge after").
- Rejected: A, the gradient on item cards only.

## 2026-12-22: Daily tasks page in living light, the guild hall (mockups/daily-living)
- Decision: with living light backdrops on, the page shows the adventurers' guild hall at full strength, the tasks on its notice board, a loop per time of day. A coat rack stands where the mockup first had a grandfather clock, and it and the barrel stand on a floor.
- Why: the owner asked for the background, then "can you make the barrel and clock look like theyre on the floor" and "turn the clock into a coatraock", then approved ("Build the background", "merge after").
- Rejected: the grandfather clock.

## 2026-12-22: Daily tasks lose the login streak
- Decision: login streaks are removed from the game, page and rules; tasks and the all-three bonus always pay the base coins. The page drops "Three new tasks every day" and the footer note; only the "New tasks in ..." timer stays, moved under the header.
- Why: not given (comments on the mockup: "remove the daily streak thing in general", then "Keep the base reward").
- Rejected: raising the base reward to make up for the lost streak bonus.

## 2026-12-22: Sailing's living light: no loop resets in the sky
- Decision: the wide loops hold only the land and water (sky see-through, even in the storm), so the game's own clouds, sun and moon drift continuously on the day/night cycle; what stays in the loops rocks or wraps exactly once per loop. Portrait's clouds bob in place.
- Why: the owner said "the clouds and sun reset, they should be on a day/night cycle".
- Rejected: none given.

## 2026-12-22: Herblore's living backdrop sits lower
- Decision: the wide cellar's floor, hearth, cauldron, shelves, table and window move down 8-12 px, so the room reaches closer to the bottom of the panel; the hanging herbs stay at the top.
- Why: the owner asked to "stretch herblore background vertically so it reaches closer to the bottom" (a dark floor band showed under it).
- Rejected: stretching the image itself (it would distort the pixel art).

## 2026-12-22: Devotion in living light, with detailed statues (mockups/devotion-living)
- Decision: Devotion's living backdrop is the temple lit per pixel, a loop per dressing (bare and each god) swapped with your patron; all 8 statues are redrawn in detail, in the still art too.
- Why: the owner asked for a detailed living light Devotion, then "can you make the statues look more detailed?", then approved ("Build and merge").
- Rejected: none given.

## 2026-12-22: Sailing's living light keeps the moving sun and moon
- Decision: the living loops leave a clear sky see-through, so the drawn sky and the sun and moon on their arcs show behind the clouds and shore; the glitter path is its own sprite that follows the orb. The storm keeps its own sky; portrait keeps a fixed sun or moon.
- Why: the owner asked "can you make the sun and moon move?" after the loops baked them in place.
- Rejected: none given.

## 2026-12-22: Sailing in living light, every scene (mockups/sailing-living)
- Decision: with the setting on, Sailing's harbour and each voyage's sea become lit loops per time of day (sky, land and water), with the vessel, pier, lamps, beam and gulls still drawn over them; portrait gets an open sea with a skiff per time of day.
- Why: the owner asked for Sailing and all its alternate scenes, then approved the mockup ("Build and merge").
- Rejected: none given.

## 2026-12-21: Construction in living light, built up as you level (mockups/construction-living)
- Decision: Construction's living backdrop is an outdoor building site that grows in 8 stages with your Construction level (ruins at 1, foundation 10, frame 20, walls 35, roof timbers 50, cottage 65, wing 80, manor 99), lit by a low evening sun; it replaces the indoor workshop when the setting is on. Only the current stage loads.
- Why: the owner asked for one that "builds the background as your level grows", then approved the mockup ("Build and merge").
- Rejected: none given.

## 2026-12-21: Inscription in living light (mockups/inscription-living)
- Decision: the library kept as it is (shelves, three arched windows, ladder, rune rug) and lit per look through the day like Cooking and Crafting, adding a floating grimoire, floating candles and a turning rune rug; wide and tall.
- Why: the owner asked for an Inscription mockup, then approved it ("Build and merge").
- Rejected: none given.

## 2026-12-21: Smithing in living light (mockups/smithing-living)
- Decision: the lava works keep their layout (falls, river, wheel, bucket shaft at the same spot, 864 wide so it still slides under the furnace) and are redrawn lit by the lava as a living light loop; portrait shows the lava works upright in place of the forge wall.
- Why: the owner asked for a Smithing mockup, then approved it ("Build and merge").
- Rejected: none given.

## 2026-12-21: Herblore in living light, idle and brewing (mockups/herblore-living)
- Decision: the apothecary cellar redrawn fancier in living light: a bubbling cauldron while no recipe is active, and a magical brewing loop (swirling colour-shifting brew, rune ring, sparkles, a herb splashing in) faded in while you brew; wide and tall.
- Why: the owner asked for it "fancy" with "a bubbling cauldron while no node is active and then a magical animation in the cauldron for a potion brewing", then approved the mockup ("Build and merge").
- Rejected: none given.

## 2026-12-21: Living light in portrait for every living skill
- Decision: every skill with a living light backdrop has one in portrait too; Cooking, Crafting, Farming and Husbandry get upright per-look scenes of their own.
- Why: "some skills do in portrait and some dont like cooking"; the owner wants them all to.
- Rejected: none given.

## 2026-12-21: Arcana in living light, redrawn in more detail (mockups/arcana-living)
- Decision: the sanctum redrawn in full and fancier (rose window and pillar of light, turning rune circle, floating orrery, stained-glass lancets, bookcase, potions, crystal, violet brazier, scrying basin) as a living light loop, wide and tall.
- Why: the owner asked for one for Arcana that reworks the existing scene "to be more detailed and fancy", then approved the mockup ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Node proficiency gets its own flatter curve
- Decision: node proficiency levels on ProficiencyCurve, not the skill curve: the work to a level is
  ((level − 1) / 98)^1.5 of the work to 99 (25 ~12h, 50 ~35h, 75 ~66h, 99 100h). 99 needs the same XP as before, so
  saves need no further change. Combat styles' proficiency keeps the skill curve.
- Why: with 99 at 100 hours the skill curve put 50 under an hour and 75 at ~9 hours, so the milestones (Cooking's burns
  gone at 51, the speed steps) came almost at once; the owner chose "use a flatter curve for node proficiency".
  Steepness 1.5 picked by Claude (1 = every level equal); easy to change (ProficiencyCurve.Steepness).

## 2026-12-21: Node proficiency 99 takes 100 hours on any node
- Decision: one node's proficiency reaches 99 after 100 hours of work on it (at base speed), the same on every node:
  proficiency XP per second of action time goes up about 12x (3 to ~36.2). Old saves scale their node proficiency XP by
  the same factor (save v26), as if earned at the new rate, so node levels rise and the skill's percent stays.
- Why: 99 took ~1,200 hours per node; the owner chose "make node 99 take 100 hours". The skill's 100% stays 400 hours
  (its node shares scale with the rate).
- Consequence: on the skill curve early levels came too fast (50 in under an hour), so node proficiency got its own
  flatter curve (next entry).

## 2026-12-21: Phones (portrait) keep simple skill backdrops
- Decision: in portrait each skill page shows its simple tall picture; the layered, animated landscape scenes
  (Farming, Sailing, the work-scene loops) get no phone versions.
- Why: "i wanted the portrait mode to have very simple images for simplicity sake".
- Rejected: mocking up animated phone versions of Farming's and Sailing's scenes.

## 2026-12-21: Work-scene banner and x2 tag in the banner kit (mockups/scene-banner)
- Decision: build the mockup: the pet / achievement / proficiency banner becomes a banner card (framed icon, heading
  in small caps between ◆ gems, the name on a small plank, a proficiency step's gain under it; tones kept), and the
  loot pop-up's x2 a square gold tag.
- Why: not given ("yes, build it").

## 2026-12-21: Skill proficiency 100% takes 400 hours in every skill
- Decision: a skill's overall proficiency reaches 100% after about 400 hours of work (at base speed), the same in every
  skill. Built as an even share of that time per node: each node counts up to its share, so 100% needs every node but
  not every node at 99 (node levels still go to 99 for their own bonuses).
- Why: it took ~1,200 hours per node (13,000h for Woodcutting, 175,000h for Crafting), out of reach; the owner chose
  "400h, same for every skill".
- Rejected: scaling proficiency XP per node (would make node levels near-instant in big skills); a separate, flatter
  proficiency curve.

## 2026-12-21: Fix the skill rules the audit found
- Decision: fix the audit's seven rule findings: overtime spent while tending, Husbandry time counted twice and its
  Train daily filling itself, totem/potion XP without a charge, Construction proficiency capped by the shack repairs,
  pets and wish orbs from every plot and animal, foremen getting wells' and potions' boosts, and the About window
  missing potions. Tending now spends a totem charge and a potion dose like any action; the field and pens roll their
  skill's pet on their time once and roll no wish orbs.
- Why: not given ("fix rules 1-7").

## 2026-12-21: Foraging's plant scenes in living light (mockups/forage-scenes-living)
- Decision: build all 13 plant scenes as living loops, each kept exactly as its still (same layout), with its pieces moving, per-pixel light and its own touches, played in place of the still while the setting is on (as the trees and fishing spots).
- Why: the owner asked to "Do all foraging scenes as a mockup", then approved it ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Welcome back shows proficiency as one strip (mockups/away-proficiency)
- Decision: a strip under the level-up card with a chip per node that gained proficiency while away (P before → after, bar); nothing else.
- Why: owner: "i just want it simpler, just have a strip under the level up one that shows only prof progress on anything you gained it on".
- Why (build): owner approved it ("Build the strip", then "merge").
- Rejected: inline in "Your action" (A), its own section with the skill average meter (B), a total + unlock highlight (C).

## 2026-12-21: Crafting in living light (mockups/crafting-living)
- Decision: build the workshop relit per pixel with a loop per time of day (as Cooking): swinging lantern, flickering candles, turning spinning wheel and windmill, drifting clouds and dust, a moth at night; the cat stays the game's own, over the loop.
- Why: the owner asked for one for Crafting and approved the mockup ("Build and merge").
- Rejected: none offered.

## 2026-12-21: A click skips at most 1 second
- Decision: a click on the current action still pushes it 15%, but never more than 1 second (Nimble gloves still double it).
- Why: owner: "tapping to speed up the processes is the same speed no matter what. I could make a 2 minute crafting item really fast by tapping".
- Rejected: 15% capped at 0.5s; a flat 0.3s per click.

## 2026-12-21: Thieving in living light, with a scene per job (mockups/thieving-living)
- Decision: build the alley redrawn at night in living light, and a living scene for each job: 10 places (farmstead, docks, guardhouse, market, warehouses, estate, bank, barracks, tower, palace) shared by the 25 jobs, fading in while you work a job. They exist only in living light: with the setting off the jobs keep the alley.
- Why: the owner asked for Thieving "and do per node as well", then approved the mockup ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Hitpoints Vitals move to a popup
- Decision: the Vitals card leaves the Hitpoints page; a button at the top left of the Survival tree opens it as a popup.
- Why: so the Survival tree is the same size and in the same place as the other combat skills' trees; an empty
  space as tall as their tab row keeps it lined up exactly.
- Rejected: Vitals as a card above the tree (pushed the tree down and cut it off).

## 2026-12-21: The edge of the world (mockups/edge-of-world)
- Decision: build the mockup as shown: an ice wall rings the world map with the firmament past it; the wall is tried
  from the map and never charts; The Crack in the east wall lets a Captain's ship sail into the firmament; each try
  gives a remark in a speech bubble, and the first try gives a joke item and an achievement.
- Why: the owner pitched it ("a 'flat earth' joke in cartography where we make ice walls and the firmament and the
  player tries to pass them and says something quippy"), then "Build it as shown".
- Rejected: none offered. Built with XP and coins like a node of its level (the mockup's 250 XP was a placeholder).

## 2026-12-21: Tap the Fishing water for bubbles (mockups/tap-bubbles)
- Decision: a tap on the water behind the node cards lets out 4-6 pixel bubbles that wobble up and pop at the surface; display only.
- Why: the owner asked for it, then approved the mockup ("Build tap bubbles").
- Rejected: none offered.

## 2026-12-21: Buy cards for shop supplies and the Trading Post (canvas mockup "Compost shop card mockup")
- Decision: one card for buying by the amount: name on a plank at the top; picture with the price (coin) and bank count (chest) in boxes joined to its sides; ×1/×10/×50/×100/×500 with the picked one highlighted; a full-width Custom bar that turns into the number box; Buy at the bottom reading "Buy - <price>" (no amount: the highlighted button shows it). Used for every shop supply and the Trading Post's goods.
- Why: the owner shaped it comment by comment on the mockup, then asked to build it ("Build it in game"), for the shop to follow that design, and for the Trading Post to follow it too.
- Rejected: the old card ("BUY ×10 · 150g" with a ×100 button; "15g each" and "In your bank: 0" lines); Custom as a sixth button in the row.

## 2026-12-21: Combat Abilities tab: one-screen ability chain and an animated drag and drop (Design canvas mockup)
- Decision: the Abilities tab fits the screen; the abilities and rotation-slot unlocks are one sideways carousel chain in proficiency order, joined by a gold line that fills with proficiency. Dragging onto the rotation slots gets the mocked-up animation: lifting tile with a lean and ◆ trail, pulsing open slots, a magnet pull with a glowing, ring-spinning slot, a slam with flash and spark burst on drop, a puff when removed, a spring back on a miss, a shake on locked icons.
- Why: the owner asked for the combat skill windows to fit the screen with the abilities in a sideways carousel chain, then for "a fancy drag and drop animation for the ability slots", and approved both mockups ("Build both in game").
- Rejected: none offered.

## 2026-12-21: Woodcutting's tree scenes get living light (mockups/tree-scenes-living)
- Decision: build every tree's forest as a living light loop, shown in place of its still while the setting is on; in Birch and Silverbark every trunk goes under the crowns.
- Why: the owner asked for the tree scenes, asked for the birch and silverbark trunks to be "UNDER the leaves", then approved ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Thieving job cards get a stealth bar (mockups/stealth-bar, option A)
- Decision: a bar filling with stealth toward the job's perception replaces the "% success" line; gold "UNSEEN" at 100%; Stature lost moves to its own line.
- Why: the owner asked for a stealth indicator on the job cards, then picked A ("Build option A").
- Rejected: B, the same bar on top of today's success / Stature line.

## 2026-12-21: Cooking's pantry gets living light (mockups/cooking-living)
- Decision: build the pantry as a living light redraw per time of day, keeping today's layout and adding candles, a herb rail, a counter and a mouse.
- Why: the owner approved the mockup ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Fishing's spot scenes get living light (mockups/fishing-spots-living)
- Decision: build the four spot waters (coast, lake, river, deep) as living light loops, shown in place of the still spot scenes while the setting is on.
- Why: the owner asked for the individual node scenes after the open water, then approved the mockup ("Build and merge").
- Rejected: none offered.

## 2026-12-21: Fletching's living light is a redrawn, more detailed workshop (mockups/fletching-detailed)
- Decision: build the mockup as Fletching's living light backdrop (wide and upright), replacing the still workshop while the setting is on.
- Why: the owner asked for a detailed redo of the current scene, then approved it ("Build and merge").
- Rejected: relighting the old, sparse workshop as it is.

## 2026-12-21: Farming and Husbandry get living light as full redraws (mockups/farming-full, husbandry-full)
- Decision: keep the farm's and barn's exact art, but redraw it unlit and light every pixel (the living light style),
  with a loop per time of day blended by the hour. This replaces the first Farming build (light laid on top of
  today's farm), and the light-on-top Husbandry mockup isn't built.
- Why: "keep the exact farming design we have, just make it the true light visual"; then, of the light-on-top
  versions: "I feel like we strayed somehow. Why does only part of husbandrys background look like the true one?";
  "Build full redraws".
- Rejected: light layers over today's art (mockups/farming-detailed, husbandry-detailed).

## 2026-12-21: Mining gets a "living light" backdrop (mockups/mining-detailed)
- Decision: build the Mining mockup into the Living light backdrops setting (lantern-lit tunnel with timber props,
  glinting ore, smoke, dust and a drip); the ore cart keeps rolling past in front of it.
- Why: not given ("Build and merge").

## 2026-12-21: Fishing gets a "living light" backdrop (mockups/fishing-detailed)
- Decision: build the Fishing mockup into the Living light backdrops setting: the open water (shown while you aren't
  fishing) as a whole-scene loop; each spot's water and its fish still fade in over it.
- Why: not given ("Build it into the game").

## 2026-12-21: "Living light" backdrops for Woodcutting and Foraging, as a setting
- Decision: build the detailed Woodcutting and Foraging backdrops (mockups/woodcutting-detailed, foraging-detailed)
  as a setting, "Living light backdrops", off by default, that swaps them in for today's still scenes. The style is
  called "living light" (dithered light from a clear source, the whole scene looping, always moving); today's is
  "flat diorama". Woodcutting's forest is pines only with no foreground trunks; Foraging keeps today's tent layout.
- Why: rather than tone the combat loops down, "maybe we can bring the style up to match"; "I don't want the
  foreground trees"; "I don't like the round trees"; build them "but make it a setting ... as long as you can do it
  cleanly so it doesn't mess anything up".
- Rejected: replacing the still scenes outright; round trees and foreground trunks.

## 2026-12-21: Rank-locked card and "Make in Smithing" (mockups/rank-clarity)
- Decision: a card waiting for a rank gets design B, the claim strip: only its art and stats dim, and a wooden plank
  (lock + rank) over a gold "Claim with [icon] Mine Cart · Smithing 25" line stays bright; gold edge on hover, a click
  opens the Ranks popup. The rank item's row gets button B: "Make in Smithing" with the skill's icon, turning to
  "Train Smithing" with a bar toward the recipe's level while that skill is too low.
- Why: not given ("Go with the claim strip card and Make in Smithing button").
- Rejected: A (two text lines on a 40% card, as first built), C (seal and one plank) for the card; a plain "Make it"
  button.

## 2026-12-21: Make ranks and their rank items clearer
- Decision: of the proposed fixes, do these: (1) a rank-locked card says what claiming takes (the rank item and the
  skill and level that make it, or the fee) and opens the Ranks popup on click; (4) a "Make it" button on the rank
  item's row that jumps to its recipe in the other skill, with your level there when it's too low; (5) a gold ◆ in the
  sidebar on a skill whose rank can be claimed; (6) one word for it: "rank" (not "tier"), and "rank item" (not
  "workplace"), so Crafting's group is "Rank Items".
- Why: the owner felt the skill ranks, and that you must make an item to open the next set of nodes, weren't clear
  enough to players.
- Rejected: for now, a claim banner above the first locked group (2) and early warning toasts at level 35 and 40 (3).

## 2026-12-21: Foraging slowed by the same 13/9
- Decision: every Foraging plant's time ×13/9 (Flax Patch 3.25s → 4.7s, Starbloom Glade 9.75s → 14.1s), XP per
  pick scaled so XP per hour is unchanged. Silverbark Thicket is left as it is (already slowed with the trees).
  Feathers, cotton, sunfruit and bird nests from other skills that went over 75% of Foraging's rate are cut by 9/13.
- Why: match trees, mining and fishing. Teas and potions keep their times: they mostly use farmed herbs.

## 2026-12-21: Fishing and cooking slowed by the same 13/9
- Decision: every fishing spot's time ×13/9 (Shrimp 2.75s → 3.95s) and Cooking's dish time curve ×13/9 (4.9s at 1
  to 15.2s at 99), XP per action scaled so XP per hour is unchanged. Fish from Sailing, Thieving and monsters that
  went over 75% of Fishing's rate are cut by 9/13.
- Why: match trees and mining; cooking moves with fishing so the cook doesn't outrun the catch. Meat and farm dishes
  share the curve, so they slow too (accepted with the proposal).
- Rejected: slowing fishing alone.

## 2026-12-21: Mining and smelting slowed by the same 13/9 as the trees
- Decision: every rock and gem rock's time ×13/9 (Copper 2s → 2.9s), and every smelting recipe's too, with XP per
  action scaled so XP per hour is unchanged. Ore, coal and sand drops from Sailing, Thieving and monsters that
  depended on mining's old rate are cut by 9/13 to keep their old share.
- Why: match the tree change; smelting moves with mining so "the mining and smithing stay proportional", as they
  were balanced before.
- Rejected: slowing mining alone (smithing would eat ore 1.44x faster than it is mined).

## 2026-12-21: Trees cut about 1.44x slower, XP per hour unchanged
- Decision: every tree's time is ×13/9 (Normal 2.25s → 3.25s) with XP per cut scaled to match. Side sources of logs
  and silverbark (Sailing, Thieving, monsters, the Silverbark Thicket) are cut by the same factor to stay under 75%.
- Why: bring log output to a Melvor-like rate (a Normal Tree cut about every 3s) while keeping XP per hour, which
  already roughly matched Melvor.
- Rejected: a flat +1s on every tree (squashes the ladder: low trees hit hardest); slowing without scaling XP.

## 2026-12-21: Extra resources come from proficiency only, not skill level
- Decision: skill level gives no extra-resource chance. Node proficiency gives +0.1% a level (9.8% at 99); skill
  proficiency gives +2% / +3% / +5% at 50% / 75% / 100%. To keep gathering ahead of processing, recipes' keep chance
  from proficiency drops to +0.1% a level from 50 (5% at 99, was 20%).
- Why: "I don't want skill levels to give a chance for double loot. I want proficiency in the skill and nodes." A
  level 78 player got about 60% extra logs, far more than Melvor. The keep-chance retune was Claude's, approved as
  "retune the balance".
- Rejected: keeping the level bonus; leaving recipes at 20% keep (late processing would outrun gathering).

## 2026-12-20: In-game feedback goes to a Discord webhook
- Decision: a Feedback button (note + screenshot + error log) that posts to a Discord channel through a webhook, with
  a Settings → General switch to hide it. The webhook URL lives in a git-ignored Resources file, so only builds made
  with it have the button.
- Why: for sending the APK to a trusted friend; "it doesn't need to be super secure", so the quickest setup won.
- Rejected: a Google Apps Script relay into Google Drive; GitHub Issues with a token in the build.

## 2026-12-20: Abstract animated backdrops for the combat styles and Hitpoints
- Decision: Melee, Archery, Sorcery and Hitpoints get abstract looping backdrops (clashing swords, magic circle,
  target and arrows, beating heart with an ECG trace; mockups/style-backdrops) instead of scenery, built into the game.
- Why: "since theyre not actual skills in the window itself, i want the backgrounds to be animated and not actual
  scenery"; approved the mockup with "Build backdrops in game".
- Rejected: keeping the training yard, archery range and wizard tower scenes.

## 2026-12-20: Style page card slightly see-through
- Decision: the combat style pages' card (abilities and skill tree, plus the tree's details card) gets a slightly
  transparent background (`--panel-glass`, the panel colour at 82%) over the style's backdrop.
- Why: "make the skill tree backgrounds SLIGHTLY transparent to see these [the new abstract style backdrops] better".
- Rejected: clearing the background entirely (owner asked for slightly).

## 2026-12-20: Build Arcana, the non-combat magic skill (mockups/arcana)
- Decision: build the Arcana mockup: Wells (casts fill a big store another skill drinks from: Hydrate Plots, Kindle
  the Forge, Quicken Roots, Fair Winds, Scrying) and Alchemy (pick a recipe and idle it). Sorcery stays the combat magic.
- Why: the owner wanted non-combat magic training, e.g. an alchemy spell idled in a node and "hydrate plots" that
  builds a high-cap water supply that buffs farming plots; approved by asking to "build this and then merge it".
- Rejected: not given.

## 2026-12-20: Quest details open in a pop-up
- Decision: in portrait, the Quests page shows only the quest list; clicking a quest opens its details in a pop-up that can be read or closed. Landscape keeps the list and the quest side by side.
- Why: the list plus the detail took up too much space in portrait mode; landscape has room for both.
- Rejected: not given.

## 2026-12-20: A dock-chores backdrop (mockups/dock-chores-backdrop)
- Decision: build the mockup as is: while a dock chore runs, the merchant ship stays moored at a busy pier (gangplank,
  kegs, crates) and a small deckhand in a red cap loops the chore, following the time of day.
- Why: "Build it as is", then "merge after".
- Rejected: a closer view with a bigger deckhand (offered as the alternative).

## 2026-12-20: The UI tour is offered after a skipped First Day too
- Decision: skipping or declining First Day also queues Hale's tour offer (it was only for finishing it).
- Why: the owner skipped the tutorial and expected the offer ("it didnt pop up for me when i skipped the beginner tutorial").

## 2026-12-20: A quick UI tour after First Day
- Decision: build `mockups/ui-tour`: Hale offers a tour once First Day is finished ("Want a tour? I'll make it quick,
  I promise."), three spotlight stops (animation bar, nodes, click to speed up), replayable from Settings → General.
  The click stop lights the whole animation bar, not just the node in it.
- Why: the owner wants it "super quick and concise", with their own lines for now; "highlight the whole animation bar
  instead of just the rock, cause you can click that".

## 2026-12-20: Sailing dock chores push the crew jobs back (mockups/sailing-dock-chores)
- Decision: five dock chores open Sailing (Scrubbing the Deck 1, Coiling Rope 2, Topping Off the Kegs 4, Loading the
  Ship 6, Tarring the Hull 8), and the Harbour Ferry Shiphand moves from Lv 1 to 10 and the Fishing Boat Shiphand
  from Lv 10 to 15, so you work the quay before any ship takes you on. Built as mocked up, except the odd finds:
  the side-source rule (other skills' materials at 50-75% of their own rate) rules out a 5% feather, flax, material or
  coal, so the chores pay coins only, with the kegs' tip.
- Why: the owner asked for menial level-1 jobs "before you can use the ships at all", then picked "push them back" and "build dock chores".
- Rejected: keeping the ferry at 1 and the fishing boat at 10 with the chores as side options.

## 2026-12-20: Daily tasks become a page in Activity
- Decision: Daily tasks leave the top bar and become a full page (not a pop-up) under the sidebar's Activity section.
- Why: asked what else belongs in Activity; Daily was the one suggested, and the owner chose a full page over keeping
  the window ("make daily a full page in activity and merge it").
- Rejected: a sidebar entry that opens the old pop-up window.

## 2026-12-20: Teach the tea button with a highlight and an arrow
- Decision: when the player is first stunned (caught) thieving, highlight the tea button and point an arrow at it;
  it never goes away until they click the button.
- Why: "add a highlight to the tea bar and an arrow when the player first gets stunned and it never goes away until
  they click the tea button".

## 2026-12-20: Your character walks around the Home
- Decision: the player's character appears in the open Home room: walks in, wanders, watches the pointer, and in Edit
  mode moves out of the way of the piece being placed (it never blocks a tap).
- Why: "make it so the players can see their character in their home... when the player wants to place something,
  the character will intentionally move out of the mouse pointers way".

## 2026-12-20: Home moves into the sidebar's Activity section
- Decision: Home leaves the top bar and becomes a sidebar entry under Activity, after Trading Post, hidden until the
  Abandoned Shack is found (portrait: the More tile, hidden the same way).
- Why: asked "should i move the player home to activity?", agreed with the suggestion ("yes do that and merge it").

## 2026-12-20: Sidebar: Queue as a button, one Combat section
- Decision: mockup B (`mockups/sidebar-combat`): Queue becomes a button under the profile; Combat gets its own section
  (the Combat page, then the four combat skills) near the top. With a change: "Town" is renamed "Activity" and holds
  the Reaper's Hall (once unlocked) with Bank, Shop and Trading Post.
- Why: the owner asked whether Combat belonged in Exploration with Queue as a button; picked B ("do B, but rename
  town to activity and put the reapers hall there for when its unlocked").
- Rejected: A (Combat and Reaper's Hall inside Exploration, combat skills left at the bottom).

## 2026-12-20: Thieving's tea becomes a scene icon
- Decision: move the Tea card off the Thieving page into a slot icon on the scene (top right), opening a Tea window,
  like the censer and the compost bin.
- Why: "move the tea header into a button on the animation bar, similar to the compost bin and censor".

## 2026-12-20: Wiki gets a results grid and a slim page card
- Decision: build mockup A (`mockups/wiki-compact`): results as a 3-column grid with kind filter chips, the page as a
  slim card only as tall as its content, plain facts as tiles.
- Why: "the wiki can look better, it doesnt need such a big box on the right".
- Rejected: B, the results list with a short wide page card and related links under it.

## 2026-12-20: Crafting's backdrop becomes a workshop with day and night and a cat
- Decision: build the "Crafting skill background mockup" (a Claude artifact) into the game as Crafting's backdrop: a
  detailed workshop (pegboard of tools, shelves of pots, glass and cloth, a hide on a frame, spinning wheel, workbench
  with a half-carved bow and totem, barrel of staves, lantern, rug) with the changes asked for on the mockup: no game
  UI on it; the sun and moon move as on the other backgrounds (rise behind the sill, arc over, set behind the other
  side, as the library's windows) and the light shafts follow them with no jump when a day ends; and a cat that naps
  with z's, wakes, stretches, walks round sniffing, jumps on the bench, then to the window to look out and nap, and goes
  back to its napping spot.
- Why: asked for "a fancy skill background behind the nodes for the crafting skill ... very detailed ... a night/day
  cycle through the window with a light ray", commented the changes on the mockup, then "build, merge".
- Rejected: the old plain workshop; the mockup's first sun and moon (a circle round the window) and its sweeping ray.

## 2026-12-20: Sailing's scene slides from the dock to the sea
- Decision: leaving port, the harbour slides out of the scene as the open sea slides in (the sea comes from the right;
  back to port the harbour comes from the left), in place of the cross-fade. Sailing's scene shows brighter, as
  Farming's (45%; its cards' blurs too), where other skills' scenes show at 20%.
- Why: "the sailing background is too washed out and the transition from the dock to the sea is not smooth".
- Rejected: the cross-fade; Sailing as dim as the other scenes.

## 2026-12-20: Construction is learned at the Abandoned Shack
- Decision: Construction is an unlock skill. Cartography finds the Abandoned Shack (a point of interest); exploring it
  teaches Construction and makes the shack your home, in ruins. The first four Construction recipes repair it once each,
  in order (floor, walls, roof, door); furniture and placing open after the last, when the shack becomes the Hall. The
  shack goes where the Old Barn was (7,10, Cartography 5); the barn moves to the forest east of camp. Approved the
  mockup (`mockups/construction-unlock`). Builders from old saves keep their house.
- Why: the house should be claimed, not given or bought; it gives Cartography an early payoff and the house a story.
  Placement: "put it where the old barn is and move the old barn into the forest spot".
- Rejected: buying the house with coins; the shack near camp (11,12) or in the forest (12,10). The forest spot (12,10)
  holds the Ruined Watchtower, so the barn went one tile south, 12,11.

## 2026-12-20: Husbandry's backdrop is the inside of a barn
- Decision: build `mockups/husbandry-barn` as Husbandry's skill backdrop: a barn with pens of cows, pigs, sheep and hens
  (all moving), hay lofts, the big door open on the yard with a dirt path and trees, a shelf over the door, pots on the
  right loft, a ginger barn cat with a daily round (doze, cross the door shelf, at its bowl: look around, eat, look
  around, lick a paw, go back and lie down), a swallow, and a day/night cycle (the yard, the light shafts, the barn's
  light, lanterns lit at night).
- Why: owner asked for "a fancy animated skill background for the husbandry skill... the inside of a barn, with a few
  pens of animals", then by comments: the cat walking the shelves and jumping to a new shelf over the doorway, its food
  bowl routine, hens with necks, a day/night cycle, a dirt path and trees, pots instead of sacks, no lone bale, no
  "weird circles"; then "build the barn backdrop into the game, merge".
- Rejected: the old pasture at dusk.

## 2026-12-20: Farming's backdrop shows brighter than the others
- Decision: Farming's living farm shows at 28% strength behind the node list (its cards' blurs too), where the other
  skills' scenes show at 20%.
- Why: in game it looked "way too washed out"; after the fix made it as dim as the other scenes, the owner picked
  "Make farm brighter"; at 45% it was "a little too bright now, it needs that opaque solid color over it", and at 35% "a bit darker still".
- Rejected: keeping it as dim as the other backdrops.

## 2026-12-20: Farming's backdrop becomes a living farm
- Decision: build `mockups/farm-day-night` into the game as Farming's backdrop: an animated farm with the day/night
  cycle (sun and moon, varied drifting clouds, turning windmill, wheat in the wind, chimney smoke, hens, birds, dawn
  mist, lit windows, a lantern, owl and fireflies at night), with the changes asked for on the mockup: no hay bales,
  pumpkins behind the fence, a fancier scarecrow, a crow that now and then lands on its shoulder and sits a while, a
  cow that walks in slowly, grazes by the fence and leaves, a dirt path up to the windmill (not through the wheat),
  more kinds of trees at the back and trees on the windmill's hill.
- Why: asked for "a fancy detailed farming skill background thats animated with day/night cycle. and motion", commented
  the changes on the mockup, then "build the farm backdrop into the game, merge after".
- Rejected: the old still farmland at sunrise.

## 2026-12-20: A bigger world map; Sailing charts the sea
- Decision: the Cartography map becomes one 60x45 world with the old map ("Homeland") in the middle, scrolled and zoomed,
  with fog over what you haven't reached (mockup `mockups/big-map`, approved). Past Homeland, levels climb with distance.
  Sailing charts the sea from its Skipper rank (tier 2), the deep sea from Captain; reaching new land is a landfall.
- Why: the owner wants Sailing in the new Exploration section and wants it to really explore, and wants a map that can
  keep expanding. They asked whether to switch scenes at the border or make one bigger map to scroll and zoom, and
  picked the bigger map; sea exploring should come later in Sailing, after its second rank.
- Rejected: regions joined at the edges with a scene switch (needs content on every side, or sides that don't line
  up); regions unlocked in a fixed order whatever the direction.

## 2026-12-20: Cartography shop: the Spyglass is gear, plus three upgrades
- Decision: build `mockups/cartography-shop` v3. Cartography's Spyglass stops being a stacking tool upgrade and becomes
  an item worn in the weapon slot of its gear set, sold in the Gear column (only the worn one counts, so each tier
  holds the full bonus: +10% speed and 3% fewer surveys a tile per tier). Signal Flags, Drafting Table and Fixative
  Ink go under Upgrades. Spyglasses already bought become items (the best put in the Cartography set).
- Why: asked to "mockup some cartography upgrades in the shop"; then "turn the surveyor chain into a spyglass", "these
  all can go under 'upgrades', they dont need a new section", "make the spyglass an equipable 'weapon' slot, and move
  it to gear", then "Build it". Numbers are Claude's proposal.
- Rejected: a separate MAP ROOM column; a Surveyor's Chain line (its survey cut moved onto the spyglass).

## 2026-12-20: Cartography reward slots
- Decision: the drawer's point-of-interest rewards become a REWARD section title ("one-time", "found" once explored)
  over item slots: the icon in a well, the amount on a gold badge, the name under it, the XP as the last slot.
- Why: owner: "make the 'rewards' section look better".

## 2026-12-20: Exploration section in the sidebar
- Decision: a new "Exploration" skill section holds Cartography and Questing, placed above Gathering. Sidebar only:
  Cartography stays a gathering skill in the rules.
- Why: not given.

## 2026-12-20: Cartography drawer clicks work faster
- Decision: while the drawer's tile is the one being surveyed or explored, a click anywhere on the drawer works faster,
  like its Survey Faster ribbon.
- Why: owner: "make it so you can click the entire node window to 'survey faster'".

## 2026-12-20: Cartography map-first layout and tile queue
- Decision: built the approved mockup (`mockups/cartography-rework`). The map is the centrepiece and opens maximized;
  the node section headers (Home Lands, Wild Lands, Far Lands) are gone; clicking a tile shows its node in a drawer on
  the right; the Map table is a header button that opens a window. Added a tile queue: a line of tiles set on the map,
  worked in order across lands; Auto explore keeps doing what it did, taking over once the queue is empty.
- Why: owner: "make it so the map is the main centerpiece and starts maximized. there are no more node headers, the
  node shows up on the right side when you click a plot of land to explore. the treasure map are a button that open a
  window"; approved with "Build this layout"; then "add an option to queue up tiles to explore. auto explore does what
  it normally does but the queue follows a line of tiles that you set".

## 2026-12-20: Attack speed follows the style's level
- Decision: Melee attacks every 3.0s at level 1 down to 2.0s at 99 (straight line), Archery and Sorcery in proportion
  (2.5s-1.67s, 3.75s-2.5s), so today's speeds land around level 50. A floor of 1.0s on any attack. Weapons and gear
  that change speed come later. Drop rates stay as they are (owner: "no keep the drop rates").
  The Training Yard dummies are exempt from the 50% signature-material floor (owner: "Exempt the dummy"; the slower
  level-1 swings left the Armoured Dummy's ore at 48%).
  The Astral Titan's max hit goes 330 → 350 so it still kills a level-99 player without armour (owner: "Titan max hit 350").
- Why: owner: "combat attack times should be based on your respective combat skill level"; picked Claude's suggested
  numbers ("Build attack speed").

## 2026-12-20: Monster cards: tale of the tape, no kill-time estimate, Loot above Fight
- Decision: build mockups/combat-card option A. The odds box becomes a "tale of the tape": YOU · VS · IT, then hit
  chance, damage and speed for both sides, a gold gem marking the side with the edge. The time-per-kill bar is removed;
  XP per kill becomes a stat chip. Loot spans the card with a full-width Fight under it, like a skill node. While
  fighting, a bar shows the monster's HP (Claude's addition, shown in the mockup). The wiki keeps its time per kill.
- Why: owner: "i dont want it to calculate the average time to kill", "i want it to show their attack speed too", "i
  want the combat nodes to look like the skill nodes where its the loot above the fight button", "make the 'you hit'
  'it hit' window look better and make more sense"; picked "Build A".
- Rejected: B (a box per side, "two corners").

## 2026-12-20: Leather and robes by the hide; charted nodes don't pace recipes
- Decision: leather and robes take 4s per hide or cloth (coif 4s, chaps 8s, body 12s), like Smithing's per-bar rule,
  XP per piece kept. Charted-land nodes no longer count when a recipe's time is paced off its inputs, unless nothing
  else gathers the item (mint), so yew bows and staves take longer than maple ones.
- Why: owner: "also do 2 and 3" (the audit's leather/robes and yew-vs-maple items).

## 2026-12-20: Processing audit: dishes on one curve, teas tiered, potions 10-30s
- Decision: Cooking's dishes (fish, meat, meals) all follow one level curve, 3.4s at 1 to 10.5s at 99 (rising fastest
  early, like the fish), instead of following their ingredients, which left farm and pen dishes 3x quicker than fish.
  Teas keep their written times, 2s rising each tier to 4.4s. Potions take 10s at level 1 rising evenly to 30s at 95.
  XP per hour kept everywhere. Butchering keeps its times (Claude's call; not raised).
- Why: owner: "i want potions to take between 10 and 30 seconds to brew"; "i want teas tiered better"; "fix the cooking
  issue" (dishes from farm and pen produce weren't paced, so at level 60 fish took 9.4s and beef 3.5s).
- Not taken up from the audit: flat 6.9s combination glyphs (leather/robes and yew followed in the next entry).

## 2026-12-20: Shop Skills tab starts expanded in portrait
- Decision: in portrait, the Skills tab's groups (Skill upgrades, Crew, Gear) and their sections start open instead of
  closed (a fold the player closed stays closed).
- Why: not given.

## 2026-12-20: Gathering and Smithing time audit fixes
- Decision: from an audit of node times. Forging anything takes 1.5x the time to smelt all its bars (a platebody 5x a
  sword), replacing the "quarter per extra bar" middle ground. Copper Lockpicks (4) and Copper Nails (5) are added and
  the bronze ones move to 13 and 15; the Farmhouse Chest takes copper picks, the Wall Shelf and Plain Table copper
  nails. Iron items keep iron bars and move past iron smelting (Wheelbarrow 21, Iron Lockpick 23, Mine Cart 25, Iron
  Stove 27). Astralite gear 92/94/96/98, platebody 99. Tree XP smoothed (Oak, Willow, Maple, Yew, Old-Growth Yew,
  Ironwood) and the Silverbark Tree made 5.5s so it isn't slower than Maple (Silverbark Thicket 8.9s to stay ~62% of
  it). Copper Hills Seam 15 XP, above the Iron Rock's rate.
- Why: owner: "smithing should have consistent times" ("the time to smith anything from any bar is 1.5x the amount of
  the time it took to smelt all the bars for that recipe"); "move bronze lockpicks and nails up"; picked copper picks
  and nails at 4/5; for iron items "Keep iron, move to 20+"; "fix astralite"; "fix the other tree issues"; "fix copper seam".
- Kept as they are (owner): totem times ("very good exp sources and you can craft a bunch and have them for a long
  time"); the mining time zigzag ("gold and silver are jewelry metals and the other ones take into account the coal");
  Birch ("gives bark for scripts"); the 2s to 4s Mining jump at level 10.
- Rejected: copper picks only, bronze moved up; iron workplaces on bronze bars.

## 2026-12-20: Totems: one per wood, wood + gem, no tiers
- Decision: drop totem tiers I-V. Each wood makes one skilling and one bone totem in one step from logs, feathers/bones
  and one gem paired with the wood (normal none, oak/willow amethyst, maple sapphire, yew emerald, ironwood ruby,
  elderwood diamond). Bonus is the old tier V's (+5% to +20%). Charges raised to 500-2,000 (proposed by Claude so
  the craft pays for itself; owner confirmed). Max speed bonuses cut elderwood's 10 minutes to ~2 min solo, ~20s with
  workers: kept (owner: "if you get to that level of quick crafting then you're already high enough level to where
  these totems are important"). Old tiered totems become their wood's totem.
- Why: 70 overlapping totems and a long upgrade chain; gems now come steadily. Owner picked "each wood pairs with one
  gem" for simplicity ("Do option 2").
- Craft time: wooden 30s up to elderwood 10 minutes (owner: "I want the elder wood totem to take 10 minutes to craft
  and the wood totem to take 30 seconds. Scale the rest between those"; replaces an earlier +5s a wood). Claude picked
  a geometric scale (x1.65 a wood: 30s, 50s, 80s, 2m15s, 3m40s, 6m05s, 10m) and XP per craft scales with the time.
- Rejected: wood sets the bonus and gem sets the charges (35 recipes or a gem picker, 35 items); keeping tiers I/III/V.

## 2026-12-20: Gem rocks give a gem every swing
- Decision: each gem rock gives its gem every action, at amethyst 3s, sapphire 3.5s, emerald 4s, ruby 4.5s, diamond 5s.
  XP and coins per hour kept: gem prices drop by the same factor (8-26x). Gem drops elsewhere stay as they were (owner:
  "I don't want gem drops from elsewhere to be adjusted"), so gems are exempt from the side sources' 50-75% minimum
  and never a monster's signature material. Jewellery stays at a flat 4s (not paced off the gem).
- Why: owner asked whether to keep a gem chance or give a gem every action; picked every action with those times.
- Rejected: faster rocks with a higher gem chance; 8s to 20s per gem.

## 2026-12-20: Jewellery: one bar and one gem, 4s
- Decision: every piece of jewellery is one bar plus one gem and takes 4s: amulets 1 bar + 1 gem, pendants 1 bar (like
  bands), the Gold Ring 1 gold bar, gem rings a gold ring + 1 gem (was 5s). XP per piece unchanged.
- Why: owner: "I just want one bar for each piece of jewelry plus the gem. So make all jewelry the same craft time of 4s"
  (over giving jewellery the forging time rule).
- Also: silver and gold take 4s each to mine and to smelt ("I want gold and silver to take 4s each for mining and
  Smithing").

## 2026-12-20: Smithing times: a gentle tier curve, forging never quicker than its bar
- Decision: smelting gets a written curve, a little slower each tier (copper 3.0s up to astralite 6.0s), instead of
  following how long the ore takes to mine. Forging takes 1.5x its bar's smelt time, plus a quarter of that per extra bar
  (sword 1x, platebody 2x), paying each bar's smelting XP. Owner first asked for "50% slower than the bar no matter
  what item it is", then picked this "middle ground" so multi-bar items don't give 5x a sword's XP per hour. Covers gear, lockpicks, nails and workplaces.
- Why: owner asked "Does it make sense that a sword takes less time to make than the bar it's made from?"; then "I
  don't want steel to take that long in general" and "I like the idea of higher levelled stuff taking a bit longer but
  I don't think it should be that much of a disparity".
- Coal: "I want coal to be fast since it's not an ore. I just want it to have less exp than most options." Coal Rock
  2.0s and 5 XP (2.5 XP/s, below the ores at its level), Deep Coal Seam 6.0s and 18 XP; coal sells for 3.
- Coal per bar: 1 for every coal bar (steel, duskite, starforged, aurorite, astralite; was 2/2/3/4/5; aurorite and
  astralite went 2 → 1 on the owner's "Give aurite and astralite one coal"), to smooth mining time per bar.
  Owner: "I don't like how the time for steel jumps up so much"; asked to change the amount per bar, not remove coal
  or change mine times.
- Copper and tin ore mine in 2s each (bronze's ore 4s), and copper bars smelt in 2s; bronze bars smelt in 4s; iron ore mines and iron bars smelt in 4s (owner's call).
- Steel takes 6s to mine (ore + coal) and 6s to smelt, and each tier after adds 0.5s to both, up to astralite at 9s
  ("Make steel 6 to mine and smelt. Then scale the rest up from there, up until 9 seconds"). Ore rock times were set to
  hit those totals with the coal counts as they are; starforged couldn't (it shared starsteel's ore
  and added a coal), so it got its own ore: Skyshard Ore from a level 70 Skyshard Rock (6s + 2s coal = 8s). Owner:
  "Give its own ore" (over removing its coal).
- Rejected: forging = bars × smelt time (a platebody 5x a sword); smelt times paced off mining (steel 20s, coal alloys
  2-3x their neighbours); Melvor's flat 2s for everything.

## 2026-12-19: Shop tabs: "Buy items" becomes "Skills", gear sits with its skill
- Decision: the shop's Buy items tab is renamed Skills. All gear lives under its skill: the combat training sword and
  armour sets move from Supplies into the Gear column of Melee, Archery and Sorcery on the Skills tab, beside where
  skilling outfits and gloves already were. Supplies keeps only consumables (food, ammo, glyphs, vials, seeds,
  animals). Sell items is unchanged.
- Why: the owner wanted the rename and asked how to handle training armour in Supplies vs skilling gear under the
  skill; they approved the proposal ("do it") so players get one rule: gear sits with its skill, Supplies is for
  things you use up.
- Rejected: none offered.

## 2026-12-19: Rename Ranged to Archery and Magic to Sorcery
- Decision: the bow combat skill is named Archery and the staff combat skill Sorcery. The name Arcana is kept for a
  future non-combat (utility) magic skill: spells like an Alchemy recipe idled in a node, or Hydrate Plots building up
  a large water supply that buffs farming plots. Only the display names change; the save ids stay "ranged" and "magic".
- Why: the owner wants non-combat magic training and needed a name for it ("change combat magic to Sorcery and use
  Arcana for the utility. Then change Ranged to Archery").
- Rejected: none offered.

## 2026-12-19: Lower the top log prices
- Decision: Ironwood Logs 70 -> 50 coins, Elderwood Logs 120 -> 70. Yew and lower stay.
- Why: woodcutting earned the most gold of any gathering skill (single-skill bots over 12h: woodcutting 604K, mining
  424K, fishing 304K), almost all of it from the top two trees (ironwood 35K/h vs ~25K for the best rock or fish,
  elderwood 56K/h vs ~30K). The new prices put them at about 25K and 33K per hour. The owner approved Claude's
  proposal ("yes").
- Rejected: none offered.

## 2026-12-19: Combat supplies in the shop: rations and training gear
- Decision: the shop's Supplies tab sells combat consumables and starter gear for coins: five rations healing 10, 20,
  30, 40 and 50 (Hitpoints section); Training Arrows and Training Glyphs (with a Training Bolt spell); a Training
  Sword; and a training armour set for each style (plate, leather, robes) "between unarmed and tier 1 gear", so they
  have no armour tier. The shop doesn't sell the real arrow and glyph tiers.
- Why: give coins something to buy in combat. The owner set the heals ("make the food heal 10, 20, 30, 40, 50, add 5th
  tier") and asked for the training items in place of selling existing ammo tiers. Prices are Claude's guesses
  (rations and ammo at 2x their sell value, gear at 5x), not yet confirmed.
- Rejected: Claude's first draft of four rations healing 50 to 350 and existing arrows and glyphs at 2x their value.
- Then: the training armour gets its own shapes, not tier 1's recoloured ("make the training armor a different shape
  and design"): quilted padding for Melee, a headband, target vest and leg wraps for Ranged, a novice's cap, smock and
  trousers for Magic.

## 2026-12-19: Item source fixes from the item sources analysis
- Decision: from the item-sources report's rebalancing list: (1) Thieving's bar drops cut to about a quarter, and each
  job that dropped a bar now drops that bar's ore at ~62% of Mining's rate (the side-source rule), with its coins
  evened out for the value change; (2) wool spins into thread (2 per wool) and the Pig's truffles get a Cooking dish
  (Truffle Pie); the Golden Fleece stays sell-only but sells for 2,500; (3) Marsh Herb Beds' sage cut to 4% and a
  check that another skill's side drop of a Farming-only crop stays under 75% of its plots; (4) Island Hop's sunfruit
  cut to ~62% of Foraging, and the side-source test now checks cargo carried before its own skill can make it.
- Why: "i want thieving to give much less bar chance but an ore chance for that bar as well"; "golden fleece can be
  sold for good money instead". The other items: "do it".
- Rejected (for now): extending the combat side-rate test to arrows and glyphs ("leave it for now"); the coin income
  gap between skills and Fighter deaths ("deal with later").

## 2026-12-19: New coin sinks: pet training, queue hours, home decor
- Decision: add pet training (coins raise a found pet's XP bonus, +3% to +6% in three levels), action queue hours
  (the queue starts at 4 hours, +1 hour at a time for coins, up to 24), and home decor (wallpaper and floors).
  Existing saves also drop to 4 hours; steps already queued keep their time.
- Why: the owner wants more things to spend coins on ("do both but make the queue upgradeable from 4 hours. add 1
  hour hour increments with cash"). Prices are Claude's proposal.
- Rejected: paid bank tabs (takes away something free), paying to chart Cartography tiles and buying pets outright
  (both break Fair XP).

## 2026-12-19: Endless late-game shop lines
- Decision: add three uncapped coin sinks per skill: Treatise (+2% speed a level, 1M ×1.18, after Encyclopedia/Training
  20), Crew drills (+5% per hired worker a level, 2M ×1.25, after the fifth worker, no XP) and Abundance (Surplus past
  10, +1% double output a level, 2M ×1.2). Prices are Claude's first guesses, priced against the balance bots' late
  earnings (0.2-1M+/h at levels 85-90, with tens of millions unspent by 96 h).
- Why: the owner picked "All three" of the proposed sinks: after a skill's shop is maxed only overtime, temp workers
  and cosmetics were left to buy.
- Rejected: Treatise only.

## 2026-12-19: Trading Post sells every tier, on a 4-hour rotation
- Decision: stalls sell all of their skill's goods (not only tier 1-2), but each restock offers only a pick of them.
  Restocks come every 4 hours instead of at midnight. Claude set the pick to a third of a stall's goods (at least 3),
  random but the same for everyone, with 30 minutes of the node's output as each good's stock per restock.
- Why: "i want to implement all the goods in the trading post but i also dont want them to be all IN the trading post
  at once. maybe have a rotating stock every 4 hours instead of a 24 hour reset?" It adds a late-game coin sink.
- Rejected: the daily reset with tier 1-2 only.

## 2026-12-19: Compost sold in the shop
- Decision: compost is a shop supply (Supplies tab, Farming section), 15 coins each. The compost bin still makes it.
- Why: the owner asked for it ("add a compost item that can be bought from the supplies shop"). Claude proposed 15
  coins (about three times the 5 Weeds it replaces, so the bin stays the cheap way); the owner kept it ("Keep 15 coins").

## 2026-12-19: No "NOT SOLD" tile at Trading Post stalls
- Decision: drop the greyed-out tile showing a stall's next tier as never sold; the Buy row lists only what's for sale.
- Why: "it just takes up space".

## 2026-12-19: Phone notifications, asked on first launch, per profile
- Decision: local phone notifications (no server) for: queue finished, defeated in combat, offline limit reached, crops
  ripe. The player opts in or out when a profile first opens, and changes each one in Settings → Notifications. The
  choices belong to each profile (in its save), not the device. No "inventory full" notification.
- Why: "Inventory full, queue finished, death, offline progress limit, farming crops grown. Have the player opt in or
  out on first launch. They can alter the notifications in the settings for their profile." The bank has no size
  limit, so the owner dropped "inventory full" rather than redefine it.
- Rejected: remote push (Firebase/APNs; nothing happens outside the player's own game); per-device choices; "inventory
  full" as "out of materials" or "any action stopped".

## 2026-12-19: Build the Trading Post as mocked up, found through Cartography
- Decision: build `mockups/trading-post`: one building, a stall per skill that both sells that skill's tier 1-2
  materials (daily stock, 2× value, the same price for everyone, no XP) and buys its goods for +25% at Practitioner and
  +50% at Master. It opens by exploring a new Cartography point of interest on the grassland west of camp (the one
  Hale mentions), not at the start or after the tutorial.
- Why: the owner wants buying to be a choice, not a bypass: "I just want it to be a choice rather than 'oh I can just
  buy everything, why even train that skill ever'", and "a way to get materials early OR make money FROM those
  materials if you train the skill". One system, not two: "I wanted the trading post to BE the specialist buyers".
  Then "build the trading post as mocked up earlier with a cartography point of interest".
- Rejected: separate specialist shops and an exchange; prices that drop as you train the skill (too much shop for a new
  player); higher tiers for sale.

## 2026-12-19: Hale points to a trading post found through Cartography
- Decision: Hale's farewell ends with two new lines: he's heard of a trading post nearby that nobody has mapped, and
  surveying with Cartography can find it; trading there helps you get ready for the rift. The Trading Post itself
  (`mockups/trading-post`) isn't built yet.
- Why: the owner wants the tutorial to point players to Cartography for the Trading Post, so it isn't missed.
- Rejected: opening it when the tutorial ends or when your first skill reaches 40 (Claude's suggestions).

## 2026-12-19: Queue checks a step's level only when it starts
- Decision: a queued step's level requirement is checked when the step starts, not when the queue starts; the queue
  panel doesn't warn "will be skipped" when an earlier "until level" step for that skill reaches the level.
- Why: "I want the queue to do a level check only when engaging in the task."

## 2026-12-18: Stature doesn't regenerate
- Decision: Stature no longer refills over time while thieving, yours or your workers'. Tea and the knock-out refill
  are the only ways back.
- Why: "Stature shouldn't regen".

## 2026-12-18: Fishing, Sailing, Cooking and Devotion animation rework
- Decision: build the mocked-up work animations for the stiff swings (`mockups/stiff-anims/`): a sagging line, a nibble,
  a bending rod and a yank (Fishing); hand over hand up the halyard onto a coil (Sailing's crew jobs); the pan slid,
  tossed and caught on the range's front plate (Cooking); the censer swung in widening arcs with smoke, the worker in
  front of the pyre (Devotion). Smelting stays as approved earlier today.
- Why: "mock up the stiff ones next", then "Build and merge".

## 2026-12-18: Rank-item recipes get their own card (mockups/rank-item-node)
- Decision: a recipe that makes a workplace (the item a rank is claimed with) gets design B (a diamond seal with the
  claiming skill's icon, a wooden plank naming the rank: "CRAFTING PRACTITIONER · LV 40", "CLAIM: ...", dim once
  held) plus design A's "RANK ITEM" ribbon and gold outline. The wiki's recipe page also says which rank it claims.
- Why: "keep the 'rank item' banner, the gold outline, and then do B"; asked after finding nothing on the Tool Chest
  said what it was for.
- Rejected: A on its own (light rays, a "Claims" strip), C (item → skill art with a level bar).

## 2026-12-18: Crafting, Fletching, Inscription and Herblore animation rework
- Decision: build the mocked-up work animations for the four weakest swings (`mockups/craft-anims/`): a knife on the
  piece with curls of wood (Crafting), shave the stave, set a feather and sight the arrow (Fletching), dip the quill and
  write on the tablet with the ink pot moved to the near end of the desk (Inscription), stir inside the cauldron and
  drop a herb in (Herblore). The worker is drawn in front of the station; the body dips on each stroke.
- Why: owner asked which animations needed polish, picked "Mock up weakest four", then "Build all four" and "merge when done".

## 2026-12-18: Foraging's base backdrop is the inside of a tent
- Decision: behind the plant list while you aren't foraging is the inside of the forager's tent, with baskets along
  the floor and the skill's materials heaped over their rims.
- Why: shown three options (golden-hour meadow, forager's camp, redrawn dusk forest edge,
  mockups/forage-base-backdrop), the owner asked instead to "build the interior of a tent with baskets that have
  various materials peeking over the top".
- Rejected: the three mocked-up options.

## 2026-12-18: A Foraging scene for every plant (mockups/forage-backdrops)
- Decision: Foraging's backdrop behind the node list changes to a scene for the plant you forage, like Woodcutting's
  forests: daylit fields, lanes and a farmyard for the early plants, deeper and stranger places (old woods, a sea
  cliff, a glowing hollow, a misty thicket, a starlit glade) for the late ones. Built as mocked up.
- Why: the owner was unsure what to do with the old backdrop and picked this from three ideas ("Mock up per-node
  scenes", then "Build them in game").
- Rejected: one golden-hour meadow; one scene that grows wilder from left to right.

## 2026-12-18: Saturation bars with finer steps
- Decision: each colour wheel in Appearance → Colours gets a saturation bar under it, with finer steps than the
  wheel (12 steps, three per ring) rather than the wheel's 5 levels.
- Why: "add saturation bars too", then "yes add finer steps".
- Rejected: a bar with only the wheel's 5 rings.

## 2026-12-18: Only the window in the middle of the pantry
- Decision: the middle of Cooking's backdrop is bare wallpaper with just the round window and its ray, which now runs
  off the bottom edge; the hanging ham, copper pan, sausages and the marble counter with the cake, eggs and cheese
  are removed. The shelves at the sides stay.
- Why: "remove everything in the middle like the pans, cakes, etc and just keep the window".
- Rejected: not given.

## 2026-12-18: Sailing's backdrop is a voyage, and Sailing gets day and night (mockups/sailing-voyage)
- Decision: build the mockup as shown. The scene behind the node list is a zoomed-out view of the vessel you're
  working: moored at the harbour pier while idle; on starting a voyage it casts off, unfurls its sails and leaves, the
  harbour fades into that voyage's open sea and it keeps sailing. Each node shows its own vessel and far horizon. The
  backdrop and the animation bar both follow the day/night cycle. Then merge it into the main branch.
- Why: "i want the skill background to show a zoomed out version of the ship youre working, sailing through the ocean.
  have it fade between scenes and do an animation where it leaves the dock, then ends up in an open sea animation";
  "i want the animation bar and the new background to both follow a day/night cycle"; then "Build it", "merge after".
- Rejected: not given. (Not asked: the portrait scene is unchanged.)
- Then: "add the gulls and a sweeping lighthouse beam": gulls drift over by day (not at night or in the storm),
  and the lighthouse's beam sweeps to and fro after dark.
- Then: "make the clouds drift too": the clouds drift slowly left and wrap round (the storm's faster). "the dock scene
  constantly overlays": the cards' frosted blur was a still of the moored ship, so it now shows the scenery only.
  "dock scene still stays" "While sailing a voyage": the ferry's sea shared the moored scene's name, so the ferry
  never left the pier; the names no longer clash.
- Then: "make the ship's lanterns flicker at night": the vessel's lanterns flicker like flames whenever they're lit.
  "make the harbour lamps flicker too": the pier's two lamps flicker, each out of step (windows and the lighthouse stay steady).

## 2026-12-18: Cooking's pantry is a close-up of the wall
- Decision: the backdrop behind the recipe list shows the pantry close up, without the floor: two shelf bays with
  bigger goods, the round window and its ray over a marble counter between them. It is drawn as dark and calm as
  Woodcutting's forest and Mining's tunnel.
- Why: "make it so it looks like its just a close up of the pantry wall instead of showing the floor"; "give it the
  treatment that woodcutting and mining get with the overlay and transparency" ("i thought those scenes had a solid
  color that is overlayed over at a slight transparency"). Every backdrop already gets that same 80% panel-colour
  filter; the pantry stood out because it was drawn brighter and busier, so it was toned down to match.
- Rejected: not given.

## 2026-12-18: Smithing's work scene: shelves and candles, no hearth
- Decision: the forge behind the Smithing work scene (and every smelting node) becomes the detailed stone wall from
  mockups/forge-strip: two shelves of bars and candles on sconces, all above the hired workers' heads; a flat floor
  with an iron vent glowing with the lava below. No hearth, no tool rack, no shield or axe, nothing on the floor.
- Why: asked for "a more detailed version of the animation bar", then "remove the forge from the background", "make
  sure this looks good with 5 workers", "you can remove the tools", "remove the shield and axe, just keep the
  shelves, put candles on the walls"; "Put it in the game".
- Rejected: the hooded hearth with bellows, a tool rack, a weapon wall (shield, swords, axe), lanterns, a coal bucket
  and quench barrel on the floor.

## 2026-12-18: Cooking gets a fancy pantry and a range (mockups/cooking-pantry)
- Decision: build the mockup as shown. The skill backdrop becomes a fancy pantry with one small round window at the
  top casting a ray of light; the animation bar is reworked (tiled kitchen, preserves, copper pans, the same window)
  and the cook works on a range instead of a campfire. Both follow the day/night cycle through the window only (like
  Inscription). (Not asked: the simple portrait backdrop was redrawn as a pantry too, so it still matches.)
- Why: "mockup a cooking skill background ... to look like a fancy pantry? have one small round window at the top
  casting a ray of light in and make it follow the day night cycle. rework the animation bar background to look nicer
  and follow the day/light cycle too"; "have the animation bar cook on a range"; then "Build it".
- Rejected: not given.

## 2026-12-18: First Day rewards and pacing
- Decision: no item rewards (the Shrimp and Hen are dropped); coins round up to 1,000 with 150 more at the finish
  (farewell 250 -> 400; the new sword step pays 50 and the dummies 100 -> 50 to keep 1,000). The offer's REWARDS header
  is centred and folds; it lists what the work leaves you with. Each step lets you collect only what it needs. The food
  step is 10 shrimp: the first always burns, the rest never do. During the tutorial Tin, Clay and the Copper Sword are
  hidden; a new step (after cooking) has Hale ask for one Copper Sword for the fight, and only one can be made.
- Why: "remove the shrimp and hen. round up the quest coin reward to 1k, with 150 being awarded on quest completion";
  "let the player only collect up to the amount needed"; "the first shrimp always burns so you learn about the burn
  chance"; "hide the copper sword but have hale ask the player to make one, and only allow them to make one, for combat".
- Rejected: item rewards (approved earlier today, now reversed).

## 2026-12-18: Simple portrait skill backdrops
- Decision: in portrait, each skill's node list shows a simple tall scene (144x256: gradient, a few silhouettes, one
  motif) instead of the wide backdrop; landscape keeps the detailed scenes. Tree, fishing-spot and patron scenes, the
  ambient animations and the window light don't show in portrait. Mockup: `mockups/portrait-backdrops/`.
- Why: not given (owner asked for simple backgrounds that replace the current ones only in portrait, then approved
  the mockup).

## 2026-12-18: The tutorial starts with Hale's offer (accept or decline)
- Decision: a new profile can't click anything until Hale's "First Day" offer comes up, at once, with an animated
  entrance. The player accepts the quest or declines the tutorial; declining warns about the coins and items they'd
  miss. Mockup `mockups/tutorial-intro` approved with item rewards: 10 Shrimp and a Hen join the 850 coins.
- Why: "make it so players cant click anything before this pops up, and make it popup asap"; "warn they will miss out
  on items and coins". Approved "with items".
- Rejected: coins-only rewards.

## 2026-12-18: Dialogue typing animation
- Decision: dialogue lines write themselves out with a talk blip; the wobble is style B (the bubble jiggles on each
  blip, letters just appear). Mockup: `mockups/dialogue-typing/`.
- Why: not given (owner asked for writing, a sound effect and a small wobble, then picked B).
- Rejected: A (each letter hops in, the bubble still) and C (both).

## 2026-12-18: The game is renamed Lemrov, and old saves come along
- Decision: Product Name "Rovlem" -> "Lemrov" and Company Name "DefaultCompany" -> "Lemrov". On desktop, the first
  start copies `saves` and `backups` from the old `DefaultCompany/Rovlem` data folder if the new one has no saves.
  Copies, never moves; settings (PlayerPrefs) aren't carried over.
- Why: the owner renamed the game and asked for older saves to be imported automatically.
- Rejected: copying the folder by hand.

## 2026-12-18: Tutorial mines copper only
- Decision: the tutorial's mining step asks for 5 copper ore, no tin.
- Why: "you're only making copper bars", so the tin had no use in the tutorial.

## 2026-12-18: Smithing's lava works moves
- Decision: the lava falls and the bucket lift on Smithing's backdrop are animated; the paddle wheel that drives the
  lift turns with it. Then the river flows too (rightward, the way the wheel's lower paddles push), and embers drift up off the lava.
- Why: "make the lava fall and buckets animated"; "make the river flow animated too"; "make the embers drift up animated too".
- Rejected: not given.

## 2026-12-18: The lava shaft follows your furnace
- Decision: Smithing's backdrop shaft lines up with your furnace with hired workers too (it slides with the first
  lane; the scene is drawn twice as wide so no side runs bare). Replaces "not repositioned for hired workers' lanes"
  below.
- Why: "make the shaft line up with hired workers too".
- Rejected: not given.

## 2026-12-18: Smithing's skill backdrop is the lava works under the furnace
- Decision: the scene behind Smithing's node list becomes an underground lava river whose paddle wheel drives a
  bucket lift up a shaft, off the top edge, toward the furnace in the work scene. The work-scene strip stays as it was.
  No furnace underground. The shaft lines up with the furnace when the smith works alone (lane centred); not
  repositioned for hired workers' lanes.
- Why: "its supposed to be a machine that puts lava into your furnace uptop"; "i want it to look like its feeding
  into the furnace in the animation bar"; "Put it in the game".
- Rejected: a lava-forge work-scene strip ("i wanted the background of the animation bar to be the same"); an
  underground furnace; a cutaway with its own forge drawn above the cavern.

## 2026-12-18: A magical Inscription (mockups/inscription-magic)
- Decision: approved the mockup as shown. Glyph-making gets rune rings, rising light, sparks and a finishing flash in
  the glyph's colour; the skill backdrop becomes bookshelves in a mystical library with windows and flying books; the
  backdrop and the animation bar get day and night through the windows only (their sky and light rays).
- Why: wanted the inscription visuals "more magical" when making glyphs, and day/night that "just make[s] the windows
  change with light rays and such".
- Rejected: not given.

## 2026-12-18: The compost bin is a scene icon like the censer
- Decision: Farming's compost bin strip becomes an icon top right of the farm scene that opens the bin's window. Both
  use one kit part (`SlotButton`): count badge while you have compost, a gold pulse and "!" while your junk makes some.
- Why: "make the compost bin a button similar to the censor".

## 2026-12-18: Skill slots like the censer must be noticed
- Decision: the censer-style icon top right of the work scene is the pattern to reuse for other skills. While it is
  empty and you hold something for it, it glows gold, pulses and shows a "!".
- Why: "i like how the incense button is on the top right of the animation bar. i want other skills to do that but im
  worried players wont notice it"; then picked "do 1 and mockup 3" of: a ready glow, a first-time toast, a card link.
- Rejected: a one-time toast pointing at the slot; a "Light" / "Open" censer line on each incense card
  (`mockups/censer-card-link`, removed: "dont do 3").

## 2026-12-18: Incense lasts Devotion actions; picked from a slot
- Decision: a lit stick loses a charge on every Devotion action except making incense, not only pyre burns.
  The Censer window drops its incense list: the incense slot opens a picker of the incense in your bank, like the
  food and potion pickers.
- Why: "rework the censor mechanic so it lasts for x amount of devotion actions and not just burns"; "make it so it
  works like the food and potion windows where you click the empty incense slot and it opens a window with all the
  available ones in your bank". Asked whether making incense should use a charge: "Skip incense making".

## 2026-12-18: The top action box links to the current skill
- Decision: clicking the top action box can open the skill being trained, but clicking the box must still work faster.
  Built as: the icon square opens the skill (Combat for a fight); the rest of the box stays the fast-work click.
- Why: "i want a way to click the bar at the top to visit the skill youre currently training but i like the click to
  work faster".

## 2026-12-18: Devotion's Altar under the Pyres
- Decision: on the Devotion page the Altar section goes below the Pyres (Your Gods stays on top).
- Why: "altar unlocks later".
- Rejected: not given.

## 2026-12-18: A progress bar at each worker's feet
- Decision: layout A from `mockups/worker-progress-bar`: a thin pixel bar under each worker (gold = swing, red = stun,
  purple = knockout), the figures raised slightly to fit it.
- Why: not given (picked "Build A at the feet").
- Rejected: B, a wooden strip under the scene holding the bars.

## 2026-12-18: Thieving workers have their own hidden Stature
- Decision: each worker has their own Stature that isn't shown; when a worker is caught they lose it (not yours), and
  at 0 they're knocked out alone. Same max and regen as yours; workers drink no tea.
- Why: owner: "i want each worker in thieving to have their own hidden stature bar that they lose when stunned".
  Max, regen and no tea were Claude's defaults, not specified.

## 2026-12-18: Woodcutting forests per tree
- Decision: build `mockups/tree-backdrops`: the Woodcutting backdrop loses its near trunks, stump with axe and log pile;
  every tree gets its own themed forest behind the node list and behind the work scene (the animation bar). Both keep
  the day/night cycle: the bar's sky, sun, moon, stars and fireflies as before, the node-list forest tinted for the time
  of day like Fishing's water. Night-themed trees (Silverbark, Yew, Elderwood) are lifted by day so they still read as
  day.
- Why: owner: "can you remove the close trees and the woodcutting piles? and then can you make a background similar to
  that for every type of tree, and do one for the animation bar as well"; then "build them all but make sure day night
  cycle still works", "make it work for the animation bar and the backgrounds".

## 2026-12-18: Devotion's backdrop follows the patron
- Decision: the skill backdrop behind the node list changes with your patron, not the work-scene strip. A simple
  temple with a blank statue is the default; choosing a god changes the same temple's colours, lighting, statue and
  props (`mockups/devotion-patron-backdrop`).
- Why: owner: "i wanted the skill backgrounds to change, not the animation bar" and "a simple temple as the default
  background with a blank statue. choosing a god changes the background, lighting, statue, etc".
- Rejected: a separate scene per god in the work-scene strip (`mockups/devotion-patron-scene`, removed).
- Then: the mockup was approved and built ("Build the backdrops"), as drawn; merged to the main branch after.

## 2026-12-18: Smithing animation rework approved
- Decision: build the mockup in `mockups/smithing-anims`: smelting at a furnace (crucible on tongs, poured into a
  mould, the bar cools), gear worked white-hot on the anvil with tongs, a strike flash, streak sparks and cooling, and
  a forge backdrop with a side hearth, tool rack and quench tub.
- Why: owner: "Build the rework" (no reason given).

## 2026-12-18: Nails move to Smithing
- Decision: Bronze, Iron and Steel Nails are Smithing recipes instead of Construction's (same item ids and levels,
  five from a bar). Construction keeps planks, bricks and panes.
- Why: owner asked to "move the nails from construction into smithing" (reason not given).

## 2026-12-18: Each crew member works on their own
- Decision: clicking speeds up only the player's own swing, not the workers'; in Thieving, each worker is stunned on
  their own when caught instead of the whole squad. Built as a timer per crew member (output per hour unchanged).
  Stature stays shared: a caught worker still costs Stature, and at 0 the one caught is knocked out.
- Why: owner: "i dont want clicking to speed up worker output, only the players" and "make it so individual workers
  get stunned on their own rather the entire squad".

## 2026-12-18: Gathering times follow item worth
- Decision: gathering node times vary with what their item is worth for its level (cheap = quicker, valuable =
  slower, up to about ±40%), keeping XP per hour. Rich nodes (several items per action) keep their times. Not a
  fixed items-per-hour rule.
- Why: "I don't want it to be an explicit rule but I want gathering times to be more nuanced"; picked item worth,
  XP/h kept, approved the drafted table ("keep rich nodes as they are and build it").
- Rejected: varying by the material's nature; a fixed fast/slow pattern; keeping coins/h fixed too.

## 2026-12-17: Construction is a mostly cosmetic house-building skill
- Decision: Construction builds furniture that you place in your own house: a side-on room (like the work scene) with
  a grid, doors that lead to new rooms. Most pieces are for looks; some (Displays) give effects, starting with the
  Ribbon Board: monsters drop a ribbon that, hung at home, gives more damage against that monster. The house opens any
  time from a Home button in the top bar. Mocked up in `mockups/homestead`.
- Why: owner's idea ("what if its a mostly cosmetic skill like you get a blank room in the animation bar and can choose
  where to place furniture and doors that lead to other rooms"); "any time from a home button, mock it up".
- Rejected: a homestead of always-on bonus rooms, and town contracts (the first plan); showing the house only while
  training Construction.
- Then: the mockup was approved and built ("Approve and build it"). The Construction skill page shows a "work in
  progress" note at the top, and the work is merged when done ("add a "work in progress" note at the top of the skill
  window. also merge after").

## 2026-12-17: Golden Ram is a bred rare only
- Decision: the Golden Ram is the Sheep's rare (replacing the Cloud Sheep), never sold; a new plain Bison (level 85, large pen) takes its shop spot, with the White Bison as its rare. The Sun Ram is gone.
- Why: owner thought it was the rare version of a ram: "i dont want it to be in the shop or a thing unless its a rare".
- Rejected: making it the Sheep's rare and leaving the large pen to top out at the Yak (72); removing it entirely.

## 2026-12-17: Mining backdrop without the timber arch
- Decision: the Mining skill backdrop drops the timber posts and beam; three lanterns hang from iron hooks in the rock, just above the cart's height over the rails (mockup approved).
- Why: owner asked to "remove the wooden arch thing and make lanterns hanging from hooks in the wall slightly above the minecart track".
- Rejected: keeping two lanterns hung from the arch's beam.

## 2026-12-17: Foraging animation rework
- Decision: build the rework from `mockups/forage-rework`: kneel at the plant with a back basket, reach in, cut, toss the
  pick over the shoulder; the basket fills (a level every 3 picks, 4 levels); the plant squashes and springs back; the
  worker is drawn in front of the plant.
- Why: "Build forage rework".
- Rejected: the old standing poke; "try another take" (offered, not picked).

## 2026-12-17: Day and night on foraging, not mining
- Decision: the foraging scene gets day and night like woodcutting (`mockups/day-night-foraging`); mining does not.
- Why: "add day and night to the foraging scene (mining scene wont get it since its underground)".
- Rejected: day and night on mining.

## 2026-12-17: Day and night on fishing, empty water when idle
- Decision: build the fishing day/night mockup (`mockups/day-night-fishing`) as shown: the scene's sky, water and pier
  follow the time of day, and the underwater backdrop is tinted and lit from the surface. While you aren't fishing,
  that backdrop is plain empty water (no plants, no fish); the spot's water fades in when you start.
- Why: "Build fishing day night"; "make it so the default background is just an empty water. when the player starts
  fishing, it fills with the fish and changes colors and themes"; "i want it to be an underwater scene when idle too";
  "just empty".
- Rejected: brightening the underwater lighting further (offered, not picked); the lake-and-pier scene as the idle backdrop.

## 2026-12-17: Day and night on the woodcutting scene
- Decision: build the day/night mockup (`mockups/day-night`) on the woodcutting scene. What drives it is a setting
  (Effects > Day and night): Real clock (the device's time, default), Game cycle (a day every 24 minutes), or Off.
- Why: "make it real clock or game cycle based on a users preference in the settings". The 24-minute day, Real clock as
  default and the Off option are Claude's picks, not the owner's.
- Rejected: none.

## 2026-12-17: Bank Set picker gets a gear button
- Decision: a square gear icon button beside the bank's Set dropdown opens the gear window on that set (mockup option A).
- Why: not given.
- Rejected: B, icon plus a "Gear" label.

## 2026-12-17: Dev tools filters match the mockup
- Decision: the Items tab's filter chips are the mockup's: All, Logs, Bark, Ores, Bars, Orbs, Food, Gear, Pets (Pets gives or takes pets).
- Why: "make the item categories match the mockup".
- Rejected: the game's own item categories (Resources, Bars, Food, Gear, Currency, Misc).

## 2026-12-17: Dev tools in the banner style
- Decision: build the dev tools mockup (`mockups/dev-tools-banner`): plank head, fast forward and infinite resources always shown, three tabs (Items with category filters, Skills with a level stepper, Shortcuts in grouped cards).
- Why: "Build the dev tools" (after the mockup). Category chips use the game's item categories (Resources, Bars, Food, Gear, Currency, Misc) rather than the mockup's Logs/Bark/Ores.

## 2026-12-17: Sword and shield fight pose
- Decision: keep the reworked melee pose in the fight scene: on guard with the blade up and the shield held out in
  front, an overhead chop with a bent arm, the shield swinging back on the blow and up to block when hit.
- Why: not given (approved after seeing the before/after GIFs).
- Rejected: the old pose (straight arm, sword hanging down, shield flat on the back).

## 2026-12-17: The glow pulses
- Decision: the circuit armour's and the Blade's glow pulses in game (the halo breathes, about every 1.8 s).
- Why: "make the glow pulse in game" (after the pulse in the mockup GIF).

## 2026-12-17: The town is called Lemrov
- Decision: the starting town is named Lemrov (the game's name), and Foreman Hale introduces it by name in his first
  tutorial line.
- Why: the owner said the town should be called Lemrov and Hale should introduce it as such. They then renamed the
  Town Outskirts combat area to Lemrov Outskirts (its id `town_outskirts` stays, so saves are unchanged).
  Hale also says that, for some reason, the town has almost every resource known to man "and not enough man. A big
  win-lose for us." (the owner's words), then asks the player if they can help.

## 2026-12-17: Energy blade and circuit armour cosmetics
- Decision: build the energy blade (a look weapon with its own colour row) and two circuit armour outfits (Circuit Suit,
  Grid Sentinel; glow colour row) from `mockups/energy-blade-circuit/`, both free for now, and make them really glow
  (a halo in their colour around every glowing pixel). The owner asked for a lightsaber and Tron armour; the in-game
  names are generic (Blade, Circuit, Grid Sentinel).
- Why: "make them actually glow"; "free for now".
- Rejected: selling them in the shop (maybe later: "for now").

## 2026-12-17: Darker Bogleather
- Decision: darken Bogleather (#33402a, trim #7a8a48) so it differs from Troll Hide.
- Why: "darken bogleather so it differs from troll hide".
- Rejected: none.

## 2026-12-17: Combat: gear stats decide fights; armour tiers become a label; eat cap and min hit
- Decision: drop the armour-tier penalty (+50% accuracy, +60% max hit per tier behind). Armour soaks defence /
  (defence + 2 × the monster's combat level), so the same set blocks less against stronger monsters. In a fight food
  is eaten one bite at most every 4 seconds (auto-eat, Steady Breath and the Eat button share it). A monster's hit
  rolls from a minimum (10% of its max at level 1, rising to 40% at 99) to its max. Max hits retuned so its tier's
  plate set takes the same average damage as before. The monster's tier stays as a suggestion ("TIER N" tag).
- Why: owner felt the tier rule was "convoluted and tacked together". Simulations showed soak alone can't wall off
  under-geared players while eating is instant and unlimited (how no-gear fighting reached combat 63); RuneScape's
  wall comes from how fast you can eat, so the owner picked stats only plus an eat cap, and a min hit so deaths come
  from gear, not bad luck. Being 1-2 tiers behind now costs more food instead of being a wall; no armour still dies.
- Rejected: keep tiers but count each piece (smoother, same hard gate); stats only with no eat cap (no wall); widen
  defence gaps between tiers ~2x (a rebalance of every armour piece).

## 2026-12-17: Leather and robes at tiers 4, 6 and 8
- Decision: add leather and robe sets worn at 30, 50 and 70, so all three styles have a set at every armour tier.
  Claude picked the names and sources: Bogleather (Trolls' Bog Hide), Scaleleather (Wyverns' Wyvern Scales), Frostfur
  (Frost Giants' Frost Pelt); Scholar (Dust), Sage (Steam), Archmage (Void glyphs, shared with Void robes, as no
  glyph sits at 70).
- Why: "add leather and robes for tiers 30, 50 and 70" (the gap left by the ten-tier metal change).
- Rejected: none.

## 2026-12-17: The Reaper's Hall built as mocked up
- Decision: build the Hall from the `mockups/reaper-store` mockup ("Build the Hall"): souls per armour tier, four
  boons, his Keep in souls, four relics, souls sell for 40 coins. The mockup's "Hall portrait frame" became a card-frame
  cosmetic (Grave Edges), the hood the Gravecloth Appearance outfit, and the keeper's "last hour" figure "Earned so
  far". The scythe is a normal one-handed weapon (the game has no two-handed slot).
- Why: the owner approved the mockup by asking for it to be built.
- Rejected: none offered.

## 2026-12-17: Beyond the Tear, the quest to the Reaper's store
- Decision: a quest named at the end of the tutorial (Hale points at the tear in the sky; the player answers "Have you
  SEEN my stats?" with their real combat level and max hit). It opens with the Astral Rift (combat 90 added, like the
  Hollow Star): stand under the tear, beat a quest-boss Titan at the Threshold, meet the Reaper. Finishing it is meant to
  open the Reaper's store (souls from kills); the store itself comes later, mocked up first. The Reaper's door stays
  open whatever the Hollow Star choice was.
- Why: the owner wanted Death's store as a reward for beating the last Rift enemy, reached through the Rift, with a
  quest found early and a fourth-wall joke about the player's stats. The tutorial ending was picked because every player
  sees it ("if people dont do combat they wont be enticed" by a quest from their first death).
- Rejected: starting the quest at the first death or from a drop; counting a normal Astral Titan kill (a quest boss
  instead); a fixed joke line instead of real stats; making the quest come before the Hollow Star.

## 2026-12-17: Colours of the new metals
- Decision: keep the art colours: Copper reddish (#d06a3c), Titanium pale champagne-grey (#b8b2a6), Starforged azure
  (#3f9fd8, between Starsteel's cyan and Astralite's indigo). Approved from the sprite sheet
  (`mockups/mining-smithing/new-art.png`).
- Why: not given.

## 2026-12-17: Ten armour tiers, alternating pure metals and alloys
- Decision: armour goes to 10 tiers, one every 10 levels. Plate: copper 1, bronze 10 (copper + tin), iron 20, steel 30
  (iron + coal), titanium 40 (new ore and rock), duskite 50 (+ coal), starsteel 60 (ore only), Starforged 70 (starsteel
  ore + coal; name picked by Claude at the owner's request), aurorite 80, astralite 90. The Sapphire Geode is removed.
  Leather and robes keep their 7 sets; tiers 4, 6 and 8 stay empty for them for now (the owner will design those).
  Monsters keep needing the same gear as before (their tier numbers follow it); new monsters for the in-between tiers
  will come later (dungeons). The Geode's coal isn't replaced ("that source of coal is fine for now").
- Why: copper needs only one ore, so it fits tier 1 and makes bronze, an alloy, the next step; the chain then
  alternates pure metal and alloy. This fills the empty 30/50/70 levels in Melee and frees the Geode's slot.
- Fit: the owner's first list had Titanium at 50 and Duskite and Starsteel both at 60, leaving 40 empty; Claude moved
  Titanium and Duskite down 10 so the ten metals fill the ten tiers, and the owner went ahead with that chart.

## 2026-12-17: Quest nodes give a little loot and skill XP
- Decision: quest-only nodes give small loot (about a third of a normal node's: the skill's own material and/or coins;
  a coin purse for one-action steps) and XP in the skill they use (kept at a normal node's rate for their level).
- Why: the owner: "quests nodes should give small loot and also give small exp in the skill theyre using."
  Asked whether "small exp" meant below a normal node's rate, the owner chose to keep XP as is.
- Rejected: lowering quest node XP below a normal node's rate.

## 2026-12-17: One Choose box for plots, pens and the compost bin; equal-height cards (mockup approved)
- Decision: build `mockups/pen-choose` as shown: every pen slot and farm plot card is one height (the buttons sit on
  the card's floor); an empty one has a single Choose an animal / Choose a seed box that opens a picker popup like the
  potion and food pickers (only what you hold, owned-but-too-high ones locked with their level). The compost bin's
  rows become one Add junk box: pick a junk in the popup, then Add 1 or Add all.
- Why: the owner wanted the cards the same height regardless of contents, and a list "like selecting a potion or food"
  instead of a well per animal or seed; "also do the same for the plots and the seed picking as well as the compost".
  Approved with "Build both mockups". The seed popup has no Buy in shop (seeds aren't sold; it says where they drop).

## 2026-12-17: Tutorial goals keep your items
- Decision: Hale's goal steps only check what you gathered; he takes nothing from the bank. The log and ore buttons
  say "Show him" instead of "Hand them over".
- Why: the owner wants new players to keep what they gather; only the wording was wrong.

## 2026-12-17: Charcoal Patch and Smoke Ring
- Decision: Burnt Food can be planted as a Charcoal Patch (Farming 1, 8h, 1–3 Burnt Food back, no compost). 1 harvest
  in 30 gives the Smoke Ring: skilling jewellery for Cooking's ring slot, burn chance 25% lower. It competes with the
  Sapphire band for the slot. Approved from the mockup (`mockups/smoke-ring`).
- Why: the owner liked planting the joke item for a chance at "a specific item", and wanted that item to make you burn
  less; burning stays possible so Burnt Food is still reachable for the completion log.

## 2026-12-17: Areas open on kills of any enemy in the area before
- Decision: an area opens after N kills (20 for the Town Outskirts, 25 after) of any monsters in the previous area,
  added up, instead of N kills of that area's last monster.
- Why: the owner asked for "kill x enemies from the previous area" rather than a specific enemy.
- Kept the counts (20, then 25) even though weaker foes now count, which makes areas with several monsters quicker
  to open: the owner chose not to raise them.

## 2026-12-17: Tier 0 weapon names
- Decision: the slingshot is named "Oddly-Shaped Bow", the wand "The Stick You Found As A Kid", the wooden sword
  "Undeniably Legendary Heroic Item" (ids stay slingshot, simple_wand, wooden_sword).
- Why: the owner picked the joke names.

## 2026-12-17: Tier 0 weapons
- Decision: add a Slingshot (Ranged), Simple Wand (Magic) and Wooden Sword (Melee) as tier 0 weapons: infinite ammo
  (no arrows or glyphs used) but worse damage (no ammo bonus, weaker stats than crude/bronze). Not craftable: unique
  drops (one of each) from the Training Yard dummies.
- Why: "theyre infinite ammo but worse damage ... i dont want them craftable, i want them as unique drops".

## 2026-12-17: Husbandry care animations (mockup approved)
- Decision: build the mocked-up care animations: Feed (grain flung from a pail at the hip onto the ground), Play
  (a feather wand flicked over the animal, a heart pops) and Groom (a brush stroked along its side, fluff and a
  sparkle), shown while tending in place of the pitchfork; the worker is drawn in front of the animal.
- Why: the owner wanted the character to do something different for each care kind, and approved the mockup as shown.

## 2026-12-17: Monsters drop raw meat
- Decision: once Butchery was in, monsters drop its raw meats as small cargo extras (15-30% a kill): Chicken and
  Goblin raw chicken, Bandit rabbit, Troll goat, Wyvern mutton, Frost Giant yak. Undead, stone and astral foes don't.
- Why: owner: "add meat drops to monsters now that butchery is in", after the fish and egg drops.

## 2026-12-17: Egg and milk dishes
- Decision: add Omelette, Custard, Cheese and Fish Pie to Cooking's Meals, so Husbandry's eggs and milk have a use.
  Picked from a longer list (Boiled Egg, Fish Cakes, Potato Gratin, Honey Cake were left out).
- Why: owner: "add the egg and milk recipes", after eggs and milk turned out to feed nothing.

## 2026-12-17: Meals sell for about 3x their ingredients
- Decision: raised meals from about 2x to about 3x their ingredients' sell value (at least 2.5x, tested). No meal
  buffs for now; healing stays as it is.
- Why: owner: "just make meals a high value sellable for now", then "yes make it 3x".

## 2026-12-17: Meals sell for about twice their ingredients
- Decision: every Cooking meal (the Meals group) sells for about 2x what its ingredients sell for (at least 1.5x,
  tested). Before, most meals sold for less than their crops, fish and dish. Meal bonuses when eaten ("Well Fed")
  were discussed and left for later.
- Why: the owner wanted meals worth making: "or just sell for a shit ton"; picked repricing first, bonuses optional.

## 2026-12-17: Sift Weeds (mockup approved)
- Decision: build `mockups/sift-weeds` as shown: a Farm chores card, Sift Weeds (level 3, 3.0 s, 10 xp), 5 Weeds a
  sift for a 25% chance of a seed you can plant now (level and rank), higher crops rarer, never a tree sapling.
- Why: asked "what else could weeds do"; picked sifting for seeds ("mock up sift weeds"), then "Build Sift Weeds",
  "merge after".

## 2026-12-17: Compost bin (mockup option B)
- Decision: build `mockups/compost-bin` option B: a slim compost bin strip under the field head (like the foreman bar),
  not a bin card in the plot row. 5 Weeds or 3 Burnt Food make 1 compost at once (no XP); planting with compost gives
  that harvest +25% crops. One Auto-compost setting (on the strip, on by default) decides whether plantings use it,
  farmhands' and trees' included; an empty plot shows a line saying whether it will, instead of its own toggle.
- Rejected: option A (bin as the first card in the plot row).
- Why: asked "what would a compost system even do", picked +25% harvest; "mock up the +25% harvest compost bin";
  "Build B strip", "merge after".

## 2026-12-17: Cooking burns food
- Decision: every Cooking dish (not teas) can burn: 30% at the recipe's level, falling evenly to 0% 25 Cooking levels
  later, and the recipe's proficiency wears it down too (alone it clears it at 51; the two add up). A burn uses the
  ingredients, gives half XP (full proficiency) and one shared item, "Burnt Food" ("who cares what it used to be"),
  which counts in the completion log and is a small offering to Morvaine. Saves that already can't burn anything get
  one Burnt Food on load so the log can still be finished.
- Why: asked "should cooking burn food and lessen chance with levels and prof?", then "build it with those numbers";
  on one joke item for every burn: "who cares what it used to be, its all useless now"; on the completion log: "its
  statistically unlikely to get from lvl 1 to 99 in a way that doesnt give you the item"; "build it, call it Burnt
  Food, merge".

## 2026-12-17: Death jingle
- Decision: the owner's "depressing death notification" mp3 plays on each combat death (in place of the Reaper's
  bell: the owner tried both together and dropped the bell), dips the music like the level-up jingle, and plays once in the Welcome back reveal on the Reaper alert.
- Why: "add a sound effect when you die that works like the level up jingle and plays on return as well".

## 2026-12-17: Shop Sell tab as a grid + sell card (mockup option A)
- Decision: build `mockups/shop-sell` option A: item tiles in a grid, the picked one's sell card at the right (amount
  field, slider, quick picks, one Sell button, Lock), and "Sell all unlocked" in a footer with the unlocked worth.
- Rejected: option B (slim rows grouped by category with Sell 1 / Sell… / Sell all per row).
- Why: asked for "a better sell layout" than rows of nine steppers each; picked A ("Build A grid").

## 2026-12-17: No rule on bones; Butchery gives bones
- Decision: delete the test rule that held bones from a skilling node to 50-75% of a fighter's rate, and give
  Butchery its bones back as in the mockup (1 / 2 / 3 by animal size).
- Why: "i dont want a rule about bones". The rule came from an earlier session, not from the owner.

## 2026-12-17: Butchery mockup approved and built
- Decision: build `mockups/butcher` as drawn (Butchery and Meat groups in Cooking, double-meat odds, rare variants
  give double). Two changes while building: butchering gives no bones (bones from it would far outrun a fighter's
  bone drops, which the side-rate rule caps), and three heals moved to fit the food ladder (Mutton Chop 145, Pork
  Roast 160, Golden Roast 335).
- Why: "build, merge".

## 2026-12-17: Butchery goes in Cooking, with a chance of double meat (mockup asked for)
- Decision: animals from the bank are butchered in Cooking (not Husbandry) into raw meat, then cooked like fish.
  Butchering has a chance of extra meat so it's worth doing. Mocked up in `mockups/butcher`, not yet approved.
- Why: "wouldn't a cook know better how to butcher than the one who raises and ships them?"; extra meat "to make it
  worth doing".
- Rejected: butchering in Husbandry; an instant Butcher button; cooking an animal straight into a dish (no raw meat).

## 2026-12-17: Tool bar costs halved
- Decision: every shop tool tier costs half the bars (25/50/100/200/400 instead of 50/100/200/400/800); coins and
  levels unchanged.
- Why: "halve the bar costs for each tool tier".

## 2026-12-17: Welcome back intro without the spin
- Decision: the Welcome back name plank fades in (short slide down) instead of popping from a squashed scale with a
  bounce; the rule's ◆ fades in instead of spinning.
- Why: "i dont like how the welcome back windows have the wooden plank label do a spin, i want it to be cleaner".

## 2026-12-17: Bank Skilling filter joins the sort strip
- Decision: the "Skilling" filter chip goes at the end of the bank's sort chip strip (after a thin rule), not on a
  separate "Show" row; on phones that strip scrolls sideways under the search.
- Why: "I want the "Skilling" to be a part of those filters not a separate filter like in the landscape pic".

## 2026-12-17: Action queue rework with goals (mockup approved)
- Decision: build `mockups/queue-rework` as shown: every step has a goal and a time cap (ends at whichever comes
  first). Goals: Time only, Level, Count (actions, an item gained, an item used up) and Until found (any drop, any
  gear, "only if new to me"; on Thieving, its stealth gear piece). 24-hour timeline, goal + cap boxes on the running
  step, one-line rows with an inline editor. Also: a Count goal can stop at a set amount of *any* item collected
  (the "Any item…" picker), not only the step's own outputs.
- Why: "build it as shown, merge. Also make it so you can set it so it stops when you collect a specified amount of
  any resource"; asked for goals "until a certain level", "a certain amount of items processed or gained", and "until
  a specific item type is obtained (like a thieving gear piece)".

## 2026-12-16: Touch info cards stay open
- Decision: on touch, a long press opens the info card and it stays after the finger lifts. The next tap anywhere
  only closes it; holding the card opens its wiki page. Holding the thing itself no longer opens the wiki.
- Why: "holding the thing brings up the popup that goes away on a tap anywhere only. And you can hold the popup to
  bring up the wiki".

## 2026-12-16: Potion belt buttons in the banner style
- Decision: a slot's Choose/Change is a small gold ribbon (the row's main action); Clear is a small red trash diamond
  (dim when the slot is empty), like the profile card's delete.
- Why: "make the choose/clear buttons match the current ui design"; approved the mockup.

## 2026-12-16: Potion belt slots get a Choose picker
- Decision: each belt slot (combat, skilling) has a Choose/Change button that opens a popup of icon tiles, like the
  combat food picker: Empty, then every potion of that kind in your bank. Picking one drinks it into the slot. The "In your bank" list under the slots is removed.
- Why: "make it so the potion window has an option to choose the skilling or combat potion, which opens a window
  similar to the food window in combat". Approved the mockup, and dropped the bank list: "its not useful now
  with the extra sub window".

## 2026-12-16: No natural HP regen
- Decision: HP doesn't regenerate on its own. Auto-eat is the passive way to heal; a regen item (Mint Mending, now
  1% of max HP a second) and lifesteal/Soul Siphon stay. The regen talents are replaced, not boosted: Second Wind,
  Field Dressing and Meditation give +food healing; Steady Breath eats after a kill (up to a line above the auto-eat
  one, whole bites only). Threat tags are retuned (Easy < 8%, Fair < 35% of max HP a kill) instead of cutting monster
  damage. Dummies keep hitting: no food means a knock-out.
- Why: "auto eat should be the only way to passively regain hp unless using a specific item"; "its fine if no food
  gets knocked out, thats the point".
- Rejected: regen talents that only boost potion regen; Mint Mending at 0.5%/s; dropping lifesteal; harmless
  dummies or starter food; lowering every monster's max hit; leaving threat tags as they were.

## 2026-12-16: No top-bar Food button
- Decision: the top bar's Food button (and the portrait More sheet's Food tile) is retired; food is picked only in the
  Combat panel (its Food button) or from a food's bank page.
- Why: "its not useful since combat only uses food and that can be changed in the combat window".

## 2026-12-16: HP is 100 + 10 a Hitpoints level
- Decision: max HP is 100 at Hitpoints 1 and +10 a level (was 100 a level). Monster max hits and food heals are scaled
  by the same ratio at their level (new HP ÷ old HP there), so fights feel as before with smaller numbers.
- Why: "make HP 100 by default again, and the HP skill gives you 10 per level"; asked about balance, chose "Rescale to
  match" over changing HP alone.

## 2026-12-16: Bank Skilling filter, not a tab
- Decision: the bank gets a "Skilling" filter chip (next to Sort) that narrows the open tab to skilling items: outfits,
  skill gloves, skilling jewellery, Thieving stealth items and Devotion relics. The normal grid, only those items.
- Why: the owner wanted to see their skilling items "like the regular bank slots just with only those items", then
  said "dont make it a tab, make it a filter".
- Rejected: a collection view with ghosts for missing items (per-skill rows, sectioned grid, a "Finds" card per skill),
  and a built-in Skilling tab.

## 2026-12-16: Gear slots list the bank's fitting gear
- Decision: clicking an empty slot in the Gear window or the Combat Gear popup lists every bank item that fits it (best first) with Equip; clicking a taken slot shows only the worn item's stats and a button that sends it back to the bank. Replaces "the Gear window lists no gear to put on: that's the bank's job".
- Why: "i want it to check the bank for all items compatible with the slot and show them in the list under when clicking on a blank slot. when clicking on a taken slot, just show the current item stats and the option to remove it to bank."
- Rejected: none.

## 2026-12-16: Bank Equip opens on the gear's own combat style set
- Decision: selecting combat gear in the bank sets the Set dropdown to that gear's style (bow and leather Ranged, sword and plate Melee, staff and robes Magic); gear with no style keeps the worn set.
- Why: "i want a piece of gear to automatically select its respective combat style equipment set in the bank item panel".
- Rejected: none.

## 2026-12-16: Cartography expanded map restyled (mockup approved)
- Decision: build `mockups/cartography-map` as shown. The map and side panel go in one banner card. The hint becomes a dark ◆ strip across the top of
  the map. Auto explore becomes an Off / On seg. A square fold box replaces "Collapse map". The side panel gets a status tag, the node in a
  framed portrait with its ActionTimer and survey count, a PROGRESS section and the legend. The main action is a
  big gold ribbon across the panel.
- Why: the owner asked for the map to match the new UI standard and for a bigger "Survey here" button for manual clicking.

## 2026-12-17: Temp worker mockup approved and built
- Decision: build `mockups/temp-worker` as shown: from Practitioner until the first hire, the work scene's worker
  button opens a Temp Worker window to rent one worker by the hour (+1× items, no XP), 15 coins × skill level an
  hour, 8 h max, runs down only while the skill is trained. Hiring a worker for good replaces it and refunds the
  time left.
- Why: the balance bots showed an all-rounder reaches no Master rank (level 60) in 60 hours, so workers came too late;
  the owner asked whether a temporary hire would work early on, then "Approve and build it".
- Rejected: first worker at level 40; Master at 50; a weaker permanent apprentice helper.

## 2026-12-17: The rented early worker is a "Temp Worker"
- Decision: the worker rented by the hour before the Master rank (proposal `mockups/temp-worker`) is called a Temp
  Worker, not a day labourer. The mockup itself is not approved yet.
- Why: "call it a temp worker".
- Rejected: "Day Labourer".

## 2026-12-16: Hitpoints page gets Vitals and a Survival tree
- Decision: build `mockups/hitpoints-survival`: a Vitals card on top, then a 9-talent Survival tree (Endurance,
  Recovery, Grit) drawn in the new skill tree layout (as the Melee page's Skill tree tab, detail card and + Rank).
  1 point every 3 Hitpoints levels; always on, whatever style you fight with. Steady Breath stacks with the styles'
  regen talents (the open question; stacking keeps every existing tree as it is).
- Why: "the hitpoints skill tab is completely empty. what should it even do"; picked the survival tree with vitals on
  top, then "make it look like the new layout that was made for the trees", then "Build Hitpoints tab".
- Rejected: a plain stats sheet only; removing the tab; the column-of-cards tree look.

## 2026-12-16: Combat skill pages use one window with Abilities / Skill tree tabs
- Decision: the Melee, Ranged and Magic pages put Abilities and the Skill tree in one full-width window with tabs
  (mockup `mockups/skill-page-layout`, option B). Abilities are tall tiles with big icons and full descriptions, and can
  be dragged and dropped onto rotation slots. The Skill tree is drawn as a tree (root, 3 branches, links) with sockets
  left for side nodes.
- Why: the side-by-side windows weren't the same size and "look off"; abilities needed "more emphasis on the icons
  and the descriptions"; "the abilities section is perfect, except make it so players can drag and drop ability icons
  into the rotation slot"; "make it more like a tree since i want to add side nodes one day".
- Rejected: option A (both windows side by side at the same height).

## 2026-12-16: Stealth follows a curve
- Decision: a job's perception = the Thieving level you'll have 10 levels past it (99 max) + proficiency 99 + the gear
  stealth it needs, 1 + 44 × (level / 95)^2.2 (+1 at the Farmer, +45 at the top heist of the 49 a full set gives).
- Why: the owner wants "a little to help cap off the early game stuff and then by the end game ... you really need to make
  sure you have bonuses", and "if you only do the first node until 99 and never use gear, i want it to max out at 100%".
  Shown with a simulation in the real game code before building: Farmer-only, no gear, reaches 100% at level 55.
- Rejected: trimming the gear back to +40 total with the old straight-line perception; keeping it as it was.

## 2026-12-16: Stealth items become worn stealth gear
- Decision: all stealth items only give stealth while worn, equipped from the bank like totems. Each goes in the slot its
  design suggests (hood on the head, slippers on the feet, a pocket item in a pocket), with at least one item for every
  gear slot: 14 pieces, the 4 new ones from chests and break-ins. They go in the Thieving gear set (pocket items in
  either pocket) and need the Thieving level of the job that drops them.
- Why: owner request ("i want it to be worn to get the bonus ... equipable from the bank like the totems are"; "theyre worn
  on any part, depending on the items design ... i want an item for each slot at least").
- Rejected: only the Burlap Hood worn; every stealth item in the two pockets; one extra stealth slot.

## 2026-12-16: Armour tier tag on the monster card's portrait (mockup option A)
- Decision: build `mockups/armour-tier-tag` option A: a "TIER N" tag across the bottom edge of the monster portrait,
  mirroring the LV tag; dim gold = enough, bright gold = 1 behind, red = 2+ behind; a hover explains it.
- Why: owner picked A (the recommended one: the most compact, the card keeps its size).
- Rejected: B (a fourth stat chip), C (a third line in the odds box).

## 2026-12-16: Armour tiers are numbers set on the items
- Decision: every helmet, body and legs piece carries an armour tier, 1 to 7 (bronze/leather/apprentice 1 ... astralite/
  rifthide/astral 7); monsters show "Tier N". The tier is set on the item, not worked out from its wear level.
- Why: owner's idea: "bronze and leather are just tier 1 and the monster says need tier 1", so similar tiers and other
  ways to get them (drops, quest rewards, new armour lines) can be added later.
- Rejected: tier from the wear level, named by metal / leather / robe (the earlier build).

## 2026-12-16: Late leather and robes get more defence
- Decision: leather and robe tiers worn at 40+ get extra defence (leather ×1.2, robes ×1.6), so with a shield one
  armour tier behind is survivable for every style, as with plate. Plate still blocks the most.
- Why: owner picked evening out Ranged and Magic over keeping them stricter late (after the armour-tier change, they
  could be one-shot one tier behind where plate couldn't).
- Rejected: a smaller tier penalty per style; keeping it strict.

## 2026-12-16: Combat gates on armour tiers
- Decision: idle combat should only work with the proper setup. Early combat is rough but doable; soon after it is
  impossible without gearing up. Done with an armour-tier penalty: each monster from the Goblin on needs a tier; each
  tier your armour is behind gives it +50% accuracy and +60% max hit. Max hits retuned so your tier's set takes ~18%
  of your HP a hit at the monster's level, one tier behind ~33%, two behind over 40% (deadly). No armour dies from the
  Bandit on.
- Why: an audit showed you could fight with no gear up to combat 63 just by eating more food; the owner wants gear to
  be what makes combat idle.
- Rejected: retuning monster stats alone (can't make "no gear dies, right gear is fine" early, since early armour soaks little).

## 2026-12-16: Gear button: combat always means the current style
- Decision: when the Gear button would open a combat set (from Combat, or gear last put into Melee/Ranged/Magic), it opens the
  style you use now.
- Why: not given; the owner asked for combat to always open the current style's set.

## 2026-12-16: Gear button opens on the relevant skill's loadouts
- Decision: the top-bar Gear button opens on the shown skill's (or Combat style's) loadouts. On any other screen it opens on
  the last skill panel visited or the last set gear was put into (e.g. from the bank), whichever came later. It's saved, so it survives a restart.
- Why: the owner wanted the button to land on the loadouts they're working on, not always the worn set, and to keep it after a restart.

## 2026-12-16: Quests always show in the sidebar
- Decision: after the tutorial, Questing is always in the sidebar, not hidden until a quest can be started.
- Why: "always show Questing in the sidebar" (it had gone missing from the list).
- Rejected: keeping it hidden with a hint when it's close; leaving it as is.

## 2026-12-16: Outfits hide under worn gear in the fight
- Decision: in the fight scene, a worn helmet, body or legs hides that part of the picked outfit (drawn plain under it).
- Why: owner request ("make the outfit hide under the helmet and armour").
- Rejected: none offered.

## 2026-12-16: The fight scene shows the equipped gear
- Decision: the player in the combat scene wears the weapon, helmet, body, legs and shield actually equipped (drawn as
  layers over the body, so every item gets a look), instead of a fixed sword-and-shield look.
- Why: owner request ("make it so the combat animation bar shows the player wearing the gear and weapons they have equipped").
- Rejected: none offered.

## 2026-12-16: An Eat button under your HP bar
- Decision: your nameplate in the fight scene gets your food and an Eat button (eats one now) under the HP bar.
- Why: "add an eat button and health bar ... instead add it under the players HP bar".
- Rejected: putting it on the loadout bar's Food button ("dont add it to the button").

## 2026-12-16: Combat panel rebuilt from the commented mockup
- Decision: build the combat-screen mockup the owner shaped through comments: a loadout bar of four buttons
  (Rotation, Style, Food, Gear: icon, kicker over title, value chips, chevron) that open popups; your nameplate is HP
  with the eat line only (no food); the route is one sideways scrolling row; "◆ ROUTE FROM TOWN ◆" and the area's name
  (gold, flavour under it) are centred fold headers with the chevron at the far right; monster cards get the LV tag on
  the icon's top edge, HP/ATK/DEF chips, "You hit" / "It hits" rows, and a plain FIGHT button; no threat or WEAK tags,
  no "per kill".
- Why: the owner's comments on the mockup ("make this a single line with a carousel scroll", "remove the trivial and
  weak chips", "make these normal non-ribbon buttons", "add a bar with icons that open the rotation window, style
  window, food window and gear window", "just have a player hp bar with no food indicator except the auto eat line",
  "center this and make it collapsible"), then "build and merge".
- Rejected: the LV tag on its own line above the icon ("no i liked how it was before just raise the top of the icon").

## 2026-12-16: Combat HP and food sit on the fight scene
- Decision: your HP and food move from the bar under the scene to a nameplate at the scene's top left; choosing food
  is a popup instead of an inline picker.
- Why: "move the hp and food display to the top left of the animation bar for combat. make choosing a food a popout
  box". Replaces the earlier "no nameplate for you in the scene".

## 2026-12-16: Combat header matches the skill pages
- Decision: the Combat panel's header and scene frame look like a skill page's; the header shows the style you fight
  with (its level, XP and proficiency) and changes with the style bar. The "◆ COMBAT ◆" plank and levels line go.
- Why: "make the combat animation bar and headers match the skills. just make it show the exp bar based on which
  combat style youre using".

## 2026-12-16: Combat panel: two long bars, gear behind a button on the scene
- Decision: build `mockups/combat-layout`: under the scene, your bar (HP with the eat line, food, rotation), then the
  style bar (style, stance or spell, skill tree), then the route. Gear moves to a button at the scene's bottom left that
  opens the loadouts in a popup (arrows and scouting reports go there too). No nameplate for you in the scene.
- Why: the owner asked for this layout; "no nameplate needed, build and merge".
- Rejected: the two even Equipment and Attack style cards (with minimize strips).

## 2026-12-16: Ranged and Magic abilities built as mocked up
- Decision: build `mockups/ranged-magic-abilities` as shown: 7 abilities each for Ranged (precision and tempo) and
  Magic (burns, wards, healing), same unlock levels, slots and page layout as Melee. New kinds: Sure hit, Mark, Haste,
  Shield, Drain. Abilities use ammo (Volley 3 arrows, Chain Lightning 3 casts, Arcane Bolt 2, Meteor 4, Hunter's Mark
  none); short of ammo, an ability uses what is left. Hunter's Mark is its own action (no shot).
- Why: "build and merge".

## 2026-12-16: Melee rework built (abilities, proficiency, per-style loadouts)
- Decision: build the melee rework mockup (`mockups/melee-abilities`) as shown: Melee proficiency from landing hits
  unlocks 7 abilities and rotation slots, switched on and ordered on the Melee page beside the skill tree; the Combat
  panel keeps two even cards (Equipment with the style's 3 loadouts, a slot picker from the bank and the food row;
  Attack style with the style tabs, stance and rotation), and cooldowns show under your nameplate. Unlocked abilities
  are announced, not switched on by themselves, so a fight (and its kill-time estimate) never changes on its own.
- Why: "build and merge".
- Rejected: separate Food and Combat style cards; one Combat set of loadouts for every style.

## 2026-12-16: Combat loadouts: 3 per style
- Decision: combat gear gets 3 loadouts per style (Melee, Ranged, Magic: 9 in all) instead of one Combat set of 3.
  The Combat panel's Equipment card shows only the current style's 3 (follows the Attack style tab); a style's
  weapon slot only takes that style's weapons.
- Why: not given ("make it 3 loadouts per style").
- Rejected: one Combat set of 3 loadouts shared by every style (today's rule).

## 2026-12-16: One gear ladder for every style
- Decision: all tiered gear is worn at 1/10/20/40/60/80/90 with the metal tiers' bonus steps. Bows and staves: Ironwood
  80, Elderwood 90, Astral 95 (above every other piece). Leather and robes get a level-10 tier (Studded Leather from a
  Tanned Hide that Bandits drop; Initiate robes with Earth glyphs).
- Why: the owner asked to "align the gear wear levels across bows, staves and armour", then picked these options.
- Rejected: Ironwood 70 / Elderwood 80 / Astral 90 (keeps an extra step at 70); only moving Ironwood to 80; leaving
  leather and robes without a level-10 tier.

## 2026-12-16: Design doc split from the README
- Decision: `DESIGN.md` holds the player-facing design in plain words; README "How the systems fit" stays the technical
  side, grouped into Core rules, Economy, Combat and gear, Skills, Goals and collection, Guidance and App. Paused
  systems (Exchange, gathering yield) shrink to short notes. Stale shop numbers (tools, workers, overtime) fixed.
- Why: after a review of the README's design section, the owner said "fix 1-5" (stale numbers, paused systems written
  out in full, Devotion out of order, scattered topics, code details mixed into the design).
- Rejected: none.

## 2026-12-16: Tutorial combat step shows only its monster
- Decision: while a tutorial step has a monster goal, the combat list shows only that monster (until it's handed in); monster cards drop the "◆ QUEST ◆" tag.
- Why: "make only the straw dummy show during the tutorial quest", "remove the quest chip on the node".
- Rejected: none.

## 2026-12-16: Tutorial guide opens folded groups first
- Decision: when the guide's node sits in a folded group, it glows the group header first, then the node.
- Why: "since headers start collapsed, ... highlight the headers for the nodes so players have to click those THEN the node".
- Rejected: none.

## 2026-12-16: Tutorial guide covers the hen step
- Decision: the guide also points at the hen's Buy button in the Shop (via Supplies), the hen to put in the pen, Tend
  and Play.
- Why: "make the guide point at the hen buy and tend buttons too".
- Rejected: none.

## 2026-12-16: Tutorial guides with a soft glow and pointer
- Decision: build the `mockups/tutorial-guide` look: the tutorial glows the one thing to click next (sidebar entry, then
  the node card, then the next goal's card, then the tracker for the hand-in) with a gold "◆ OPEN MINING" pointer, and
  the tracker lists the step's goals. Nothing is dimmed or blocked. The glow is soft, not a ring.
- Why: "make the tutorial guide the player where to go with highlighted buttons and nodes"; then "make it a soft glow
  instead"; approved with "yes build it".
- Rejected: a hard gold ring with a dashed outline (the first mockup).

## 2026-12-16: Potion belt window cleanup
- Decision: from the owner's comments on the potion belt mockup: the title must fit in full; drop the subtitle ("No
  potions open" / "2 of 2 open"), the "YOUR BELT · one of each kind" heading and the hint text at the bottom; add a
  separator under the header; the bank heading only says "IN YOUR BANK" (no note), centred, in the usual gold caps (owner: "keep it caps").
- Why: not given (mockup review comments).
- Rejected: none.

## 2026-12-15: Gear window's not-worn note
- Decision: for a set you don't wear, the note says "Currently editing X skill's loadouts" instead of "Saved for X: put
  on when you start ... Pockets are shared."
- Why: "move the hp and food display to the top left of the animation bar for combat. make choosing a food a popout
  box". Replaces the earlier "no nameplate for you in the scene".
- Rejected: none.

## 2026-12-15: Gear window header and empty slot cleanup
- Decision: from the owner's comments on the gear window mockup: drop the LOADOUT label and the "› wearing · saves
  here" note; centre the loadout tabs; subtitle reads "Wearing Mining Loadout 1"; drop "click a slot to see it" and
  centre the slot title; the empty slot says "NOTHING EQUIPPED IN HEAD SLOT", centred.
- Why: not given (mockup review comments).
- Rejected: none.

## 2026-12-15: No bank worth on the Sell tab
- Decision: the shop's Sell items tab shows only its name, never the bank's value, in any orientation.
- Why: not given ("i dont want the sell button to have the bank value in any orientation").

## 2026-12-15: Clay, pottery and glass for vials
- Decision: Mining gets clay and sand; Crafting makes a generic Cooking Dish from clay (used by every recipe that needs
  a dish: the soups, stews and pie) and Molten Glass from sand, blown into Empty Vials. The Herblore shop keeps
  selling vials. Sand is mined, and also comes from other places (coastal fishing spots and Stone Golems).
- Why: owner: "just make a generic cooking dish item that can be used for any recipe that needs a dish for now";
  shop vials kept (recommended option); sand: "mining but make it come from some other areas".
- Rejected: sell-only pottery, a Herblore-only use, removing shop vials, sand only from coastal fishing.

## 2026-12-15: Every panel header uses the shop's plank header
- Decision: Bank, Combat, Queue, Completion log, Achievements, Wiki, Settings and Appearance (and every other panel on `Banner.Head`) share
  the shop's header design and layout: icon frame at the left, "◆ TITLE ◆" on a wooden plank in the middle between
  gold ◆ rules; extras (coins, buttons, tags) beside the frame or after the right rule; bar and subtitle centred below.
- Why: not given (the owner asked for these screens' titles to match the shop). Later extended to the Gear, Food and
  Potion belt windows, then to Daily tasks and every pop-up: all `Window`s and `Popup`s now use the plank head.
- Rejected: none.

## 2026-12-15: Fold animation also on Statistics and Settings folds
- Decision: the Statistics panel's sections and the Settings panel's folds use the same fold animation; Statistics
  section heads get the gold line sweep like the shop's group heads.
- Why: not given ("do the statistics and settings folds too").

## 2026-12-15: Fold animation also on loot tables and the rank side-tab
- Decision: loot tables slide open and shut like Needs boxes; the Ranks side-tab folds sideways with the same timing
  (its width runs to the new size while its content fades up).
- Why: not given ("do the loot tables and rank side-tab too").

## 2026-12-15: Fold animation also on the foreman bar, pens and Needs boxes
- Decision: the foreman bar, Husbandry's pens and node cards' Needs boxes use the same fold animation (0.22 s, eased
  out). The foreman bar changes its whole layout when it opens, so it animates like a node card (height runs to the new
  size, content fades up).
- Why: not given ("yes, do the foreman bar, pens and needs boxes too").

## 2026-12-15: Fold animation also on the Devotion shrine and altar
- Decision: the shrine (Your Gods) and Altar groups use the same fold animation as the skill panel's group headers.
- Why: not given ("add it to the shrine and altar folds too").

## 2026-12-15: Fold animation also on node cards
- Decision: a node card's fold uses the same motion (0.22 s, eased out): the card swaps to its folded one-row layout
  (or back) and its height runs from the old size to the new one while its content fades up from dim.
- Why: not given ("add it to the node card folds too").

## 2026-12-15: No Equip best button anywhere
- Decision: the Gear window loses its Equip best button as well, so the game has none (gear goes on from the bank).
  `Game.EquipBest` stays in Core.
- Why: owner: "remove equip best from the gear window too".

## 2026-12-15: Fold animation C also on the farm field and shop groups
- Decision: the farm field and the shop's folding groups and sections use the same fold animation as the skill
  panel's group headers (body slides over 0.22 s; the shop group head's gold line sweeps out when open).
- Why: not given ("add it to the farm field and shop groups too").

## 2026-12-15: Equipment card and gear slots restyled (mockup approved)
- Decision: build the approved Equipment mockup (artifact canvas "Equipment panel mockup") in the Combat panel's
  Equipment card: centred EQUIPMENT title over a ◆ rule, four stat boxes (Max hit, Speed, Accuracy, Defence) centred,
  the loadout's name as a kicker ("── LOADOUT 1 ──") in place of "Worn when you fight", then the doll. No Equip best
  button and no help text on the card. Gear slots (shared by the Gear window) are bigger (88 px), have a slight
  top-to-bottom gradient, gold corner brackets and a framed well; an empty slot shows a faded silhouette of its item
  type. No feathered edges anywhere. The Gear window gets the same slots, and its skill set chips are icons only.
- Why: the owner's comments: "makes this fancy and match the UI standard design", "remove this text" (help text),
  "make the squares larger", "remove the equip best button", "center the headers and subtext", "put faded icons in
  each of these boxes as a background indicator of the type of item for that slot", "replace 'Worn when you fight' with
  the loadout number", "no feathered edges anywhere", "add a slight gradient in the light brown box", "this box, make
  it have a fancy but simple border"; then "build it for this one too [the Gear window] but make it so the skills are
  only icons not the names".
- Rejected: feathered edges on the doll well and on the slots (tried, undone).

## 2026-12-15: Fold animation C, "gold sweep", for group headers
- Decision: node-group headers in the skill panel animate when folded or unfolded, as option C of the fold animations
  mockup (artifact canvas "Fold animations mockup"): the cards slide open or shut over 0.22 s (eased out, no bounce)
  and the header's gold rule sweeps out from the count box to full length when open, back to a short dim stub when
  closed; the chevron turns over the same 0.22 s. The mockup also lit the header's edge gold when open; that was left
  out because a gold edge already means "your current action is in this group".
- Why: not given (owner picked C: "build c").
- Rejected: A (slide and fade), B (stagger), D (node card fold), all in the same mockup.

## 2026-12-15: Shop design B, "Next up" boxes (landscape)
- Decision: the Buy items tab (was Upgrades) becomes three columns of full boxes, as in the approved mockup
  (`mockups/shop-next-up`, artifact canvas B): **Upgrades** (tools as one tier box at the top, then the skill's
  Encyclopedia, thrift, surplus), **Crew** (workers as one tier box, then the foreman), **Gear** (outfit and gloves, no
  "next"). A tier box shows the tier to buy next with its cost and Buy inside it, and under it a strip of every tier
  that checks off the owned ones. No column subtext, no speed strip (the speed breakdown is the Encyclopedia bar's
  hover). Header: "◆ SHOP ◆" on a wooden plank, icon and coins at the top left, no subtitle; tabs centred. Skill tabs:
  icons only, the selected one named. "Know-how" is renamed "{Skill} Encyclopedia" (ids unchanged, saves safe).
  Phone portrait keeps its folds (only the renames apply there). Replaces "Shop groups are open columns of compact rows".
- Why: the shop felt "too cramped". Comments on B: "make the "worker" box a multi tiered single box that just keeps
  changing when a player buys one and checks off the tier", "make the tool upgrades sit at the top and look like the
  workers layout", "call this "Woodcutting Encyclopedia" and make it for every skill", "make it so only the tab youre
  on shows the skill name, everything else is icons", "make the shop text fancy", "move the icon and gold count to the
  top left again"; then "approved, build B in the game".
- Rejected: A (upgrade tracks) and C (list + detail).

## 2026-12-15: Supplies is the shop's first section, listed by skill
- Decision: the shop gets a Supplies tab first (before Upgrades and Sell), with every skill's supplies grouped under
  that skill; the Supplies group leaves the per-skill Upgrades page.
- Why: "make "supplies" the first section in the shop and have supplies listed by skill".

## 2026-12-15: Shop groups are open columns of compact rows (landscape)
- Decision: in desktop/landscape the Upgrades tab shows its groups (Skill upgrades, Crew, Gear, Supplies) as open,
  equal-width, equal-height columns; each section is a ruled sub-head over compact rows (icon, name, effect, materials,
  then Buy / OWNED / lock), as in `mockups/shop-columns` (A, v3). Phone portrait keeps the folding groups and tiles.
  The earlier "Shop group headers fold, closed by default" now applies to portrait only.
- Why: "go with the compact rows layout and build it ... make sure portrait remains good"; the columns had to "look even".
- Rejected: B (the current tiles, two per row, inside the columns): too tall, runs past the screen.

## 2026-12-15: The censer lives in a window opened from the scene
- Decision: the censer row under the scene goes; a censer icon top right of the Devotion scene (lit: gold edge, a
  burns-left bar and count; grey when nothing burns) opens a Censer window with the lit stick, Auto-light, Put out and
  the incense list. Built from the approved mockup (`mockups/censer-window`); it must work in portrait too.
- Why: "approved, implement the censer window. make sure it works for portrait too".

## 2026-12-15: Overtime is booked from the skill panel, not the shop
- Decision: a small worker button in the bottom-left corner of the skill's work scene opens an Overtime window (time
  left, crew speed, Max and +1H), as in `mockups/overtime` (v2). Hidden while the skill has no hired worker. The
  Shop's Overtime section is removed.
- Why: "i want it to be more discreet, what about a worker icon at the bottom left of the animation bar that opens a
  window"; then "approved, build it and hide the icon with no workers. remove the overtime option from the shop".
- Rejected: a full-width Overtime strip under the foreman bar (mockup v1): too loud.

## 2026-12-15: Skill speed shown in the Know-how section, not atop the shop
- Decision: drop the speed card at the top of the shop's Upgrades tab; show the speed and its breakdown inside the
  Know-how section (Training for combat), with the speed in the section header.
- Why: not given ("dont show the speed of the skill at the top of the shop anymore, integrate it into the know-how panel").

## 2026-12-15: Animals can be bought singly in the shop
- Decision: Husbandry animals buy one at a time (Buy ×1, with ×10 beside it) instead of only in lots of 10/100.
- Why: not given ("buy singles of each animal from the store instead of multiples only").

## 2026-12-15: The card grows from the row on a profile switch
- Decision: as in the mockup, the picked row grows into the hero card (a gold frame from the row's place to the card's,
  the other rows sliding along, the card's contents fading in), replacing the in-place unfold.
- Why: "make the card grow from the row like the mockup".

## 2026-12-15: The old adventurer steps out on a profile switch
- Decision: "Step in" gets the mockup's step-out: the current adventurer steps right and fades (0.2 s) before the new
  one (and their scene) goes up and drops in.
- Why: "add the old hero stepping out too".

## 2026-12-15: Sacrifice as an Altar with Rites
- Decision: sacrifice is an Altar in Devotion: dedicate Husbandry animals for a burst of favor and a timed Rite
  (blessing at Tier III). The mockup (`mockups/altar`) was approved as is, numbers included, and implemented.
- Why: not given. Chosen from three options (produce as offerings, the Altar, Rites); the owner asked for the Altar with the Rite timer.
- Rejected: none yet. Produce as extra offerings is still open.

## 2026-12-15: Profile switch animation: "Step in"
- Decision: picking another adventurer on the title screen plays "Step in": the old scene fades out over the new one,
  which settles from a slight zoom; the new card unfolds with a gold flash; the adventurer drops in and lands with a
  squash and a puff of gold dust; the level tag pops; Continue shines once (~1.1 s).
- Why: "go with the step in animation" (chosen from the HTML mockup).
- Rejected: "Gold wipe" (a gold seam sweeping the new scene across) and "Quick fade" (a plain 0.2 s crossfade).

## 2026-12-15: Eye button on skill scenes, remembered per skill
- Decision: a small eye bottom right of a skill's node area hides the node headers and cards to show the backdrop
  scene; whether the list is hidden is saved per skill.
- Why: "move the hp and food display to the top left of the animation bar for combat. make choosing a food a popout
  box". Replaces the earlier "no nameplate for you in the scene".
- Rejected: one setting shared by every skill.

## 2026-12-15: Incense goes inside Devotion
- Decision: incense is part of Devotion: a censer that uses up sticks on its own (one per pyre burn, Auto-light) and only
  helps Devotion. The mockup (`mockups/incense`) was approved as is, effects and levels included, and implemented.
- Why: not given. Picked from a list of other kinds of devotion (libation, sacrifice, pilgrimage, temple building, ...).
- Rejected: none yet. Astrology/Divination came up too: inside Devotion or as its own skill with omens. Not decided.

## 2026-12-15: Tutorial dialog line by line; locked nodes hidden
- Decision: the tutorial dialog shows one line at a time behind a "Next" button; the objective, reward and the step's
  button come with the last line (hand-ins too). While the tutorial runs, locked node cards are hidden in every skill
  (and a group with none open), so each skill shows only what you can do now.
- Why: "make all locked nodes in woodcutting completely hidden for the tutorial" and "make each text box go one at a
  time". Applied to every skill, not just Woodcutting, so Mining and the rest match.

## 2026-12-15: Husbandry is taught in the tutorial
- Decision: a "pen" step after selling and before the farewell: buy a hen, put her in the pen, play with and groom her.
  Feeding is left out (it needs a Farming crop, which the tutorial doesn't reach). Saves from before it are remapped.
- Why: "add the Husbandry skill to the tutorial".

## 2026-12-15: Tutorial steps wait for a hand-in to Hale
- Decision: a tutorial step whose goals are met doesn't move on by itself; the player talks to Foreman Hale (tracker or dialog) and hands it in, then the next step's dialog opens.
- Why: "make steps wait until you talk to Hale, like the mockup" (the mockup's tracker said "Then talk to Hale").
- Rejected: steps finishing by themselves with the next dialog popping up.

## 2026-12-15: Husbandry breeding: a dedicated pen, more stock plus rare variants, free
- Decision: a dedicated breeding pen (2 slots for a pair of one kind). Breeding gives more stock (babies to the bank) and
  sometimes a rare variant; it costs nothing.
- Why: the owner's choice from the options offered ("dedicated breeding pen, more stock plus rare variants, free").
- Rejected: breeding in any pen; inherited traits; breeding costing feed or coins.

## 2026-12-15: Husbandry care is tending, not instant; maxed needs lock in a bonus
- Decision: picking Feed, Play or Groom switches the player's action to tending that animal's stat; it builds up slowly
  like idling any node. At 100% the stat shows a visible "max" bonus and is locked in until the next harvest.
- Why: the owner wanted care to be idled like other nodes, not an instant fill.
- Rejected: one click instantly filling the stat.

## 2026-12-15: Animal Husbandry is its own skill, with pens
- Decision: Husbandry is a separate skill (not part of Farming). Small, medium and large pens (start with small), 4 slots
  each. Animals are bought in the Shop and placed from stock. Each slot's care actions (Feed, Play, Groom) raise one need;
  the needs make the animal's happiness, and a pen's happiness is its produce multiplier (chicken: 20 feathers at 50% = 10).
  Needs drop over time; harvests are automatic every 10 minutes straight to the bank; empty slots don't count; feeding
  costs a crop.
- Why: the owner's design; "yes, yes, no, do 4 for all pens" and "yes feed costs a crop".
- Rejected: Husbandry as a window inside Farming; manual harvests; empty slots counting as 0.

## 2026-12-15: Tutorial is a starter quest; unreached systems are hidden
- Decision: build the approved tutorial mockup (`mockups/tutorial`): "First Day", 7 steps given by Foreman Hale (logs, ores, bars, shrimp, dummies, a sale, a farewell about offline progress), a tracker card in the sidebar, a ◆ QUEST ◆ tag on the card it wants, and one-time tips with a wiki link. It must be skippable. Sidebar entries the player hasn't reached are hidden, not shown locked.
- Why: not given (approved the mockup; "hide unreached systems"; "make it skippable as well").
- Rejected: showing unreached systems as locked entries; giving the tutorial to an existing quest NPC (not chosen; a new camp foreman was used).

## 2026-12-15: Shop group headers fold, closed by default
- Decision: the shop's group headers (Skill upgrades, Crew, Gear, Supplies) fold with a click and start collapsed; the open state is remembered per group.
- Why: "move the hp and food display to the top left of the animation bar for combat. make choosing a food a popout
  box". Replaces the earlier "no nameplate for you in the scene".
- Rejected: none.

## 2026-12-15: Keep a decisions log
- Decision: record every owner decision in `DECISIONS.md` with its reasoning.
- Why: so the reasoning behind the game's direction is kept, not lost in chat history.

## 2026-12-15: Keep a changelog
- Decision: keep `CHANGELOG.md`, updated with every change.
- Why: one place to see what changed, without reading git history.
