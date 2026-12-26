using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

// Plain console tests for Assets/Scripts/Core (no Unity). Run: Tools/CoreTests/run.sh
static partial class Tests
{
    static int passed, failed;

    static string current;

    static bool updateShipped, updateTheme;

    static int Main(string[] args)
    {
        updateShipped = Array.IndexOf(args, "--update-shipped") >= 0;
        updateTheme = Array.IndexOf(args, "--update-theme") >= 0;
        Run("XpTable", XpCurve);
        Run("Level tiers: apprentice, journeyman (40), master (80)", LevelTiers);
        Run("Bank", BankBasics);
        Run("Bank: first-seen order survives emptied stacks", BankOrderWithHoles);
        Run("Json round trip", JsonRoundTrip);
        Run("Player-typed names lose rich-text tags", PlayerTextStripsTags);
        Run("Settings search matches the starts of words", WordSearchFindsWordStarts);
        Run("Text size picks the UI canvas", TextSizeCanvas);
        Run("The bottom skill bar makes room for new skills", SkillBarFits);
        Run("Content validates", ContentValidates);
        Run("Woodcutting gathers into bank", Woodcutting);
        Run("Level requirement blocks node", LevelRequirement);
        Run("Smithing uses mining output and stops when out", SmithingChain);
        Run("Smithing recipes are grouped by metal", SmithingGroups);
        Run("Fishing spots are grouped by body of water", FishingGroups);
        Run("Mining rocks are grouped into Core Ores and Gem Rocks", MiningGroups);
        Run("Crafting recipes are grouped by kind; crude weapons at level 1", CraftingGroups);
        Run("Proficiency speeds up actions", ProficiencySpeed);
        Run("Active click speeds up an action", ActiveClick);
        Run("Combat kills, loots and trains", CombatIdle);
        Run("Combat death stops the fight", CombatDeath);
        Run("Combat: Eat eats one of the chosen food", EatFoodNow);
        Run("Combat: armour soaks the late monsters' hits", ArmourSoaksLateHits);
        Run("Combat level: every style and Hitpoints count", CombatLevelFormula);
        Run("Gear: style armour needs its own style", StyleArmourNeedsOwnStyle);
        Run("Combat level: at its level, armour of its tier is enough and each tier behind costs more food", MonsterLevelMatchesPlayer);
        Run("Combat: an hour at its level, its tier's plate lives and no armour dies", AnHourAtItsTier);
        Run("Combat: leather and robes with a shield hold at a monster's tier", StyleArmourAtItsTier);
        Run("Combat: a monster's armour tier is a suggestion only", ArmourTierLabel);
        Run("Combat: monster hits roll from a min hit that rises with level", MonsterMinHit);
        Run("Combat: food is eaten one bite every few seconds", EatCap);
        Run("Combat: a weakness helps its style and punishes no other", MonsterWeakness);
        Run("Save round trip", SaveRoundTrip);
        Run("Idle bar resumes the last action", ResumeLastAction);
        Run("Newer save version is refused", NewerVersion);
        Run("Profiles: create/list/load/delete", Profiles);
        Run("Profiles: slot limit", ProfileLimit);
        Run("Profiles: top skills in the summary", ProfileTopSkills);
        Run("Profiles: activity ids in the summary", ProfileActivityIds);
        Run("Profiles: each adventurer's look in the summary", ProfileLooks);
        Run("Profiles: export and import", ProfileExportImport);
        Run("Profiles: corrupt save falls back to backup", CorruptFallback);
        Run("Profiles: missing index is rebuilt", IndexRebuild);
        Run("Profiles: newer save is never replaced by its backup", NewerSaveKept);
        Run("Profiles: snapshots kept hourly and daily, pruned, removed with the profile", SnapshotsKeptAndPruned);
        Run("Profiles: snapshots rescue a ruined save and restores can be undone", SnapshotRescuesAndRestores);
        Run("Profiles: old-version saves are snapshotted before migrating", SnapshotBeforeUpdate);
        Run("Profiles: a stale second window can't overwrite newer progress", SaveConflictRefused);
        Run("Profiles: backup reminder", BackupReminder);
        Run("Profiles: raw save files import", ImportRawSaveFile);
        Run("Daily: removed content still describes", DailyRemovedContent);
        Run("Offline: checks and samples see the last chunk", OfflineLastChunk);
        Run("Offline: simulated clock for dates and the daily reset", OfflineClock);
        Run("Thieving: big ticks restore Stature like small ones", TheftRegenTickSize);
        Run("Combat: monster swing and respawn survive a save", CombatTimersSaved);
        Run("Combat: areas open in order, from the Training Yard outward", AreasOpenInOrder);
        Run("Player HP never stores below 0", HpFloor);
        Run("Offline: clock forward-then-back can't be repeated", ClockTamper);
        Run("Offline progress via save/load", OfflineViaSave);
        Run("Offline time is capped and clamped", OfflineCap);
        Run("Offline: the report lists proficiency gained per node", OfflineProficiency);
        Run("Notifications: choices are per profile and saved", NotifyPrefsSaved);
        Run("Notifications: queue, death, offline limit and crops are planned", NotifyPlans);
        Run("Notifications: planning stays quick", NotifyPlanSpeed);
        Run("Offline smithing stops when ores run out", OfflineRunsOut);
        Run("File storage keeps a backup", FileStorage);
        Run("Format helpers", FormatHelpers);
        Run("Daily tasks", DailyTasks);
        Run("Daily: finished tasks are paid at midnight", DailyPaidAtMidnight);
        Run("Daily: a clock set back can't re-roll tasks", DailyClockBack);
        Run("Profiles: rename isn't a load", RenameKeepsLastPlayed);
        Run("Audit helpers: bank value, queue problem, slots, hp text", AuditHelpers);
        Run("Auto-eat raises FoodEaten", FoodEatenEvent);
        Run("Fights left on food estimate", FoodFightsEstimate);
        Run("Melee Training: faster swings", MeleeTraining);
        Run("Stats history for graphs", StatsHistory);
        Run("Stats history: saved as changes, v27 saves read the same", HistoryPacked);
        Run("Combat: a fight that can't start leaves your gear on", FailedFightKeepsGear);
        Run("Cartography: the survey target is the nearest tile in reach", CartographyTargets);
        Run("Wiki: item tooltips", ItemTips);
        Run("Wiki: node, monster and pet tooltips", OtherTips);
        Run("Selling items", Selling);
        Run("Side sources: Sailing and Thieving materials stay at 50-75% of their own skill", SideSourceRates);
        Run("Side sources: monsters' materials follow the drop curve, under skilling", CombatSideRates);
        Run("Combat: the first monsters' loot stays small and grows with their toughness", EarlyLootStaysSmall);
        Run("Side sources: a dungeon's chests stay under 75% of other skills", ChestSideRates);
        Run("Side sources: other skills' materials from gathering nodes stay under 75%", GatheringSideRates);
        Run("Side sources: Farming's plots stay under 75% of other skills", FarmingSideRates);
        Run("Side sources: what a node makes to open from the bank stays under 75% of other skills", ContainerSideRates);
        Run("Side sources: bones, silver and gold ore have a second way in", SecondSources);
        Run("Gathering yield: off, one item per gathering action", GatherYield);
        Run("Recipe pace: at base, gathering stays a bit ahead of processing", RecipePace);
        Run("Forge pace: a smithed piece takes at least as long as smelting its bars", ForgePace);
        Run("Levels line up: no recipe long before its ingredients, no gear long after it can be worn", LevelsLineUp);
        Run("XP pace: every skill takes 250 to 500 hours to 99", HoursToNinetyNine);
        Run("XP pace: an hour of Sorcery's glyphs takes about the work of an hour of arrows", AmmoWork);
        Run("Extra resources: gathering stays ahead with proficiency (not level), keep is capped", ExtraResources);
        Run("Exchange: goods, prices, trades, pressure", ExchangeTrading);
        Run("Exchange: capped stock, restock, shortages", ExchangeStock);
        Run("All content has art", ContentArt);
        Run("Quest steps with a place of their own have its art", QuestPlaces);
        Run("Worn gear is drawn on you, in fights and at work", WornGearArt);
        Run("USS: themes, categories, no hard-coded colours", UssColours);
        Run("USS: order.txt names every style file", UssOrder);
        Run("USS: only pseudo-classes Unity knows", UssPseudoClasses);
        Run("Statistics count actions, items, combat", StatsCounting);
        Run("Record book: most fought, coins paid out, skills by time", RecordBookNumbers);
        Run("Skill inks read on the book's page", SkillInks);
        Run("Completion log", CompletionLog);
        Run("Completion log: chapters", CompletionChapters);
        Run("Completion log: where to get an entry, and its numbers", CompletionLogPages);
        Run("Completion: the memoized log follows items, kills, pets and quest answers", CompletionMemoFollowsChanges);
        Run("Pets: drop, bonus, never twice", PetsDrop);
        Run("Pets: training with coins raises the bonus", PetTrainingBuys);
        Run("Pets: rate and combat drops", PetRates);
        Run("Wish orbs: rare on any action, one of each", WishOrbs);
        Run("Pets drop offline", PetsOffline);
        Run("Save: stats and pets round trip", SaveStatsPets);
        Run("Save: v1 migrates and seeds the logs", MigrateV1);
        Run("Hitpoints starts at 1 with 100 HP, 10 a level", HitpointsStartAndMaxHp);
        Run("Survival tree: points, always on, every effect", SurvivalTree);
        Run("Survival tree: Undying saves one killing blow a fight", SurvivalUndying);
        Run("Survival tree: Steady Breath eats after a kill, never wasting a bite", SurvivalRestEat);
        Run("Shop: buy rules and costs", ShopBuy);
        Run("Shop: workers, tools, know-how speed skills", ShopSpeed);
        Run("Shop: upgrades save and work offline", ShopSaveOffline);
        Run("Shop: five tools stack to +50%, five workers", ShopToolsAndWorkersMax);
        Run("Shop: what each card says, and what buying it gives", ShopCards);
        Run("Shop: workers add items, not XP", WorkersGiveNoXp);
        Run("Shop: thrift and surplus for processing skills", ShopProcessingUpgrades);
        Run("Shop: endless late-game upgrades (treatise, crew drills, abundance)", EndlessUpgrades);
        Run("Shop: crew drills add items, not XP", DrillsAddItemsNotXp);
        Run("Wiki: search", WikiSearch);
        Run("Wiki: pages", WikiPages);
        Run("Wiki: flavour, rules and picture place", WikiBookPages);
        Run("Wiki: node page chips, current and base rows", WikiNodeLayout);
        Run("Wiki: compost, offerings, burnt food and sift sources", WikiNewSources);
        Run("Dev tool: spawn items", DevSpawn);
        Run("Dev tool: give and take pets", DevPets);
        Run("Dev tool: finish, step and reset quests", DevQuests);
        Run("Dev tool: infinite resources", DevInfinite);
        Run("Dev tool: max and reset skill levels and ranks", DevLevels);
        Run("Cartography: map, reach, targets", CartographyMap);
        Run("Cartography: surveys chart tiles and open the land around", CartographyCharting);
        Run("Cartography: raft and ship locks", CartographyLocks);
        Run("Devotion: patrons unlock by level", DevotionPatron);
        Run("Devotion: pyres burn a log and an offering for favor", DevotionBurn);
        Run("Devotion: blessings by tier, patron only, relic boost", DevotionBlessings);
        Run("Devotion: Aurel's second blessing, more coins when selling", DevotionCoins);
        Run("Devotion: favor fades, slower with the relic, same offline", DevotionDecay);
        Run("Devotion: relics", DevotionRelics);
        Run("Devotion: Devout gloves, saves", DevotionGlovesAndSave);
        Run("Devotion: incense in the censer", DevotionIncense);
        Run("Devotion: the Altar and its Rite", DevotionAltar);
        Run("Herblore: potion belt, doses, auto-drink, save", PotionBelt);
        Run("Herblore: skilling and combat potion effects", PotionEffects);
        Run("Herblore: vials from the shop, brewing, gloves", HerbloreBrewing);
        Run("Arcana: wells fill, stop when full, save, gloves", ArcanaWellsFill);
        Run("Arcana: speed wells help their skill and drain an action at a time", ArcanaWellsSpeed);
        Run("Arcana: Hydrate Plots waters the farm", ArcanaWellsWater);
        Run("Arcana: content (wells, alchemy, groups)", ArcanaContent);
        Run("Philters: made from a potion, numbers, words", PhilterContent);
        Run("Philters: Storm carries a kill's leftover damage on", StormPhilter);
        Run("Philters: Void fells at 10% HP, by a blow or a bleed", VoidPhilter);
        Run("Philters: Mist lets 1 in 8 attacks through you", MistPhilter);
        Run("Philters: Mirror does every 12th action free", MirrorPhilter);
        Run("Philters: Midas pays coins, Star finds rare things", MidasAndStarPhilters);
        Run("Philters: offline is the same as live", PhiltersOffline);
        Run("Home: place, move, take down, rows, doors open rooms", HomePlacing);
        Run("Home: depth, wall heights, turning, free spots, old saves", HomeDepth);
        Run("Home: ribbons drop once, hang for damage vs their monster, save, bad data", HomeRibbons);
        Run("Home: the Carpenter's Gloves raise ribbon bonuses", HomeGloves);
        Run("Home: decor bought with coins, used in any room", HomeDecor);
        Run("Home: the Abandoned Shack teaches Construction; repairs in order, then furniture", HomeShack);
        Run("Cartography: map survives a save, offline matches live", CartographySaveOffline);
        Run("Cartography: points of interest", CartographyPois);
        Run("Cartography: the tile queue", CartographyQueue);
        Run("Cartography: \"click this tile\" shows until the first click", CartographyMapHint);
        Run("Cartography: the spyglass is gear (weapon slot)", CartographySpyglass);
        Run("Cartography: signal flags, drafting table, fixative ink", CartographyShopUpgrades);
        Run("Cartography: hidden nodes turn up on one tile each", CartographyHidden);
        Run("Cartography: the Wild Hive gets faster as you stay", WildHiveSettles);
        Run("Cartography: the other hidden places' twists", HiddenTwists);
        Run("Save: v28 nodes opened by charting land stay open", MigrateV28Hidden);
        Run("Cartography: survey costs; maps feed Sailing and Combat", CartographyLinks);
        Run("World map: 60x45, levels past Homeland, fog", WorldMapBig);
        Run("World map: Sailing charts the sea; landfalls", WorldMapSea);
        Run("World map: the ice wall and the firmament at the edge", WorldMapEdge);
        Run("Save: v23 map tiles move into the big world", MigrateV23BigMap);
        Run("Thieving: success chance", TheftChance);
        Run("Thieving: stealth items", StealthItems);
        Run("Thieving: loot rarity", TheftLoot);
        Run("Thieving: loot, stun, damage, knock-out", TheftPlay);
        Run("Crew: each member swings on their own (clicks, stuns)", CrewOwnSwings);
        Run("Thieving: hit range leans low with proficiency", TheftHitRange);
        Run("Thieving offline", TheftOffline);
        Run("Thieving: Stature and teas", StatureTeas);
        Run("Thieving: ranks and kinds of job", TheftKinds);
        Run("Thieving: a lockpick per chest attempt", ChestPicks);
        Run("Queue: steps run in order", QueueSteps);
        Run("Queue: step count and progress of a run", QueueRunCount);
        Run("Queue: skip, pause, save, offline", QueueMore);
        Run("Achievements: unlock, reward once, save", AchievementsUnlock);
        Run("Achievements: the page's banners, trophies and feats", AchievementsBoard);
        Run("Bank: lock and sell all unlocked", BankLockSell);
        Run("Shop: new items in the Sell tab", SellNewItems);
        Run("Bank: new items", BankNewItems);
        Run("Bank: custom tabs", BankCustomTabs);
        Run("Mastery outfits: one per skill, unlocked at 99, their tools, told once, saved", MasteryOutfitRules);
        Run("Bank: skilling filter", BankSkillingFilter);
        Run("Bank: slot order and placeholders", BankSlotsAndPlaceholders);
        Run("Loop: every product feeds something", LoopUses);
        Run("Queue: big ticks match small ticks", QueueTickSize);
        Run("Queue: edit limits through Game", QueueEdit);
        Run("Queue: 24 hours in total", QueueDay);
        Run("Queue: starts at 4 hours, buy more with coins", QueueHoursBuy);
        Run("Thieving: a crew never costs you XP, and the queue knows how long it takes", CrewThievesXpAndQueue);
        Run("Queue: warns when the early stop won't fit", QueueStopWarning);
        Run("Queue: count goals (items gained, used)", QueueGoalCounts);
        Run("Queue: until found", QueueGoalFound);
        Run("Save: v2 queue gets times", MigrateV2Queue);
        Run("Save: real v1 and v2 saves load", RealOldSaves);
        Run("Combat: kill count per fight, food and style", CombatSettings);
        Run("Play time counts live play only", PlayTime);
        Run("Content: every system covers every definition", ContentWiredIn);
        Run("Content: a bare new skill/item is rejected", ContentRulesCatchGaps);
        Run("Content: About window skill links are real", SkillFeedsAreReal);
        Run("About window bonuses match the game", SkillBonusesMatchTheGame);
        Run("Content: shipped ids are never renamed or removed", ShippedIds);
        Run("Cosmetics: own, buy, equip", CosmeticsRules);
        Run("Cosmetics: save round trip and bad data", CosmeticsSave);
        Run("Character look: pick, reset, save, bad data", CharacterLookRules);
        Run("Outfit parts: mix, robes, tools, save", OutfitMixRules);
        Run("Outfit parts' art: all there, put together as drawn", OutfitPartArt);
        Run("Colour scheme: free wheel picks, presets, save, contrast", ThemeColorRules);
        Run("Colour scheme: v16 paid themes are refunded and become colours", FreeThemesMigration);
        Run("Cosmetics: v26 button looks are refunded, the worn outfit and weapon kept", ButtonLooksMigration);
        Run("Colour scheme: generated USS is current", ThemeColorsUss);
        Run("Gear: equip, swap, unequip, requirements", GearEquip);
        Run("Gear: pocket items fill either pocket", GearPockets);
        Run("Gear sets: each skill wears its own loadout, switched on start", GearSetsPerSkill);
        Run("Gear sets: what a set holds, worn or not", GearSetsHold);
        Run("Gear sets: three loadouts, saved slots, save round trip, old saves", GearSetsLoadouts);
        Run("Gear sets: three loadouts per combat style, weapons kept to their style, old Combat set split", LoadoutsPerStyle);
        Run("Skilling outfits: shop, three slots as one item, XP, gear sets", SkillingOutfits);
        Run("Skill gloves: level 99 shop, gloves slot of their set, a perk each", SkillGlovesRules);
        Run("Skilling jewellery: every trade covered, speed and XP, any gear set", SkillingJewellery);
        Run("Gear: bonuses change combat", GearCombat);
        Run("Gear: smithed in every metal, monsters drop it, saves", GearContent);
        Run("Metal tiers: ore, bar, gear and tools, each tier above the last", MetalTiers);
        Run("Aurorite: the gear-only metal of tier 9 (plate at 80, Smithing to 90)", AuroriteTier);
        Run("Astral Rift: the endgame area and gear worn at 90 in every style", AstralRift);
        Run("Gear ladder: plate, leather, robes, bows and staves every 10 levels, the same bonus steps", GearLadder);
        Run("Gear: the leather tiers, their hides and who drops them", LeatherTiersAndHides);
        Run("Gear: the robe tiers, their fabrics and where each comes from", RobeTiersAndFabrics);
        Run("Gear: a wood for every tier of bow and staff, all from skilling", WoodWeaponTiers);
        Run("Gear: every armour set has gloves and boots, its defence split five ways", SetsHaveGlovesAndBoots);
        Run("Food: fish ladder from Fishing through Cooking", FoodLadder);
        Run("Late monsters: beatable with the matching gear and food", LateMonsters);
        Run("Totems: pockets, bonus, charges, stack, swap, placeholder, save", TotemRules);
        Run("Totems: v9 active totems become pockets", PocketMigration);
        Run("Totems: one per wood, logs + feathers/bones + the wood's gem, better wood better totem", TotemWoodRules);
        Run("Saves: v21 tiered totems become their wood's one totem", MigrateV21Totems);
        Run("Overtime: needs workers, cost, speed, runs down only while training, cap, save", OvertimeRules);
        Run("Temp worker: from Practitioner, cost, x2 items not XP, runs down while training, cap, save, ticks, hire refunds", TempWorkerRules);
        Run("Foreman: shop, assign, 25% rate, no XP, rests while you train, overtime, ticks, save, offline", ForemanRules);
        Run("Crafting: every sell-only item now has a use; jewellery slots", CraftingUses);
        Run("Gems: a rock, a ring and a use each", GemRules);
        Run("Fletching: stringing bows and making arrows earns coins", FletchingProfit);
        Run("Cooking: meals sell for well above their ingredients", CookingMealsProfit);
        Run("Crafting: wool spins into thread", WoolSpinsThread);
        Run("XP rate and time to next level", XpRateToLevel);
        Run("Saves: v5 drops the old nest-searching node", MigrateV5NestNode);
        Run("Saves: v17 renames mastery to proficiency", MigrateV17Proficiency);
        Run("Saves: v18 drops the retired Sapphire Geode", MigrateV18Geode);
        Run("Saves: v29 moves each leather piece to its tier's new set; hides stay", MigrateV29Leather);
        Run("Saves: v30 renames each robe to its tier's new set", MigrateV30Robes);
        Run("Saves: v31 moves each replaced set and its material to its tier's new one", MigrateV31Sets);
        Run("Saves: v32 renames Hunter's Crocskin Boots to Mirecroc Boots", MigrateV32Mirecroc);
        Run("Saves: v33 rank items claim their rank, or make it free; spares pay out; their recipes go", MigrateV33RankItems);
        Run("Saves: v34 parchment moves from Inscription to Cartography", MigrateV34Parchment);
        Run("Saves: v19 turns bought Golden Rams into Bison, Cloud Sheep into Golden Rams", MigrateV19Rams);
        Run("Save: v22 Cartography tools become spyglasses", MigrateV22Spyglass);
        Run("Saves: v20 moves the nail recipes to Smithing", MigrateV20Nails);
        Run("Inscription: bark tiers; basic glyphs take any bark, Silverbark binds combinations; old saves", InscriptionBark);
        Run("Spells: a staff casts with glyphs; out of glyphs, the fight stops", GlyphSpells);
        Run("Arrows: a bow fires the best arrow you have; out of arrows, the fight stops", BowArrows);
        Run("Training supplies: rations, training ammo and gear below tier 1, bought in the shop", TrainingSupplies);
        Run("Tier 0 weapons: one-of-a-kind dummy drops that need no ammo and hit weaker", TierZeroWeapons);
        Run("Combat supplies: every monster drops arrows and glyphs for its level", CombatSupplies);

        Run("Combat styles: the weapon picks Melee, Archery or Sorcery", CombatStyles);
        Run("Combat styles: bows and staves in every wood", StyleWeapons);
        Run("Combat stances: speed, damage, defence, counters, slowed enemies; picking a style", CombatStances);
        Run("Abilities: proficiency, unlocks, slots, rotation order, save", AbilitiesRules);
        Run("Abilities: cooldowns, stun, bleed, riposte in a fight; only the style's own", AbilitiesInCombat);
        Run("Abilities: Archery and Sorcery (sure hit, mark, haste, ward, drain, ammo use)", RangedMagicAbilities);
        Run("Foraging: flax becomes bowstrings, which string every bow", ForagingFlax);
        Run("Farming: Sift Weeds gives a seed you can plant, 25% a sift, higher crops rarer", SiftWeeds);
        Run("Farming: the compost bin turns junk into compost; a composted plot gives 25% more", FarmCompost);
        Run("Cooking: dishes burn less with level and proficiency; Burnt Food", CookingBurns);
        Run("Farming: the Charcoal Patch grows burnt food and now and then the Smoke Ring, which makes Cooking burn less", SmokeRing);
        Run("Cooking: Butchery turns animals into meat, sometimes double", Butchering);
        Run("Foraging: junk instead of the plant, fading out with proficiency; loot shows it", ForagingJunk);
        Run("Style armour: plate Melee, leather Archery, robes Sorcery; bonuses only with their style", StyleArmour);
        Run("Skill trees: points, ranks, requirements, reset, save", SkillTreeRules);
        Run("Skill trees: bonuses change combat, only for the style in use", SkillTreeCombat);
        Run("Skill trees: Archery's and Sorcery's side node saves ammo, up to 90% with the gear", SkillTreeSavesAmmo);
        Run("Music slots: menu, gameplay, combat, per skill", MusicSlots);
        Run("Menu sounds: every clip is there, one per press", MenuSounds);
        Run("Quests: requirements, steps in order, quest nodes and boss only on their step, XP, rewards", QuestFlow);
        Run("Quests: offline node steps, save round trip, choices change rewards and lines", QuestOfflineSaveChoice);
        Run("Quests: The Hen Thief is done by a brand-new player in minutes", HenThiefNewPlayer);
        Run("Quests: The Hollow Star, the Astral Rift's endgame quest, start to finish (both choices)", HollowStarQuest);
        Run("Quests: Beyond the Tear, named by Hale, opens with the Astral Rift; the Titan, the Reaper; live stats in lines", BeyondTheTearQuest);
        Run("Quests: every reward line has its item, skill or node (its icon) and the text the wiki shows", QuestRewardLines);
        Run("Tutorial: a new profile plays First Day start to finish; steps open the sidebar and pay", TutorialPlaythrough);
        Run("Tutorial: Skip opens everything, pays nothing", TutorialSkip);
        Run("Tutorial: a new profile gets Hale's offer first; accept starts it, decline skips; item rewards", TutorialOffer);
        Run("Tutorial: collect only what a step needs; the first shrimp burns, the rest don't; unused nodes hidden", TutorialCollectOnly);
        Run("Tutorial: save round trip, offline steps, old saves load finished", TutorialSaveAndOffline);
        Run("Tutorial: one-time tips are due once, saved, and quiet during the tutorial", TutorialTips);
        Run("Tutorial: the guide points at the next open goal, one at a time", TutorialGuide);
        Run("UI tour: offered once when First Day ends, finished or skipped", UiTourOffer);
        Run("ItemGained fires for gains, not moves", ItemGainedEvent);
        Run("Ranks: Sailing's career, apprentice to master; only a master hires; save", SailingRanks);
        Run("Ranks: every trade has a career; bought at 40 and 60; old saves seeded", Careers);
        Run("Ranks: Validate catches a broken career", RanksValidate);
        Run("Ranks: the shop says what each rank does; what it sells is no item", RankShelf);
        Run("Exchange: buying then selling back never makes coins; big trades move their own price", ExchangeNoArbitrage);
        Run("Exchange: turning the clock back can't bring back an old price", ExchangeClockBack);
        Run("Offline: idle time still restocks the Exchange and fades pressure", OfflineIdleExchange);
        Run("Offline: a clock that was wrongly far ahead costs at most the cap, once", ClockWrongAhead);
        Run("Saves stamp the time actually ticked, so unticked time is owed", SaveStampsTicked);
        Run("Foremen: combat with a foreman's food gives the same result for any tick size", ForemanCombatTickSize);
        Run("Foremen: a foreman feeding a recipe gives the same result for any tick size", ForemanRecipeTickSize);
        Run("Profiles: a copied save file is its own profile and can be deleted", ProfileCopiedFile);
        Run("Profiles: load survives an unreadable main file and a failed index write", ProfileLoadFailures);
        Run("Profiles: long names don't split an emoji; bank counts saturate", NamesAndBankLimits);
        Run("Combat: one big tick == many small ones, for several fights", CombatTickSize);
        Run("Completion: an item only the other quest answer gives leaves the log", CompletionMissedChoice);
        Run("Searching many items banks each item once", SearchManyOnce);
        Run("Offline: daily tasks done while away are in the report", OfflineDailies);
        Run("Validate: talent tree layout and speed upgrade values", ValidateTreesAndSpeed);
        Run("Pets: chance follows real time per action, not the node's base time", PetRealTime);
        Run("Daily task sizes ignore overtime", DailiesIgnoreOvertime);
        Run("A click skips at most 1 second", ClickSkipsAtMostOneSecond);
        Run("Quest nodes ignore the shop's keep and double chances, and give a little loot", QuestNodesNoShopChances);
        Run("Infinite dev resources can't equip (and so duplicate) an unowned item", DevEquipNoDupe);
        Run("Saves list NaN fields they had to write as 0", SaveReportsNonFinite);
        Run("Shop: know-how is never flagged NEW", KnowhowNotNew);
        Run("Shop: every combat style has Training", StyleTraining);
        Run("Shop: loaded upgrades are capped to the shop", UpgradesNormalizedOnLoad);
        Run("Shop: cached action times follow every change (StatVersion)", ActionSecondsCacheFollowsChanges);
        Run("Equip best never arms empty hands with a weapon it has no ammo for", EquipBestNeedsAmmo);
        Run("Combat: clicked attacks add no pet or wish orb time", CombatClicksNoPetTime);
        Run("Offline: the report's stop reason matches its stop time", OfflineFirstStop);
        Run("Offline: overtime, temp workers, blessings and quest steps are small news", OfflineNotes);
        Run("Offline: a Soul Ward used is news, not a Mark", OfflineSoulWard);
        Run("Offline: new abilities and rotation slots are small news", OfflineAbilities);
        Run("Offline: finding the shack is in the report", OfflineShack);
        Run("Slayer: posters within reach, once there's something to hunt; dungeons from level 20", SlayerBoard);
        Run("Slayer: kills on the poster, points, the next poster, picking, swapping, offline", SlayerTasks);
        Run("Slayer: fresh posters, tearing down, the charm and the outfit", SlayerShop);
        Run("Slayer: why a poster's target is wanted", SlayerWhy);
        Run("Slayer: save round trip, older saves, unknown targets", SlayerSave);
        Run("Dungeons: opened on the map, fights in order, boss, chests, leaving and falling", DungeonRuns);
        Run("Dungeons: Slayer tasks there, saved mid-run, offline the same", DungeonTaskAndSave);
        Run("Dungeons: queued by runs", DungeonQueue);
        Run("Dungeons: an hour at its level in its tier's plate lives, no armour dies", DungeonHour);
        Run("Reaper: dying in gear, he waits for a piece of it", ReaperTakesGear);
        Run("Reaper: buying an item back from his Keep", ReaperKeepToll);
        Run("Reaper: dying with nothing on leaves his Mark", ReaperMark);
        Run("Reaper: offered items gone, he settles for the Mark", ReaperOfferGone);
        Run("Reaper's Hall: souls by armour tier once Beyond the Tear is done (offline too); selling them", HallSouls);
        Run("Reaper's Hall: the Hunger, Borrowed Time, too few souls", HallBoons);
        Run("Reaper's Hall: the Soul Ward spares a death; his Keep bought back in souls", HallWardAndKeep);
        Run("Reaper's Hall: Mark for Death doubles rare drops for 100 kills", HallMark);
        Run("Reaper's Hall: relics (scythe, Gravecloth, Grave Edges, Lantern Shade)", HallRelics);
        Run("Reaper's Hall: save round trip, older saves", HallSave);
        Run("Reaper's Hall: dev tools open it and add souls", HallDev);
        Run("Trading Post: a stall per skill, its goods, every tier for sale", TradingPostStalls);
        Run("Trading Post: nothing can be bought and sold back at a profit", TradingPostNoProfitLoop);
        Run("Trading Post: buying this restock's stock; restocks 4 hours on; saved", TradingPostBuy);
        Run("Trading Post: every 4 hours each stall offers a new third of its goods", TradingPostRotation);
        Run("Trading Post: stalls pay +25% at Practitioner, +50% at Master", TradingPostSell);
        Run("Trading Post: Sell all sells a stall's goods, but not locked items or your combat food", TradingPostSellAll);
        Run("Trading Post: exploring its point of interest on the map opens it", TradingPostFoundOnTheMap);
        Run("Trading Post: the dev tool opens it", TradingPostDev);
        Run("Reaper: saved, and waiting after an offline death", ReaperSavedAndOffline);
        Run("Dev: instant death and instant Stature knockout", DevInstantDeaths);
        Run("Mining: new rocks every 20 levels or less, up to 99", MiningReaches99);
        Run("Skills: overall proficiency: 400h of work spread over every node, the same in every skill", SkillProficiency);
        Run("Quests: each finished quest adds its Questing proficiency, which unlocks Questing XP", QuestProficiency);
        Run("Skills: overall proficiency unlocks add xp, speed and extra resource", SkillProficiencyUnlocks);
        Run("Cooking: dishes up to 99, each heals more, and uses every ingredient", CookingReaches99);
        Run("Farming: a tier of plots per rank; choose a crop your level allows, plant its seed, harvest by hand; unlock plots; trees regrow", FarmPlotsGrow);
        Run("Farming: time trained counts once while you do a chore and crops grow", FarmTimeCountsOnce);
        Run("Farming: farmhands harvest from the far end, offline the same as online", FarmFarmhands);
        Run("Farming: saves, gloves, and no foreman, overtime or dailies", FarmExtras);
        Run("Farming: old saves fill the field, farmhands replant, seeds are loot", FarmSeeds);
        Run("Husbandry: place animals from stock; tending raises a need slowly (feed costs a crop), maxes it until the harvest for more produce", PensPlaceAndCare);
        Run("Husbandry: an animal put back keeps its needs", PensKeepNeeds);
        Run("Husbandry: needs fall, harvests every 10 minutes at the pen's happiness, empty slots don't count", PensHarvest);
        Run("Husbandry: the part of an item a harvest leaves over goes into the next; the Golden Fleece grows over many", PensCarryOver);
        Run("Husbandry: pens are saved, offline matches online, gloves slow the fall", PensSaveAndOffline);
        Run("Husbandry: a round tends every animal, the unhappiest first; saved, offline and in the queue", PensRound);
        Run("Husbandry: a round twice a day keeps a pen two thirds productive, and five plots feed any pen", PensFitADay);
        Run("Husbandry: unhappy animals are news once: a toast, the Welcome back report, a notification", PensUnhappyNews);
        Run("Husbandry: the breeding pen: a pair of one kind has a baby every 4 to 12 hours (free), now and then a rare", PensBreeding);
        Run("Husbandry: tending spends no overtime, pen time counts once, no Train daily, pen harvests get no totem bonus", PensFairShare);
        Run("Hunter: every beast has a bait and a land, new beasts every 20 levels or less, up to 99", HunterBeasts);
        Run("Hunter: bait is off until ticked, makes your catches 20% quicker, one lasts 5", BaitSpeed);
        Run("Hunter: out of bait, the box stays ticked and picks up again", BaitRunsOut);
        Run("Hunter: bait gives the same offline as online, and is saved", BaitOfflineAndSaved);
        Run("Hunter: trappers don't use bait, and pets don't come quicker for it", BaitIsYours);
        Run("Hunter: musk does for a herb, fur for cotton; keen gloves; bait kept by Sell all", HunterMaterialsAndGloves);
        Run("Hunter: horn weapons save arrows and glyphs", HornWeaponsSaveAmmo);
        Run("Hunter: barbed arrows bleed; pick which arrow you fire", BarbedArrows);
        Run("Hunter: rare finds, one a beast", RareFinds);
        Run("Hunter: capes, boots and gloves, one effect each", HunterGearPieces);
        Run("Hunter: three armour sets, a bonus for all three pieces", HunterArmourSets);
        Run("Hunter: a set's bonus in fights", ArmourSetsInFights);
        Run("Hunter: a set does the same away", ArmourSetsAway);
        Run("Hunter: what the capes, boots and gloves do in a fight", GearEffectsInFights);
        Run("Hunter: gear effects are the same away as watched", GearEffectsAway);
        Run("Dailies never ask for recipes that take days to gather for", DailiesSkipBigJobs);
        Run("Hunter: every beast has its land, trap scene and backdrop", HunterArt);
        Run("Fishing: new spots every 20 levels or less, up to 99, and Cooking cooks every catch", FishingReaches99);

        Console.WriteLine(failed == 0 ? "PASS " + passed + " checks" : "FAIL " + failed + " (" + passed + " passed)");
        return failed == 0 ? 0 : 1;
    }

