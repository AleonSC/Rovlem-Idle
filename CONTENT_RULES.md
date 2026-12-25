# Content rules

Every new item, skill, node, monster, pet or upgrade must plug into **every** system: shop, bank, wiki, hover
cards, completion log, statistics, achievements, pets, queue, offline progress, saves, art, scenes and sound.

All content is defined in `Assets/Scripts/Core/Content/ContentDb*.cs` (`ContentDb.cs` runs the parts in order; `.Items`, `.Skills`, `.Combat`, `.Shop`, `.Quests` hold them). Most systems pick it up from there
automatically. The rules below cover what they can't.

**Enforced:** `Tools/CoreTests/run.sh` fails if a rule is broken. The checks live in three places (`ContentArt`, `ContentWiredIn` and `ShippedIds` are in `Tools/CoreTests/Tests.Content.cs`):
- `GameContent.Validate()`: the data rules.
- `ContentArt`: the sprites and animations.
- `ContentWiredIn`: sounds, wiki, hover cards, playability and saves.
- `ContentArt` also checks each talent effect's icon.
- `ShippedIds`: no id in `Tools/CoreTests/shipped_ids.txt` may disappear, and new ids must be added to it.

A failure says what is missing and where to add it. Don't add exceptions to these checks to make new content
pass. Finish the content instead.

## All content
- [ ] Ids are `lower_snake_case` and unique within their kind. Node ids are unique across **all** skills,
      because the wiki, queue and stats look nodes up by id alone.
- [ ] Has a player-facing name.
- [ ] Items, nodes and monsters: a one-line description in `Content/Descriptions.cs` (≤ 90 chars, flavour, no
      numbers or mechanics; shown in italics on the hover card). Recipe nodes may skip it: they borrow their first
      output's line. Pets use the `flavour` argument of `ContentDb.Pet`. `Validate()` checks.
- [ ] Has a sprite, drawn in `Tools/ArtGen/art/` (listed in `SUBJECTS` in `art/subjects.py`, file name = id). Run
      `python3 Tools/ArtGen/artgen.py build` and send the contact sheet to the owner.
- [ ] Item and gear icons follow "Item and gear icons" below.
- [ ] Never rename or remove an id that has shipped. Saves store ids. If you must, add a save migration
      (`SaveSerializer`) and remove its line from `Tools/CoreTests/shipped_ids.txt`.
- [ ] Record new ids: run `Tools/CoreTests/run.sh --update-shipped` and commit `shipped_ids.txt`.

## Item
- [ ] `ContentDb.Item(...)`: id, name, category, `SellValue > 0` (only `Currency` may be 0).
- [ ] `Food` ⇔ `Heal > 0` (food, auto-eaten in combat) or `Stature > 0` (tea, auto-drunk while thieving), never
      both (`Validate()` checks). A new tea goes in `ContentDb.Teas` (Cooking brews it as `brew_<id>`) and in `TEAS`
      in `Tools/ArtGen/art/foraging.py`; its icon goes in `DRINKS` in `art/item_icons/food.py` (a cup, mug or round flask).
- [ ] A Cooking meal (the "Meals" group) sells for about 3x its ingredients' sell values, at least 2.5x
      (`CookingMealsProfit` test; `LEMROV_MEAL_PRICES=1 Tools/CoreTests/run.sh` prints each).
- [ ] **Something gives it:** a node output or a monster drop. Otherwise the completion log can't be finished.
- [ ] **A chapter in the completion log:** food, gear, materials and the like sort themselves (`LogChapters.Of`); one it can't place
      (mostly `Misc` items) gets a row in `LogChapters.Placed` (`ContentWiredIn` test checks).
- [ ] Sprite: `Items/<id>`.
- [ ] Gear with an effect (`EquipStats.Effect`): a cape, boots or gloves with no stats, for any style, one `GearEffect` each, its value within
      `GearEffects.Cap` (`Validate()` checks). Made in bulk from a catch: a row in `HunterGear` (`ContentDb.Hunter.cs`), its id in `HUNTING_GEAR`
      (`Tools/ArtGen/art/craft_bench.py`), its icon in `art/item_icons/cloth.py`, and how it looks on you in `CAPE`/`BOOTS` (`art/worn/extras.py`) or
      `GLOVES` (`art/worn/looks.py`). A new effect needs its words in `GearEffects.Describe`, its place in `CombatFormulas` (so the forecasts count it) and a
      line in the `GearEffectsInFights` test.
- [ ] Armour of a tier (plate, leather, robes) is five pieces: head, body, legs, gloves (plate: gauntlets) and boots, its defence split by `ContentDb.SetDef` (3, 8, 5, 2, 2). Gloves and
      boots take 1 bar, hide or fabric and have defence alone: **defence or an effect, never both**. The ids are `<set>_gloves` (`_gauntlets`) and `<set>_boots`; how they look on you is in
      `BOOTS` and `GLOVES` of `art/worn/plate.py`, `leather.py` or `robes.py`, the icons in `art/item_icons/gloves_boots.py`. The `SetsHaveGlovesAndBoots` test checks every set. A piece
      that comes alone (a rare drop) goes by the same split, or it outdoes the set.
- [ ] A set with a bonus (`ArmourSet`, `GameContent.ArmourSetList`): a helmet, body and legs of one style, level and tier, `EquipStats.Set` on each, and one
      `GearEffect` for wearing all three, within `GearEffects.Cap` (`Validate()` checks). Its stats are those of the armour worn at that level: the bonus is the extra.
      A Hunter's set is a row in `HunterSets` (`ContentDb.Hunter.cs`), its ids in `HUNTING_SETS` (`art/craft_bench.py`), and its worn rows and cuffs in
      `art/worn/hunting.py`; icons in `art/item_icons/` (`cloth.py`, `plate.py`). A line in the `ArmourSetsInFights` test.
- [ ] `Equipment` ⇔ wearable: give it stats with `ContentDb.Wear(item, slot, accuracy, strength, defence, skill, level, tier)`
      (at least one bonus). Pocket items use `EquipSlot.Pocket` (never `Pocket2`; they fit either pocket). A weapon's `skill` is its combat style (`SkillIds.Melee`, `Ranged` or `Magic`) and it
      needs accuracy or strength. Jewellery passes `null`. Armour needs defence and passes the style it is made
      for (plate `Melee`, leather `Ranged`, robes `Magic`; `Gear.Counts`: its accuracy and max hit only count with
      that style, its defence always) or `null` for any style (shields, rare drops). Style armour of one tier gets the
      same accuracy/max hit for every style (`ContentDb.ArmourAcc`/`ArmourStr`); only defence differs (plate > leather
      > robes). Any style's level wears armour. A new smithed piece or metal goes in
      `ContentDb.SmithedGear`, and the same list in `GEAR` in `Tools/ArtGen/anim.py` (its anvil clips).
- [ ] Anything worn on the weapon, head, body, legs, shield, cape or boots slot is drawn on you: its pixels in the matching module of
      `Tools/ArtGen/art/worn/` (`plate`, `leather`, `robes`, `held`, `extras`, `practice`), found by `looks.LOOKS`. **Every tier has its own shape**, not only its own colour. Gloves and
      bodies also give your hands (`looks.GLOVES`: hand and rim colour). Only the skin may use the skin's exact shades
      (`looks.check()`). Its icon is drawn apart, in `art/item_icons/` (`weapons`, `plate`, `cloth`), with the shape and colours it has on you. The `WornGearArt` test checks `Anim/gear_<id>`
      and `Anim/glove_<id>`.
- [ ] Gear that only goes in one skill's set (an outfit, gloves, stealth gear) also shows while you work: `at_work.items(skill)` lists
      it, and `python3 anim.py workgear` draws it into `Art/WorkGear/<id>/`. Same test.
- [ ] Armour (a helmet, body, legs, gloves or boots piece with defence) has an armour tier (gloves and boots don't count towards yours): the last argument of `Wear(...)`, 1 to 10
      (`ArmourTiers.cs`; `Validate` checks, and that nothing else has one). It's set on the item, not worked out from
      its level, so a drop or a quest reward can give any tier. Guideline: the tier of the plate worn at about its
      level (one every 10 levels: tier 1 at 1, 2 at 10, 3 at 20 ... 10 at 90), so a tier never skips progression.
      The one exception is training armour (`ContentDb.Training.cs`): shop-only (`ShopPrice` > 0), level 1, no tier,
      bonuses under tier 1's (the `TrainingSupplies` test checks).
- [ ] **Basic gear comes from skilling, and combat only adds to it** (owner's rule, 2026-12-25): a basic set's material is gathered by a skill around the level the set is worn
      at, and a monster around that level drops it too, slower (a fibre on the monster drop curve below, a hide at a quarter to a half of the skill's rate). Never a material only monsters give:
      a drop only one monster has is for gear with effects.
- [ ] A leather tier goes in `ContentDb.LeatherTiers` (its hide is added with it; give it a Hunter beast and a monster, and add them to the
      `LeatherTiersAndHides` test), a robe
      tier in `ContentDb.RobeTiers` (its fabric is added with it, and `Fibre` is what Crafting weaves it from; give the fibre a node and a monster, and add them to the
      `RobeTiersAndFabrics` test; robes take no glyphs, and share the Crafting level and XP of the leather of their tier). Add the tier to `LEATHER`/`ROBES` in
      `Tools/ArtGen/art/style_armour.py`; `CRAFT_NODES` in `anim.py` picks them up. Their icons: leather in `art/item_icons/cloth.py`, its hide in `materials.py`, a robe and its fabric (folded cloth: `square`) in `robes.py`, its fibre in `farm.py` or `materials.py`.
- [ ] A basic bow or staff is a row in `ContentDb.WoodWeapons` (one of each per wood, a wood every ten levels; its log needs a tree around that level and a monster that drops
      some of it on the monster drop curve, and a row in the `WoodWeaponTiers` test). Its art: the wood in `BOW_WOODS` (`Tools/ArtGen/anim.py`; it feeds `CRAFT_NODES` and the scenes), colours in `WEAPON_WOOD`
      (`art/crafting.py`; a totem wood is in `TOTEM_WOOD`), its stone in `STAFF_GEMS` (`art/ranged_magic.py`), icons in `BOWS`, `STAVES` and `LOGS` (`art/item_icons/weapons.py`,
      `materials.py`), held shapes in `BOW` and `STAFF` (`art/worn/held.py`): an outline no other tier has. A bow is two recipes: Crafting carves `unstrung_<bow>` and Fletching strings it (`fletch_<bow>`, in `SCENE_NODES["fletching"]`).
      A staff is two recipes too: Crafting carves `blank_<staff>`, and Inscription writes
      its glyphs (`inscribe_<staff>`: add its wood, glyph and level to `ContentDb.StaffInscriptions`, and its id to
      `SCENE_NODES["inscription"]`).
- [ ] A bow or staff that sometimes uses no ammo has `EquipStats.FreeAmmo` (at most 50%; `Validate()` checks): keep its stats level with the
      others worn at its level. Horn ones are rows in `ContentDb.HornWeapons` and `HORNS` (`art/ranged_magic.py`).
- [ ] A tier 0 weapon (`EquipStats.NoAmmo`: never uses arrows or glyphs, gets no ammo bonus) is a `Unique` level 1
      weapon, a monster drop, never crafted (`Validate()` and the `TierZeroWeapons` test check). `GameContent.IsMaterial`
      keeps it from Sell all.
- [ ] A totem (`ItemDef.Totem`: kind, `XpBonus`, `Charges`, `Gem`) is a `Misc` item, not food or gear (its stack is worn in a gear pocket). Add it in
      `ContentDb.CraftingRecipes` (a new wood is a row in `logs` with its gem: one skilling and one bone totem, ids from `Totems.ItemId`), the wood in
      `Totems.Woods`, `TOTEM_WOOD` and `TOTEM_GEM` (`art/crafting.py`) and `TOTEM_LOGS` (`anim.py`), and its beast in `BEASTS` (`art/item_icons/finds.py`). Better wood beats the one before. The `TotemWoodRules` test checks.
- [ ] A potion (`ItemDef.Potion`: kind, effect, `Value`, `Doses`) is a `Misc` item with an effect of its kind (combat
      effects for combat potions; `Potions.IsCombat`). Add it as a row in `PotionRows` (`ContentDb.Herblore.cs`: its
      recipe, value and group follow), a description in `Descriptions`, and its colour and flask shape in `POTIONS`
      (`art/herblore.py`: "round" for combat, "tall" for skilling); its icon in `POTIONS` in `art/item_icons/potions.py`, a `flask` or `bottle` to match with
      what it is brewed from as the stopper. For its scene, add it to a place in `BREWED` (`art/brew_strip.py`) and its herbs and what rises
      off it to `BREWS` (`art/brew_poses.py`). `Validate()` and the `HerbloreBrewing` test check (it must sell above its vial and inputs).
- [ ] A philter (a `PotionEffect` from `Carry` on; `PotionDef.Philter`) bends a rule, never adds a plain boost. Add it as a row in `PhilterRows`
      (`ContentDb.Arcana.cs`: a finished potion of its kind, then glyphs; doses, time, XP and price follow), its words in `Potions.Effect`, a
      description, its icon in `PHILTERS` (`art/item_icons/potions.py`) and its recipe in `RECIPES` (`art/arcana.py`), and rows in `SPELLS` and `COUNT`
      (`art/arcana_poses.py`; the rest of its scene follows). It must work the same offline, and hired workers use no doses. `Validate()` and
      the `PhilterContent` test check.
- [ ] A well (an Arcana spell, `NodeDef.Well`) is a row in `WellRows` (`ContentDb.Arcana.cs`): glyph inputs, no
      outputs, its own store id and name, a real skill other than Arcana to serve (plot wells serve Farming, survey wells
      Cartography), bonus up to 50%, and a cap of at least 50 casts. Add its sprite in `SPELLS` (`art/arcana.py`) and a
      description. Its work scene needs a place in `PLACES` and `SPELLS` (`art/arcana_strip.py`), and in `art/arcana_poses.py` a row in
      `SPELLS` and the job's five stages in `TARGET` (an alchemy recipe: a row in `ALCHEMY` (`art/arcana.py`), `SPELLS` and `COUNT`). `Validate()` and the `ArcanaContent` test check.
- [ ] A shop supply (`ItemDef.ShopPrice` > 0) names the skill whose shop page sells it (`ShopSkill`) and costs more
      than it sells for. Its shop card says what it is for: `Supplies.Describe` covers food, animals, arrows, glyphs, compost
      and recipe ingredients; anything else needs a line there (`Validate` checks). It counts as obtainable (`Completion`), and
      gloves with `GlovePerk.Spare` can give it back.
- [ ] A skilling outfit (`ItemDef.Outfit`: skill, `XpBonus`, `Cost`) goes in `ContentDb.SkillingOutfits` (one per
      gathering/processing skill, id `outfit_<skill>`). It's gear with no combat bonus whose `EquipStats.Covers` are head,
      body and legs (`Validate` checks); the shop is its source. Colours: a row in `OUTFITS` in `Tools/ArtGen/art/outfits.py`; icon: a tunic or robe with what marks the trade, in `CLOTHES` in `art/shop_goods.py`; worn: its hat and tunic in `art/worn/extras.py`.
- [ ] Skill gloves (`ItemDef.Glove`: skill, `GlovePerk`, `Value`, `Cost`) go in `ContentDb.SkillGloves` (one pair per
      gathering/processing skill, id `gloves_<skill>`), sold in the skill's shop page at level 99 (`Gloves.Level`). Gear in
      the gloves slot with no combat bonus; **every pair has its own perk** (`Validate` checks). A new perk is a new
      `GlovePerk`, its rule where the skill's actions run (`SkillAction`, `Game.ActionSeconds`/`KeepChance`/`DoubleChance`),
      its text in `Gloves.Describe`, and a check in the `SkillGlovesRules` test. Sprite: a row in `SKILL_GLOVES` in `art/farming.py` (the mitt is `mitt` in `art/shop_goods.py`).
- [ ] Skilling jewellery (`ItemDef.Jewel`: skills, `JewelKind`, `Value`) comes from `ContentDb.JewelGems`: each gem helps a
      group of skills and gets a silver and a gold band (ring slot, speed) and pendant (amulet slot, XP), crafted from that
      metal's bar and the gem. Gear with no combat bonus, worn in any gear set (`Validate` checks). A new gathering or
      processing skill must join exactly one gem's group (`SkillingJewellery` test). Sprites come from `JEWEL_GEMS`
      (`Tools/ArtGen/art/crafting.py`), with `band` and `pendant` in `art/item_icons/jewels.py`.
- [ ] Stealth gear (`ItemDef.Stealth`) is a row in `ContentDb.StealthItems`: Unique `Equipment` with no combat bonus, a
      slot that fits its design (pocket items `Pocket`), `EquipStats.SkillId` = thieving and the level of the Thieving
      job that drops it. Keep at least one piece per gear slot and the rows in stealth order (`Validate` and the
      `StealthItems` test check). It only goes in the Thieving gear set, so it needs no fight look. Sprite: a draw
      function in `REST` in `Tools/ArtGen/art/item_icons/cloth.py` (what you put on), else in `art/item_icons/jewels.py` (rings, amulets) or `finds.py`.
- [ ] Something opened from the bank (bird nest): give it `Contents` (a loot table) instead of a skill node. It's a
      `Misc` item; the bank shows Search buttons and the wiki, completion log and `IsMaterial` pick it up (`Validate`
      checks the drops).
- [ ] A gem is a row in `ContentDb.Gems` (item, its Mining rock and its ring all come from it) and in `GEMS` in
      `Tools/ArtGen/art/crafting.py` (its rock; `anim.py` picks up the rock clips and ring recipe), its icon in `art/item_icons/materials.py` and its cut in `CUTS` and `GEMS` in `jewels.py`. Keep the
      rows in level and value order (`GemRules` test checks).
- [ ] A wish orb (the seven collectables, any action, very rare) is a `Misc` item with `Unique = true`, in
      `GameContent.WishOrbList` (`Validate()` checks: exactly seven, and only they are `Unique`). `Game.GainItem` caps a
      `Unique` item at one; `Game.RollWishOrb` gives one you don't hold. Sprite: `orb(stars)` in `art/item_icons/magic.py`.
- Automatic: bank, shop sell list, wiki page, hover card, completion log, statistics, offline report, saves.

- [ ] A hidden node (`NodeDef.HiddenTile`, set in `ContentDb.CartographyLinks` with `Hide`, or `HideAt` past Homeland) is in another skill than
      Cartography, on a land tile of its own with no point of interest (`Validate`). Nothing may name it before it's found: its
      item texts, how-tos, quests and CHANGELOG.md (the game shows it) don't mention it, and a new screen that lists nodes skips what `Cartography.Known` says
      isn't known (`CartographyHidden` test checks the wiki and the log).
- [ ] A node that gets faster while you stay (`NodeDef.Settles`) is a plain gathering node with no inputs. A theft nobody guards
      (`TheftDef.Unguarded`) has no perception, hits or stun, drops no stealth gear, and pays well under a guarded one of its
      level. `Validate` checks all but the pay.
- [ ] A supply a node uses up for an extra roll (`NodeDef.Supply`, like Sailing's sea charts) is an item made somewhere,
      on a node with no inputs (`Validate`). Only Cartography's Map table may give a gathering skill recipes with inputs.
- [ ] A Farming crop another skill also makes (mint: Foraging) stays under 75% of that skill's rate with all of its tier's
      plots growing it. The `FarmingSideRates` test checks.
- [ ] Something opened from the bank (`Contents`: treasure maps, bird nests): its contents count at the rate of the node
      that makes it, and another skill's material in them stays under 75% of that skill's rate (`ContainerSideRates`).
- [ ] A gathering node's drop of another skill's material (Woodcutting's bird nests, a sapphire on a fishing spot) stays
      under 75% of that skill's rate at the node's level, and at 50-75% if it is the node's main output (Foraging's
      silverbark). The `GatheringSideRates` test checks.
- [ ] Another skill's material dropped by Sailing or Thieving (fish, logs, ore, gems, bird nests...) comes in
      at 50-75% of the per-hour rate of that skill's best node open at the same level (every node of the skill that
      drops it counts: Mining's Starsteel Rock for sapphires). Aim at ~62%; a random pool counts as one material. Sailing's
      cargo is `Drop.AsCargo` (a sea chart doesn't roll it again). Thieving pays the value a change takes away (or
      adds) back in its coins. Coins, seeds, bars, cooked food and crafted goods are free of it, and gems only keep the
      under-75% cap (their rocks give one every swing; elsewhere they stay rare finds). **No side-rate rule at all, from
      any skill or monster, on bones, feathers (no one true source) and hides (monsters keep theirs, whatever skill gives
      them too): owner's call, `NoSideRule` in the tests.** Rates are the normal ones: what an open Star Philter adds may go
      over (owner's call), and so may the Straw Dummy's Basic Bark (owner's call). The
      `SideSourceRates` test checks (`LEMROV_SIDE_RATES=1 Tools/CoreTests/run.sh` prints every rate).

- [ ] A Husbandry animal gets a row in `ContentDb.MeatRows` (Cooking's `butcher_<animal>` at its Husbandry level, its
      raw meat and the dish cooked from it, healing between the dishes around its level; `Validate()` checks every plain
      animal has one). Sprites: its meat and dish in `MEATS` or `BOWLS`, the dish listed in `MEAT_DISHES` (`Tools/ArtGen/art/item_icons/food.py`); the
      butcher card shows the animal (`subjects.py`).
- [ ] A Husbandry animal gets an Altar dedication in `ContentDb.AltarDedications` (favor and Rite hours, growing with its
      price; `Validate()` checks every animal has one and only animals do).

## Item and gear icons
The owner's standard for every item and gear icon (items, gear, tools, the shop's goods and crew): shaded, but read at a glance.
Kit: `Tools/ArtGen/art/plain.py`; examples to match: `art/shop_goods.py`, `art/item_icons/`. Every item has it since 2026-12-24.
- [ ] One clear object that fills the 32 x 32 frame. Tell it by its outline alone, at 32 px on a dark card.
- [ ] Big shapes, three flat tones a colour (`plain` does this), a dark outline. No texture, no small detail that has to be seen (under 2 px).
- [ ] One accent colour at most besides the object's own: a red band, a gold collar, a badge.
- [ ] A thing you could pick up. No plus signs, arrows, stars or sparks floating over it.
- [ ] Cooked food: the raw one browned, with the grill's bars on it. No plate behind it; a stew or pie has its bowl or dish.
- [ ] Tool tiers share the object and change its material (`METAL`), so a line of upgrades reads as one thing. Weapons and armour are the other
      way round: every tier has a shape of its own, the one you see worn (see Item).
- [ ] Long tools lean to the right, head at the top (a pen, nib down); everything else stands on the bottom of the frame.
- [ ] Skilling outfits: a tunic or robe with sleeves out, no hat or legs, and one or two things that mark the trade (apron, hood, satchel).
- [ ] An armour set's gloves have fingers and its boots come as a pair (`item_icons/gloves_boots.py`), in the set's own shape and colours.
- [ ] Skill gloves: one mitt in the trade's colour, a gold cuff, a round badge. (Thieving's fingerguards are a tool, so they have fingers.)

## Skill (gathering or processing)
- [ ] `ContentDb.Skill(c, id, name, kind, color, ink, verb, phrase, sound)`:
  - `color`: `"#rrggbb"`. Used for badges, bars and card edges.
  - `ink`: the same hue, darker, for paper (the graph and XP bars in Statistics' book). At least 3:1 against the page: the
    "Skill inks" test checks it.
  - `verb`: the work-scene clip verb. Must also be added to `SKILL_VERB` in `Tools/ArtGen/anim.py`.
  - `phrase`: the scene caption prefix, as in "Click to *chop the* Oak Tree".
  - `sound`: the effect played on each action. Add it to `SFX` in `Tools/SoundGen/soundgen.py`.
  - Set `Depletes = true` if its targets get used up and come back (trees, rocks).
  - In `ContentDb.SkillAbout.cs`, set `About` (a sentence or two on what the skill is, in broad strokes: no numbers,
    no controls like "click", no exact rules), `Flavor` (one more line, shown dimmer) and `Feed(skill, "what")` for
    each skill its goods go to. Shown in the skill's About window; the `SkillFeedsAreReal` test checks every link.
  - Set `HowTo` on the skill: its rules in detail (sources, controls, numbers are fine). The wiki skill page shows it.
- [ ] Defined **before** `Achievements.AddDefaults(c)`, so it gets level and action achievements.
- [ ] At least one node, and at least one node at level 1.
- [ ] One pet: `ContentDb.Pet(...)` plus a sprite at `Pets/pet_<skill>`.
- [ ] A skilling outfit and a pair of level 99 skill gloves with a perk no other skill has (see Item).
- [ ] A mastery outfit (the level 99 look): a `Mastery(...)` line in `CharacterLooks.Outfits`, its pixels in `OUTFITS`
      (and its tool in `TOOLS`) in `Tools/ArtGen/art/mastery_art.py`, same order, gold trim as the 99 mark, and
      its neck and hem rows in `CUTS` in `art/mix_parts.py` (its parts are worn alone too).
      `Validate()` checks every skill has one, a core test its sprites. Combat skills and Questing need one too.
- [ ] Shop: `ContentDb.Upgrades(c, skill, toolName, workerName)`. That adds tool tiers (each with a `Material`),
      know-how and workers, and for processing skills Thrift and Surplus (`Validate` checks). Add the tool to `TOOLS` in
      `Tools/ArtGen/art/shop_goods.py` (its icons are `Upgrades/<upgradeId>`). A skill whose tool is worn instead (Cartography's spyglass) passes a null toolName
      and gets held tools (`ItemDef.HeldTool`, one per metal, `EquipStats` weapon slot with SkillId = the skill;
      `Validate` checks each tier is faster), sprites at `Items/<id>`. A gathering skill with recipes may have Thrift
      and Surplus too (both or neither; they only help recipes).
- [ ] Skill icon: `Skills/<id>`.
- [ ] Skill backdrop: a scene in `BACKDROPS` (`Tools/ArtGen/art/backdrops.py`; draw it in `backdrop_gathering.py` or
      `backdrop_workshops.py`) that makes `Backdrops/<id>`, shown behind the skill's node list. Keep it dark (it is
      brightened) and its props in the middle and bottom (the sides crop on narrow screens). Plus a simple tall
      portrait scene in `SCENES` (`art/backdrop_portrait.py`, 144x256: gradient, two or three silhouettes, one motif low
      in the frame) that makes `BackdropsPortrait/<id>`, shown instead while the game is upright (a core test checks).
- [ ] Work scene (`anim.py`):
  - `BACKGROUNDS[skill]` gives `Anim/bg_<skill>`.
  - `SCENE_NODES[skill]` lists its nodes.
  - A pose for the verb in `VERB_POSES` and `VERB_IDLE`.
  - Worker clips: `<who>_<verb>[_idle][_<material>]` for the player and every worker (worker2-worker5).
  - A node whose scene differs from its skill's can set `NodeDef.SceneVerb` (Sailing's Skipper voyages: "steer");
    add it to `NODE_VERBS` in `anim.py`, which builds its worker clips too (the `ContentArt` test checks).
    A Captain voyage ("ship") needs a row in `NODE_BACKGROUNDS` in `anim.py` instead.
  - A Sailing node's work scene: its sea, deck or quay in `SEAS`, `far()` and `on()` (`art/sail_strip.py`; `QUAYS` or `DECKS` for a job
    ashore or on someone's deck). Then in `art/sail_poses.py`: a voyage's colours in `SKIFFS` or `SHIPS` (its cargo from `VOYAGES` in
    `anim.py`), or a job in `JOBS` with its width, `HOLD` (the worker), `WORK` (what stays put) and `PUFF` (the `ContentArt` test checks).
  - A Sailing node: its vessel and a scene of its own in `SailingBackdrop.Voyages` (the scene: `back_<id>`, `front_<id>` and a row in
    `P` in `art/sail_places.py`; a new vessel: `KINDS` in `art/sail_vessels.py` and `voyage.py`; the `ContentArt` test checks), and a node with its own bar (`NODE_BACKGROUNDS`) a `Sea` spec in `DayLight.Seas` listing its sky
    bands and water colours (the build checks the sky).
- [ ] Sound: `Audio/Sfx/<sound>.wav`. Run `python3 Tools/SoundGen/soundgen.py`.
- [ ] Scene particles: what flies off on each hit, a row in `Kits` in `Game/UI/Scenes/SceneParticles.cs`
  (chips, sparks, splashes...; colours are `pt-*` classes in `skills.uss`). Without one the skill gets a small dust puff.
- Automatic: sidebar, skill panel, queue, offline, statistics table, wiki, toasts, total level.
- Needs new code only if it works differently from gather/process. Put the rule in Core, behind a flag on
  `NodeDef` like `Theft`, and add tests.

## Ranks (every trade's career: Apprentice, Practitioner, Master)
Every gathering and processing skill is a career (`Core/Skills/Ranks.cs`): **Apprentice** (learn: levels 1-39),
**Practitioner** (do: level 40 + 5,000 coins), **Master** (direct: level 60 + 25K; hires workers and the
foreman). The Shop sells them in the skill's drawer; nothing you make or carry is ever part of a rank (owner, 2026-12-25). Combat skills have none. A skill that isn't a trade can pass its own three names (`names`, e.g. Thieving's
Cutpurse, Thief, Gang Boss); they must differ. Write text with `rank.Name`, never the default names.
- [ ] A new skill calls `ContentDb.Career(c, skill, thingId, thing, learn, do, direct[, masterThingId, masterThing, names])`
      in `Careers(...)`. The thing is what the Shop calls the Practitioner rank: a tool or place of the trade ("mine_cart", "Mine Cart").
      It is **not** an item (`Validate()` checks): only a picture, a name and a line in `Descriptions.cs` under its id.
- [ ] A new node of level 40+ gets `Rank = 1` automatically when added before `Careers(...)`; a node added later
      must set it. Give a node a higher rank (`Rank = 2`, Group = rank name) only for a master's work (Sailing).
- [ ] Workers and the foreman need the Master rank (`Ranks.HireLock`); check a node with `Game.NodeLockReason` /
      `Ranks.NodeLock`, never `LevelRequired` alone.
- [ ] Add the thing's icon (`art/item_icons/places.py`).
- Automatic: its place in the Shop, the Ranks popup (`RankBar`), node locks, shop locks, wiki (skill, node and upgrade
  pages), toast, saves (`"ranks"`; saves before v9 are seeded: level 20+ → Practitioner, any worker
  or foreman → Master).

## Combat skill
- [ ] `ContentDb.Skill(c, id, name, SkillKind.Combat, color, ink)` with `About`, `Flavor` and `HowTo` set (see above). No nodes, verb or sound.
- [ ] One pet and a skill icon. Hook it into the combat formulas in `CombatAction` and add tests.
- [ ] A new **combat style** (like Archery or Sorcery): add its id to `CombatStyle.Skills` with an attack speed and
      damage multiplier, a level 1 weapon, and a skill tree in `ContentDb.SkillTrees` (`Validate` checks both). Add a
      row check in `Tools/Balance` (Styles table) so its damage per second stays near the others.

## Talent (skill tree box)
- [ ] `ContentDb.SkillTrees`: `T(id, name, effect, valuePerRank)` inside a style's (or Hitpoints') `Tree(...)`. Only
      skills in `Talents.HasTree` may have one; Hitpoints' Survival tree is always on, its rules in `PlayerHealth`. Three per column, top
      to bottom; each needs 3 ranks in the one above (`Validate` checks the layout). The id gets the skill's prefix (`melee_might`).
      A side node: `SideNode(c, skillId, beside, side, T(...))` after the tree; it hangs left (-1) or right (1) of the talent `beside` and needs 3 ranks in it.
      Put it where `SkillTreeView.Sockets` has an empty socket.
- [ ] `Value > 0`, `MaxRank ≥ 1`; one talent per box; a maxed tree gives at most 50% attack speed, crits and
      double loot, and saves at most `GameRules.MaxFreeAmmo` of the ammo; a tree has at least as many ranks as a level 99 player has points.
- [ ] Icon: one per `TalentEffect`, `Talents/<effect in lower case>` (`talent_*` in `art/ranged_magic.py`, listed in `art/subjects.py`). A new effect also needs its
      rule in `CombatFormulas` / `CombatAction`, its text in `Talents.Describe`, and a test.
- Automatic: skill tree popup, wiki skill page, saves.

## Ability (combat style rotation attack)
- [ ] `ContentDb.MeleeAbilities` / `RangedAbilities` / `MagicAbilities`: `Ab(...)`. The id gets the style's prefix
      (`melee_rend`); unlock proficiency 1-99, `Cooldown > 0`, `Power > 0`; Bleed, Battle Cry and Mark need a
      `Duration`; Haste's `Power` is under 1 (`Validate` checks).
- [ ] Archery and Sorcery: set `Ammo` (arrows or casts it uses; 0 = none). Melee uses none (`Validate` checks).
- [ ] Icon: `Abilities/<id>` (a draw function in `art/ranged_magic.py`, listed in `ABILITY_ICONS`; `ContentArt` checks).
- [ ] A new `AbilityKind` needs its rule in `CombatAction.PlayerAttack`, its estimate in `Abilities.DamageBonus` /
      `SkipShare` (so kill times stay honest) and a test in `Tests.Abilities.cs`.
- Automatic: the style page's Abilities card, the rotation on the Combat panel, the proficiency popup, saves.

## Node (tree, rock, recipe, pickpocket target)
- [ ] Use the helpers: `Node(...)` (gathering), `Recipe(...)` (processing, needs inputs) or `Mark(...)`
      (thieving).
- [ ] `LevelRequired` is 1–99, `ActionSeconds > 0`, `Xp > 0`, and there is at least one output.
- [ ] Gathering nodes take no inputs. Processing nodes need at least one input, and every input item must have
      a source.
- [ ] A recipe that takes any one of several materials (Inscription's bark) lists them in `NodeDef.Materials`
      (item + `Yield`, worst first) and puts the first one in `Inputs[0]`. Read inputs through `Game.Inputs(node)` /
      `Game.HasInputs(node)`, never `node.Inputs`, wherever the picked material matters (checked by `Validate()`).
- [ ] Drops: `0 < Chance ≤ 1` and `1 ≤ Min ≤ Max`.
- [ ] Gathering nodes (Woodcutting, Mining, Fishing, Foraging): write drops and the raw item's `SellValue` at ×1 (one
      log, one ore). `ContentDb.GatherYields` multiplies guaranteed drops by `GameRules.GatherYield(level)` and
      `GatherPrices` divides the price to match (README "Gathering yield"; ×1 for now). Don't pre-scale them by hand. Recipes keep
      their real input counts. A recipe that uses gathered materials gets its time and XP set by `ContentDb.RecipePace`
      (README "Recipe pace"): write its XP for the time you write, and the pass keeps XP per hour.
      A Smithing recipe made only from bars gets both from `ContentDb.ForgePace` (from its bars): write 0, 0.
      A Cooking dish gets both from its level (`ContentDb.KitchenPace`): the XP you write isn't used.
      Smelting recipes are not paced: write a time on the 3-6s tier curve and XP for that tier's XP per hour.
- [ ] Levels line up (`LevelsLineUp` test): a recipe opens at most 9 levels before its ingredients can all be had, and gear is made at most 12 levels
      after it can be worn, or 5 after its ingredients where those come later.
- [ ] XP pace: every skill takes 250 to 500 hours to 99, materials gathered and made by the player (`HoursToNinetyNine` test;
      `LEMROV_XP_HOURS=1 Tools/CoreTests/run.sh` prints each). Skills whose goods players use a lot belong near 500. A node that
      becomes its skill's best XP moves this: lower its XP before touching the rest. Combat's is one number,
      `CombatFormulas.StyleXpPerDamage`; a new top monster, weapon or set can make a style quicker than 250.
- [ ] `Group` (required, `Validate` checks): the folding header the skill panel files the node under. Smithing groups
      by metal ("Bronze": the bar and everything made from it). Mining: a gem rock goes under "Gem Rocks", every other
      rock under "Core Ores". Woodcutting, Foraging, Cartography and Cooking list theirs in `ContentDb.NodeGroups`
     : add a new node of those skills
      there. The panel orders headers by their first node and lists each group by level.
- [ ] Drop rarity comes from `Chance` (`Rarity.Of`): Always 100%, Common ≥ 25%, Uncommon ≥ 5%, Rare ≥ 1%,
      Very rare below. Pick chances by the tier you want; the skill panel and wiki show it.
- [ ] Fletching recipe: its work scene is drawn from its colours: a bow's wood in `BOWS` (`Tools/ArtGen/art/fletch_bench.py`; the totem and weapon woods are there already),
      an arrow's row in `ARROWS`. The group "Arrows" is whittled, any other strung (`ContentDb.FletchScenes`; a core test checks the art is there).
- [ ] Crafting recipe: its work scene is made from the item's sprite. If it isn't carved from wood, name its kind of bench work in
      both `ContentDb.CraftVerb` and `kind()` (`Tools/ArtGen/art/craft_bench.py`; a core test checks the art is there).
- [ ] Smithing recipe: its id starts with `smelt_` or `smith_`, and its work scene is made from the item's sprite. If the id doesn't name its metal,
      add it to `raw()` (`Tools/ArtGen/art/forge_bench.py`), the bar it starts as; if its sprite has a painted shadow, add it to `SHADOWED` there.
- [ ] Cooking recipe: its work scene is made from the items' sprites. If it isn't fried in a pan, name its station in both
      `ContentDb.CookVerb` and `recipe()` (`Tools/ArtGen/art/cook_station.py`); a pan dish that isn't made from `raw_<dish>` goes in `RAW` there, a pot dish's colour in `SOUP` (`art/item_icons/food.py`).
- [ ] Construction recipe: its work scene is made from the item's sprite. If it isn't joined from boards with a hammer, name its kind of work in both
      `ContentDb.BuildVerb` and `kind()` (`Tools/ArtGen/art/build_bench.py`); if its frame isn't plain planks, its wood goes in `WOOD` there, or its metal in `BARE` (a core test checks the art is there).
- [ ] Inscription recipe: its work scene is made from the item's sprite; add the light it is made in to `LIGHT` and the glyphs it uses to `USES`
      (`Tools/ArtGen/art/scribe_altar.py`). A new kind of thing written needs a kind in both `ContentDb.ScribeVerb` and `kind()` there (a core test checks).
- [ ] Fishing spot: a `Group` that names its water (Coast, Lake, River: `art/underwater.py` `SCENES` draws one scene
      each), or a scene of its own there named by its node id; and a `raw_` fish output to swim in it (a core test checks; a spot that gives something else first, like the Clam Bed, still gives one now and then).
      A new water, or a scene of its own, also needs its living light loop: a scene in `WATERS` and a line in `SCENES`
      (`Tools/ArtGen/art/living_spots.py`; the same test checks).
      For the work scene, a row in `SPOTS` and a place of its own in `far()` and `on()` (`Tools/ArtGen/art/fish_strip.py`); one that hauls a pot, not a rod, goes in `POTS` (`fish_poses.py`).
- [ ] Tree (Woodcutting): a theme in `THEMES` (`Tools/ArtGen/art/tree_scenes.py`) and a row in `TREES` (`anim.py`):
      its forest in the profile (`Anim/bg_<id>`). A place of its own behind the node list (`TreeBackdrops/<id>`, its loop
      and blurs): a scene in `SCENES` (`Tools/ArtGen/art/living_trees.py`; the art build stops without one). For the
      work scene, a row in `TREES` and a place of its own in `place()` (`Tools/ArtGen/art/wood_strip.py`).
      Its bar's sky bands and moon also go in `DayLight.Trees` (`DayLight.cs`) so day and night work on it: the art
      build fails if the two differ, and a core test checks the art.
- [ ] Beast (Hunter): a `Beast(...)` row in `ContentDb.Hunter.cs`: its land (`Group`), one `Bait` (an item something gives, best a food or crop with few
      uses; `Validate()` checks) and loot. Aim for Foraging's XP per hour at its level; a hide comes at 2 to 4x its monster's rate.
      Art: a row in `BEASTS` in both `Tools/ArtGen/art/wild_beasts.py` (the beast) and `art/hunt_poses.py` (what lands in the pack). A new land needs a row in
      `PLACES` and `SHOWS` (`art/hunt_strip.py`) and in `LANDS` (`art/hunt_backdrops.py`). A core test checks the art.
      It has no inputs, junk or scene verb. Show its time with `Game.CrewSeconds`, which counts the bait.
      A `RareFind` (`RareFind(hunter, beast, item, oneIn)`) is its last output, under 1% a catch, about one every 3 to 5 hours at base speed, and
      used in gear (`Validate()` checks the first two).
- [ ] Rock (Mining): its ore in the wall in `WALLS` or `ORE` (`Tools/ArtGen/art/mine_walls.py`). That draws its wall
      (`Anim/bg_<id>`) and its mine behind the work scene (`MineStrip/<id>`, `mine_strip.py`; if it shines, also a row in
      `GLOW` there). A core test checks the art.
- [ ] Foraging plants: a place of its own in `SCENES` (`Tools/ArtGen/art/living_forage.py`), shown behind the node list while you
      forage it (`ForageBackdrops/<id>`, its loop and blurs), and a strip in `BARS` (`forage_bars.py`) for the
      profile (`Anim/bg_<id>`). For the work scene, a row in `PLANTS` and a place of its own in `place()`
      (`Tools/ArtGen/art/forage_strip.py`), the plant in five parts in `plant()` (`forage_plants.py`) and what it gives in
      `PLANT_GIVES` (`anim.py`); one that gives its own light also goes in `GLOW` and `WorkScene.Glowing`. Its strip's sky bands and lift also go in `DayLight.Plants` (`DayLight.cs`): the art build fails
      if the two differ, and a core test checks the art.
- [ ] Foraging plants: give the node a `ForageDef` (junk item and junk chance at proficiency 1; it reaches 0 at
      `GameRules.ForageCleanProficiency`). Gathering nodes only, chance between 0 and 100% (`Validate()` checks). Show
      loot through `ForageDef.Loot(node, proficiency)` so the chances include the junk. The junk item counts as a source
      for the wiki and completion log.
- [ ] Farming crops: use `Plot(...)` with a tier (sets `NodeDef.Plot`, `Seed`, `PlotTier`, `Rank` = tier and the tier's
      Group). Each rank has its tier of plots (`GameRules.FarmPlotTier`: 0 vegetable beds, Farmhand; 1 herb planters,
      Farmer; 2 fruit trees, Farm Owner), and a crop grows only in its tier (`Validate()` checks the tier and that its
      Rank is at least the tier). The player plants a crop in one of its tier's plots (`Game.Plant(plot, crop)`: its
      level and rank, one seed from the bank); it grows on its own over `ActionSeconds` (the grow time) in `Game.Tick`,
      waits ripe, and is harvested with `Game.Harvest(plot)` (never `StartSkill`). A tree sets `Perennial`: it regrows
      after each harvest. Its seed is a new item (`<crop>_seed`, or `<fruit>_sapling` for a tree) that is **loot**: give
      monsters or pickpocket targets the drop (`Validate()` checks it has a source). Its level is the planting level, so
      it may sit below the rank's. A Farmhand's chore is a plain node from `Chore(...)`, with its place in `art/farm_chores.py` `PLACES` and its motion and target in `art/chore_poses.py` (its drops: a wage and a small
      seed chance), with art from `CHORES` in `art/farming.py` (node icon and the colours its clips throw). The skill's
      workers are its farmhands (they work the last plots); no foreman, overtime or dailies. Art: the ripe plot as
      `Nodes/<id>`, and `Anim/<id>_grow` (4 stages), `_idle`, `_hit` and `_untilled` (nothing planted) (`anim.py`
      `plot_clips`, `FARM_CROPS`): a vegetable's head in `FARM_PLOTS` and seed in `SEEDS`, a herb in `HERBS`, a tree in
      `FRUIT_TREES` and its fruit in `FRUITS`.
- [ ] Husbandry animals: use `Animal(...)` in `ContentDb.Husbandry` (sets `NodeDef.Animal`, `PenTier`, `Rank` = tier, the
      pen's Group, `Stock` = a Misc item with the node's id sold in the Husbandry shop, and `Feed` = a crop). Its outputs
      are sure amounts (Min == Max), at most 3 kinds: a harvest gives Min × the pen's happiness in whole items, and what is left over goes into
      the next. Something worth a lot grows over several harvests: `Drop.Grown(item, harvests)`. `Validate()` checks the stock is
      sold in the skill's shop, the feed has a source, and the tier. Art: its icon in `art/item_icons/animals.py` (saved to both
      `Items/<id>` and `Nodes/<id>`), its produce's colours in `ANIMALS` in `art/husbandry.py`, and itself in the pen strip (`art/pen_strip.py`). A new feed crop needs its mash colour in
      `MASH` (`art/pen_strip.py`). Barn chores are plain nodes with art from `BARN_CHORES`; their work
      scene needs a place in `PLACES` (`art/barn_strip.py`), and in `art/barn_poses.py` an entry in `NODES`, what the worker holds (`hold`),
      the job's five stages (`TARGET`) and a `PUFF`. A full pen stays under 75%
      of an item's home rate (the `GatheringSideRates` test checks).
      Every plain animal has a rare variant from `Rare(...)` (`RareOf`/`Rare` link both ways, same pen and feed, twice
      the produce, not sold: `Validate()` checks); its art is an icon in `art/item_icons/animals.py` (its
      plain one in another coat, with one thing of its own) and a row in `RARES` in `art/husbandry.py`.
- [ ] Cartography survey nodes (`NodeDef.Survey`, rules in `Skills/Cartography.cs`): one per terrain letter on
      `WorldMap`, in the `cartography` skill only (the sea, `W`/`I`, is Sailing's `sail_chart_waters`: the one exception). A new terrain is a new letter in the grid plus its survey node; land
      you can't walk to (an island) sets `SurveyDef.NeedsSkill`/`NeedsRank`/`NeedsWhat` (`Validate()` checks). Map locks
      go through `Ranks.NodeLock`, so the queue, foreman and dailies respect them. Art: a row in `TERRAINS` in
      `art/cartography.py` (sprite and scene clips).
- [ ] Cartography points of interest (`PoiDef` in `CartographySkill`): a unique id and tile on chartable land (one per
      tile), `Level` at least its terrain node's, a `Verb`, `Description`, `Xp` and a reward of existing items
      (`Validate()` checks). Each is a place on the map: its
      tile in `SITES` and its drawing (`clearings`) in `Tools/ArtGen/art/worldland.py`, which makes `Art/Sites/<id>`
      (a core test checks both). It shows once its tile is charted.
- [ ] A Construction repair of the Abandoned Shack (`NodeDef.Repair`, `Shack.RepairIds`) is the only node allowed no
      outputs (`Validate()`); it needs a sprite in `REPAIRS` (`art/construction.py`) and a stage of `room_shack`.
- Automatic: a node's main output (a Resource, Bar or Food with a value) shows at its skill's Trading Post stall, for
      sale if the node is below level 20 (`TradingPost.Build`; the `TradingPostNoProfitLoop` test keeps prices safe).
- [ ] Pickpocket targets: coins always, at least two chance drops, and at least one Rare or rarer
      (checked by the `Thieving: loot rarity` test).
- [ ] Thieving marks get a `TheftDef.Perception` (`ContentDb.Job` sets `Stealth.PerceptionFor(level)`; a quest node
      sets its own). `Validate()` checks level 99 + proficiency 99 + every stealth item reaches it, so every mark can hit 100%.
- [ ] A new pickpocket mark gets its own stealth item: a row in `ContentDb.StealthItems` (Unique Misc, `Stealth` > 0,
      rising up the chain), a description, and a sprite (as for stealth gear, above).
      `Validate()` checks it's dropped by a mark.
- [ ] A new pickpocket mark's look: a row in `FOLK` (`Tools/ArtGen/art/townsfolk.py`, the player's style, a purse at the left
      hip) and `person("<name>")` in `subjects.py`.
- [ ] A thieving job's work scene: put its id under its place in `JOBS` (`Tools/ArtGen/art/living_thieving.py`; a new place also
      needs a function in `PLACES`, `thief_strip.py`, and a cover in `COVERS`, `thief_poses.py`). A break-in needs a row in `FRONTS`, a heist
      one in `VAULTS` (`thief_poses.py`). A core test checks its place at all four times of day and its clips.