    static void Run(string name, Action test)
    {
        current = name;
        try { test(); }
        catch (Exception e) { failed++; Console.WriteLine("FAIL " + name + ": " + e.GetType().Name + " " + e.Message + "\n" + e.StackTrace); }
    }

    static void Check(bool ok, string what)
    {
        if (ok) passed++;
        else { failed++; Console.WriteLine("FAIL " + current + ": " + what); }
    }

    static readonly DateTime T0 = new DateTime(2026, 1, 1, 12, 0, 0, DateTimeKind.Utc);

    static GameContent content = ContentDb.CreateDefault();

    static Game NewGame(int seed = 1, bool masters = true)
    {
        // Every area open and every skill at Master rank, so tests can fight, train and hire anything;
        // AreasOpenInOrder and the Ranks tests cover the locks (pass masters: false).
        var g = new Game(content, GameState.CreateNew("p1", "Test", T0), new SystemRng(seed));
        g.DevOpenAllAreas();
        g.DevClaimShack(); // Construction learned and the house repaired; the Shack tests cover the locks
        if (masters) AllMasters(g);
        return g;
    }

    /// <summary>Fight this monster: a dungeon's by a run of its dungeon (from the fight it is met at).</summary>
    static bool StartFight(Game g, MonsterDef m, out string why)
    {
        var d = content.DungeonOf(m.Id);
        if (d == null) return g.StartCombat(m.Id, out why);
        g.DevOpenDungeons();
        if (m.Id == d.BossId) g.DevSetLevel(SkillIds.Slayer, Math.Max(g.State.Level(SkillIds.Slayer), d.BossSlayerLevel));
        return g.StartDungeon(d.Id, out why);
    }