- [ ] Art:
  - Gathering nodes need `Nodes/<id>`. Recipes reuse their output item's sprite.
  - Scene clips `Anim/<id>_idle` and `_hit`.
  - Also `_deplete`, `_empty` and `_respawn` if the skill `Depletes`.
  - Also `_alert` for theft nodes.
- Automatic: skill panel card, "+ Queue", wiki page and hover card, proficiency, statistics, pets.

## Monster
- [ ] `c.AddMonster(...)` (`ContentDb.Monsters.cs`, in its tier's method): `Hitpoints`, `MaxHit` and `AttackSeconds` all > 0, plus at least one drop.
- [ ] `Weakness`: the style it is weak to (`SkillIds.Melee`, `Ranged` or `Magic`; `Validate` checks). Fit the flavour
      (flyers → Archery, bones and stone → Melee, spirits and beasts that fear fire → Sorcery) and keep each area mixed.
- [ ] Its combat level is the mean of `AttackLevel` and `DefenceLevel` (`MonsterDef.CombatLevel`).
- [ ] `ArmourTier`: the armour tier it suggests (`ArmourTiers.cs`: 1 to 10; the tier of the armour a player at its
      combat level wears), or leave it at 0 (none) for practice monsters. It's a label: `MaxHit` does the work. Set it
      so a full plate set of its tier, at its level, takes about 9% of your HP per hit on average (min and max hit
      averaged; armour soaks `defence / (defence + 2 × CombatLevel)`). The tests check: its tier is Fair at most, one
      tier behind isn't Deadly and costs more food, two behind more again, no armour is Deadly (tier 2 up)
      (`MonsterLevelMatchesPlayer`); an hour at its level in its tier's plate has no deaths and with no armour has one
      (`AnHourAtItsTier`); leather and robes of its tier with a shield aren't Deadly (`StyleArmourAtItsTier`): a new
      leather or robe tier sets `DefMult` for it.
- [ ] Defined **before** `Achievements.AddDefaults(c)` (kill achievement).
- [ ] Ribbon: automatic (`Ribbons(c)` in `ContentDb.Construction.cs` gives every monster `ribbon_<id>`), but it needs a
      sprite (`art/item_icons/ribbons.py`: its two colours in `RIBBONS`, its button in `DISC`, and a function with its id that draws its sign) and a description is made for it. `ValidateHome` checks.
- [ ] Sprite and fight clips: a draw function and its `Creature(...)` in `Tools/ArtGen/art/beasts/` (poses at rest, winding up, striking
      and hurt; no taller than 69 px standing, `scale` shrinks it), and `"<id>": ("Monsters", beast("<id>"))` in `subjects.py`. The build makes the
      portrait `Monsters/<id>`, the clips `Anim/<id>_idle/attack/hit/death` and its line in `Anim/monsters.txt` (the art test checks).
- [ ] Add it in toughness order (more HP, Attack at least the one before): the combat list is shown in that order.
- [ ] `TaskKills`: the kills its Slayer task asks for, about an hour in plate of its level (`Tools/Balance` prints kills an
      hour), a round number. Not for dummies or a dungeon's monsters (`Validate` checks).
- [ ] Its reasons to be wanted (`SlayerReasons`): five lines of at most 72 letters, four funny and the last serious. New ones go at
      a list's end, as posters are saved with their line's place (`Validate` checks there are 3 or more, and their length).
- [ ] Put it in an area (`Area(...)` in `ContentDb`, after the monsters) or in one dungeon, never both (`Validate` checks), in the same order as the monster list. A new
      area goes further out (`Leagues` higher), has flavour text, and opens on `UnlockKills` kills of any monsters in the
      previous area (`Validate` checks). Its route-map icon is its first monster's sprite. Run `--update-shipped` (area ids
      are saved).
- [ ] A new area also has a place on the world map (`AreaDef.MapTile`, the column and row in `Area(...)`): a land tile of its
      own (`Validate()` checks), with the same tile in `AREAS`, room in `ROOM`, a landmark in `PIECES` and the way there in `TRAIL`
      (`Tools/ArtGen/art/worldareas.py`; a core test checks the tile and the trail).
- [ ] A new area also needs a fight-scene backdrop: add `area_<id>` to `AREA_BACKGROUNDS` in `Tools/ArtGen/anim.py`
      (writes `Anim/bg_area_<id>`; the art test checks).
- [ ] ...and its living light, both in `Tools/ArtGen/art/` and looping in 4 s: the fight's strip, a `Scene` class and its `AREAS`
      line in `living_combat_scenes.py` (one clear light, wraps sideways), and the place behind the Combat page, an `Area`
      class and its `AREAS` line in `living_areas.py` (wide, and tall round `cx`). The art test checks.
- [ ] Drops coins and at least one material (`Loop: every product feeds something` test).
- [ ] Another skill's material in its drops (ore, logs, fish, gems, bark; not bones, feathers or hides) is `Drop.AsCargo` (a scouting report
      doesn't roll it again). Coins carry the value a change moves (not the 2026-12-25 changes to basic materials: owner's
      call).