    static void AllMasters(Game g)
    {
        foreach (var sk in g.Content.SkillList) if (sk.HasRanks) g.State.Ranks[sk.Id] = sk.Ranks.Count - 1;
    }

    // ---------------------------------------------------------------

    static string TipText(WikiPage tip)
    {
        var lines = new List<string>();
        foreach (var sec in tip.Sections) foreach (var l in sec.Lines) lines.Add(sec.Title + "|" + l.Label + "|" + l.Value);
        return string.Join("\n", lines.ToArray());
    }

    /// <summary>Always rolls 0: every chance succeeds (pets drop on the first roll).</summary>
    sealed class LuckyRng : IRng
    {
        public double NextDouble() { return 0; }
        public int Range(int a, int b) { return a; }
    }

    static WikiEntry First(Wiki w, string q) { var r = w.Search(q); return r.Count > 0 ? r[0] : null; }

    /// <summary>Rolls fixed values: NextDouble always returns Value, Range returns its max.</summary>
    sealed class FixedRng : IRng
    {
        public double Value;
        public double NextDouble() { return Value; }
        public int Range(int a, int b) { return b; }
    }

    /// <summary>
    /// The README "Adding content" rules that need files or a running game: sounds, wiki, hover cards,
    /// completion log, achievement icons, saves, and that every node and monster can actually be played.
    /// </summary>
    const string Lantern = "lantern_in_the_reeds";