- [ ] **The drop curve** (owner, 2026-12-25): logs, ore, fibres and fish come at a share of what skilling them gives an hour,
      set by the monster's combat level L and the level the material is gathered at. Low (1-39): 50% x (60 - L) / 59, so
      none from 60. Mid (40-59): 50% x (L - 40) / 59. High (60+): 25% x (L - 60) / 39. A mid or high material on a monster
      up to 5 levels under its start is a 2% trace. A monster only drops materials around its own level or lower. Any
      other skill's material (gems, eggs, meat) stays under 75% of that skill's rate. The `CombatSideRates` test checks
      each drop against the curve (kills an hour: melee gear of the level).
- Automatic: combat list (with your hit odds), queue, wiki and hover card, completion log, statistics. Add a row to `Combat()` in
  `Tools/Balance/Balance.cs` to see its rates.

## Dungeon
- [ ] `c.AddDungeon(...)` in `ContentDb.DungeonsContent` (`ContentDb.Monsters.cs`), easiest first: an id no monster has, `Name`, `Flavour`,
      `ArmourTier` and `PoiId`, a point of interest on the world map with no other job (exploring it opens the dungeon).
- [ ] Its monsters are its own: added like any monster (above; toughness order, drops, sprite, ribbon), with no area and no
      `TaskKills`. 10 `Fights` in order (mix them), then `BossId` with `BossSlayerLevel` (35 in the first; plan 55 and 75 next).
      Vary the weaknesses so no one style has it easiest.
- [ ] Both chests: `Chest` (after the boss: coins, a signature material, one rare piece of gear at about 1 in 60 runs) and a clearly
      smaller `SmallChest` without the rare. Another skill's material is `Drop.AsCargo` and stays under 75% of its home rate over
      a whole run, fights and chest together (the `CombatSideRates` test checks). The Tusk's rule: the rare hits harder than
      shop or crafted gear of its level but isn't truer, so nobody has to have it.
- [ ] `TaskRuns`: the runs a Slayer task asks for, about an hour. And its reasons to be wanted, as a monster's (`SlayerReasons`).
- [ ] Art by its id, as a new area's: `area_<id>` in `anim.py`, the fight's strip (a `Scene` in
      `living_combat_scenes.py`) and the place behind the page, wide and tall (an `Area` in `living_areas_dungeons.py`). Its middle is
      also its picture on Slayer posters, so put the landmark there. `Validate()` and the art test check.

## Spell
- [ ] `ContentDb.MagicSpells`: id (lower_snake_case), name, `Level` (in order), `MaxHit > 0`, `Accuracy`, and at
      least one glyph cost (`Validate()`). Its chip icon is its last glyph's sprite, so put the spell's own element last.
      An hour of casting takes about the work of an hour of Archery's arrows (`AmmoWork` test).
      Sorcery can't attack without a spell, so keep one at level 1 with an easy glyph (`Validate()` checks).