    /// <summary>A player who meets The Lantern in the Reeds' requirements, with food and the materials its steps use.</summary>
    static Game QuestReady(int seed = 1)
    {
        var g = NewGame(seed);
        foreach (var r in content.Quest(Lantern).Requires)
            if (r.Kind == RequirementKind.Skill) g.DevSetLevel(r.Id, r.Level);
        // Combat 60: every style and Hitpoints at 60.
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, 60);
        g.DevGive("bark_silver", 300);
        g.DevGive("sapphire", 2);
        g.DevGive("glyph_smoke", 20);
        g.DevGive("moonray", 500);
        g.SetFood("moonray");
        return g;
    }

    /// <summary>A time when the item is in supply and its market multiplier is at least minMult.</summary>
    static DateTime MarketTime(string itemId, double minMult)
    {
        var t = T0;
        while (Exchange.ShortageEnds(itemId, t) != null || Exchange.Multiplier(itemId, t) < minMult) t = t.AddMinutes(20);
        return t;
    }

    /// <summary>A game with a monster that kills a level 1 player within seconds.</summary>
    static Game DeathGame(int seed = 3)
    {
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "dragon", Name = "Dragon", Hitpoints = 100000, MaxHit = 500, AttackLevel = 99, AttackSeconds = 1 });
        return new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(seed));
    }
}