- Automatic: Combat spell picker, Sorcery wiki page, glyph "Used for", Sell all keeps its glyphs, saves.

## Arrow
- [ ] `ContentDb.ArrowRecipes`: a row with the tier's id (item `arrow_<id>`), name, `Level` (Archery, in order),
      `MaxHit > 0`, `Accuracy`, a barbed one's `Bleed` (at most 25%), and its Fletching recipe (`fletch_arrow_<id>`, several arrows per action). Training
      Arrows are the exception: shop-only, added first by `ContentDb.TrainingArrow`, sprite in `art/item_icons/weapons.py`. Keep bonuses near
      the spell of the same level so Archery and Sorcery stay level (`Tools/Balance` Styles table). Archery can't attack
      without arrows, so keep one at level 1 (`Validate()` checks). A barbed arrow comes before the metal one of its level in the list, so a bow
      fires the metal one until the player picks another.
- [ ] An arrow is a `Misc` item with `ItemDef.Arrow`, in `GameContent.ArrowList` (`Validate()` checks); never gear,
      food or a totem. Its selling price mustn't beat its inputs (the `BowArrows` test checks).
- [ ] Sprite: add the tier to `ARROWS` in `Tools/ArtGen/art/ranged_magic.py` (`Items/arrow_<id>`; `SCENE_NODES["fletching"]`
      in `anim.py` picks it up).
- Automatic: Combat arrow chips, Archery wiki page, item page, Sell all keeps them, statistics (arrows fired).

## Quest
- [ ] `ContentDb.QuestContent`: NPCs via `Npc(...)` (sprite `Quests/npc_<id>`), quest via `c.AddQuest` with an id
      (lower_snake_case), name, giver NPC, area, summary, requirements and steps. Sprite `Quests/<questId>`.
- [ ] Node steps use `QuestNode(...)` (`SkillDef.AddQuestNode`): id starts with `quest_`, in a gathering or processing
      skill, `QuestId` set, sprite `Nodes/<id>`. Never in `Nodes`. XP like a normal node of its level, and a little loot
      (about a third of a normal node's: its skill's own material, coins, or for a one-action step a coin purse; `Validate`).
- [ ] A node step that happens somewhere of its own (not at your bench): a place in `SCENES` (`Tools/ArtGen/art/living_quests.py`),
      shown behind the node list while you work it (`QuestBackdrops/<id>`, its loop and blurs; a core test checks). Without one
      the skill's own scene stays.
- [ ] ...and that place over the list as well: a row in `STEPS` (`Tools/ArtGen/art/quest_strip.py`) and what you work there in `NODES` and `MAKE`
      (`quest_work.py`), in its skill's clips. If it's always night there: `FarmStripSky.Nights` (Mining: `MineStrip.Open`), `WorkScene.Nights` and
      `MenuScene.Bare`. The core test's `QuestStrip` checks the clips.
- [ ] Boss steps use `c.AddQuestBoss(monster, areaId)`: sprite `Monsters/<id>` plus its `Anim` clips. Not in `MonsterList`.
- [ ] A node gated by `RequiresQuest` must be that quest's `Reward.NodeId`.
- [ ] Every step has an objective and journal text; choices have ids, labels and a reward. Each quest gets a
      `quest_<id>` achievement automatically. An item only one answer gives drops out of the completion log for
      players who pick another (`Completion.Missed`); the wiki says which answer gives it.
- [ ] `Proficiency`: the percent of Questing proficiency it gives, by its length and requirements (2 = a short starter
      quest, 3-4 = mid levels, 6 = a long endgame one). All quests together stay at 100 or less (`Validate()`). Don't
      lower a shipped quest's: players would lose proficiency.
- [ ] **Shipped quests: never reorder or remove steps** (saves store the step index); add new steps only at the end
      before the last Talk if at all. Ids are shipped ids (`--update-shipped`).
- Automatic: Quests panel, wiki page, toasts, offline progress, saves, completion sources.

## God (Devotion)
- [ ] `God(...)` in `ContentDb.DevotionSkill`, in level order: id, name, title, domain, `Level`, a `BlessingKind` with
      `Value` (≤ 50% at full favor), the skills it helps (Yield and Speed only), offerings worst first (each an item
      with a source, `Favor > 0`) and its own relic: a Unique Misc item (`Validate()` checks all of it). An optional
      second blessing (`.Secondary(kind, value)`): not Yield or Speed, not the first's kind, `value` ≤ 50%.
- [ ] A new `BlessingKind` needs its rule where that stat is worked out (through `Devotion.Bonus`), its text in
      `Devotion.Describe` and a test in `Tests.Devotion.cs`.
- [ ] Art: the portrait `Gods/god_<id>` (`god()` in `Tools/ArtGen/art/devotion.py`, `GODS`) and the relic
      (`RELICS` in `art/item_icons/magic.py`). A relic needs a description.
- [ ] Backdrop: the temple dressed for the god, a theme in `THEMES` (`Tools/ArtGen/art/backdrop_devotion.py`: walls,
      light, flames, window sky, statue, hangings, floor props) that makes `Backdrops/devotion_<id>`. It shows behind
      the node list while the god is your patron. The same theme makes the statue's pulsing glow
      (`BackdropGlow/devotion_<id>`). `ContentWiredIn` checks both exist.
- [ ] Work scene: their shrine, a function in `PLACES` (`Tools/ArtGen/art/shrine_strip.py`); in `art/rite_poses.py` their colour in
      `FLASH` (the same in `RiteFx.Flash`, `Game/UI/Scenes/RiteFx.cs`) and every item they take in `OFFERINGS`. A new offering
      for an old god needs its line in `OFFERINGS` too. `ContentWiredIn` checks all of it.
- [ ] A new pyre: a row in `pyres` (log, `Scale`), a wood in `PYRE_WOODS` (sprite and scene clips). A new incense: its colours in `INCENSE`
      (both in `art/devotion.py`; the work scene is drawn from them).

## Tutorial
- [ ] `ContentDb.TutorialContent`: steps via `TStep(...)` (id, objective, button, the sidebar key it opens, coins,
      Hale's lines); goals via `Goal(...)` (a `Stat` key, a count, a label, and the item, node or monster it shows:
      `Validate()` checks they exist). The last step is a Talk step (no goals).
- [ ] Each step's `Stage(...)`: its scene (a row in `SCENES`, `Tools/ArtGen/art/first_day.py`; rebuild the art), the place and
      hour on its tag, and its picture on the trail (`ContentWiredIn` checks the art).
- [ ] `Reveals` / `Start` use skill ids or `Tutorial.Keys` (`Validate()` checks). A new sidebar entry or top-bar button
      that should wait for the player needs a key in `Tutorial.Keys`, a rule in `Tutorial.Reached` and a line in
      `GameScreen.Tutorial.cs`; a new skill shows after the tutorial on its own.
- [ ] **Shipped steps: never reorder or remove** (saves store the step index); add new ones before the farewell only
      with a save migration (bump `TutorialOrder` in `SaveSerializer.Tutorial.cs` and remap older indices there).
- [ ] A new tip: a `TipDef` in `Tips.All` (its key words in `<b></b>`), its trigger in `Tips.Triggered` and its ink drawing: a row in
      `SCENES` (`Tools/ArtGen/art/tips.py`; `artgen.py tips`). Words on the drawing are optional: `CAPTIONS` there, `TipPopup.Mark` and a
      `.tip-mark-<id>` rule. The `TutorialTips` test checks the text, `ContentWiredIn` the drawing.

## Pet
- [ ] `ContentDb.Pet(c, id, name, skillId, flavour)`: id starts with `pet_`, one per skill, and has flavour text.
  A pet with no skill (`AllCombat`) must be a Reaper's Hall relic (an offer in `ReaperHall.Offers`).
- [ ] Sprite: `Pets/<id>`.

## Shop upgrade
- [ ] Prefer adding a row to the lists in `ContentDb.Upgrades` (a new tool tier or worker) over a one-off.
- [ ] Has a name and description, `BaseCost > 0`, and `MaxLevel ≥ 1`. `Requires` must name a real upgrade.
      Tools need a speed in (0, 1] (tiers stack) and a `Material`. Thrift/Surplus: processing skills only, at most
      50% when maxed.
- [ ] Foreman: every gathering skill with a node a foreman can work (`Game.ForemanCanWork`: no inputs, no theft) gets
      exactly one `UpgradeKind.Foreman` (added by `ContentDb.Upgrades`, requiring a worker); no other skill gets one
      (`Validate()` checks). It shares the `Upgrades/foreman` icon.
- [ ] Combat skills take only repeatable speed upgrades (`UpgradeKind.Efficiency`, see `ContentDb.Training`): no
      tools or workers. Every combat style (Melee, Archery, Sorcery) gets the same Training line, which speeds up its
      swing (`CombatFormulas.AttackSeconds`). `Validate()` checks.
- [ ] Build descriptions from `Value` (`Format.Percent`), never a typed-in number, so they can't drift.
- [ ] Icons:
  - Tools: `Upgrades/<id>`, one draw function per skill in `TOOLS` in `Tools/ArtGen/art/shop_goods.py`, the metal its colour.
  - Workers: `Upgrades/worker<N>`, plus a `LOOKS` entry in `anim.py` and `WorkScene.HelperLooks` for the scene.
  - Thrift / Surplus: shared `Upgrades/thrift` and `Upgrades/surplus`.
  - Treatise / Crew drills / Abundance: shared `Upgrades/treatise`, `Upgrades/drill`, `Upgrades/abundance`
    (`UpgradeDef.SharedArt` maps every upgrade to its icon).
- [ ] Endless upgrades (`MaxLevel = GameRules.EndlessMaxLevel`): a value per level > 0, a cost that grows, and a
      `Requires` on a finished line (a one-off, or a repeatable with `RequiresMaxed`). Never Thrift (keep chance is
      capped). Price the first level at about 1-5 hours of late-game earnings (`Tools/Balance/run.sh 96`). `Validate()` checks.

## Furniture (Construction and the Home)
- [ ] A plain Misc item with `Furniture = new FurnitureDef { Kind, Width, Pegs, Opens }`, made by a Construction recipe
      (`BuildRows` in `ContentDb.Construction.cs`, in level order). `Width` 1-17 cells; `Pegs` only on Wall pieces
      (Displays that hold ribbons); a Door has `Opens` = a room whose `Door` is this item (`Home.Rooms`).
- [ ] Two pictures: its icon (`art/item_icons/furniture.py`), which fills its frame, and the piece in a room (`Home/piece_<id>`, a row in
      `FURNITURE` in `art/construction.py`), side-on and at its size next to the others; a rug's is seen from above, 16 px a cell and 32 deep
      (`rug_flat`). A test checks both. And a description.
- [ ] A new room: add it to `Home.Rooms` (after the room its door stands in), a door piece, and its backdrop
      `Home/room_<id>` (272x208), its place in the house (`house.py`'s `ROOM_AT`, `HomePanel.BuildRoomView`). `ValidateHome` checks all of this.

## Achievement
- [ ] Add it in `Achievements.AddDefaults` with a unique id, `Target > 0` and a `Value` function.
- [ ] Its icon is the skill's icon, or a `Skills/<IconId>` sprite.
- [ ] Its place on the page: one of a series is a step of a banner (`Step(ladder, unit, mark, step, def)`, targets going up, a `Mark` of at
      most 4 characters such as "50" or "10K"); a monster's sets `MonsterId` (a trophy); anything else is a feat. `Unit` ("kill", "level")
      when it counts something, so it can say "12 kills" left. A new banner that isn't a skill's needs a `.cloth-<id>` colour in
      `achievements.uss`; a new category needs a tab (`AchievementBoard.Categories`). `Validate()` checks the steps and the tab.

## Cosmetic
- [ ] Not a theme: colours are the player's own (free wheels, `ThemeColors`); only `theme_stone` (the default) exists.
      A new palette variable that should follow the player's colours goes in a part's list in `ThemeColors`, then
      `Tools/CoreTests/run.sh --update-theme`. A new preset goes in `ThemeColors.Presets`.
- [ ] `ContentDb.Cosmetic(c, id, name, slot, cost, description)`: id like `frame_<name>` /
      `bg_<name>` / `cursor_<name>` / `outfit_<id>` / `weapon_<id>`. Each slot has exactly one default (cost 0). Cost 0 and not default = unlocked
      only by `Game.UnlockCosmetic`. A price puts it in the shop's Cosmetics tab by itself.
- [ ] Its rules in USS, `Assets/Resources/UI/Styles/cosmetics.uss` unless noted (the id is the USS class on `.app`), including its Appearance preview:
  - Frame: `.frame_<name> .card, .frame-swatch.frame_<name>` next to `.card` (`Styles/base.uss`).
  - Background: a 640x420 scene in `SCENES` in `Tools/ArtGen/art/background_scenes.py` (frames a second for its loop, 0:
    still; dark in the middle, `finish()`), then `artgen.py backgrounds`. In USS `.bg-swatch.bg_<name>` with
    `resource("Art/Backgrounds/Thumbs/bg_<name>")`, and `.portrait.bg_<name> .bg-scene { left: 0 / -200% }` if its left
    or right third is the one to show upright.
  - Outfit, Weapon: no USS class. The cosmetic's id is `outfit_` / `weapon_` + the id in `CharacterLooks` (`Validate`
    checks both ways; not mastery outfits and their tools, which level 99 unlocks); the art rules are in README "Outfits" and "Look weapon".
    An outfit is worn part by part too: give its cut (`CUTS` in `art/mix_parts.py`) and, in `CharacterLooks.Outfits`, the colours each part shows
    (a core test compares them with the art), then run `Tools/ArtGen/mixcheck.py`.
  - Cursor: no USS class. A 32x32 sprite in `_cursor_frames()` in `art/cursors.py` (`Art/Cursors/<id>`, extra frames
    `<id>_f1…`, optional `<id>_hover`), and a `Look` (hotspot, fps, click/trail effect) in `CursorSkin.looks`
    (`Game/UI/Fx/CursorSkin.cs`). Effect colours: `.cursor-fx-<id>` in USS.
- [ ] A look sold for something other than coins (`HallOnly` for souls, `SlayerOnly` for Slayer bounty points) costs 0 and needs an offer on
      that page (`Validate` checks).
- [ ] A frame that moves or glows: map its id to an `FxKind` in `CosmeticFx.kinds` (`Game/UI/Fx/CosmeticFx.cs`) and colour
      it with `.fx-<id> { color; border-left-color; border-right-color }` in `Styles/cosmetics.uss`. A new kind of motion is a
      new `FxKind` and a case in `FxDraw.Paint`.
- [ ] New USS uses palette variables, never hex (the tests check), so every theme reaches it.

## New system or stat (not content)
- [ ] Game rules go in Core, and time moves only through `Game.Tick`, so the system also works offline.
- [ ] New saved state goes in `GameState` and `SaveSerializer`, with a migration if old saves need one.
- [ ] Counters go in `Stat`. Show them in `StatisticsPanel.Pages.cs`: one `Row` on the page they belong to.
- [ ] If it touches content, add its rule here **and** a check in `Validate()` or `ContentWiredIn`.

## Before committing
```bash
Tools/CompileCheck/check.sh
Tools/CoreTests/run.sh
```
