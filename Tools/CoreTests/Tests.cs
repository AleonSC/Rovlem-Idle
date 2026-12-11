using System;
using System.Collections.Generic;
using System.IO;
using Rovlem;
using Rovlem.Save;
using Rovlem.Util;

// Plain console tests for Assets/Scripts/Core (no Unity). Run: Tools/CoreTests/run.sh
static class Tests
{
    static int passed, failed;
    static string current;

    static bool updateShipped;

    static int Main(string[] args)
    {
        updateShipped = Array.IndexOf(args, "--update-shipped") >= 0;
        Run("XpTable", XpCurve);
        Run("Bank", BankBasics);
        Run("Json round trip", JsonRoundTrip);
        Run("Content validates", ContentValidates);
        Run("Woodcutting gathers into bank", Woodcutting);
        Run("Level requirement blocks node", LevelRequirement);
        Run("Smithing uses mining output and stops when out", SmithingChain);
        Run("Smithing recipes are grouped by metal", SmithingGroups);
        Run("Fishing spots are grouped by body of water", FishingGroups);
        Run("Crafting recipes are grouped by kind; crude weapons at level 1", CraftingGroups);
        Run("Mastery speeds up actions", MasterySpeed);
        Run("Active click speeds up an action", ActiveClick);
        Run("Combat kills, loots and trains", CombatIdle);
        Run("Combat death stops the fight", CombatDeath);
        Run("Combat level: every style and Hitpoints count", CombatLevelFormula);
        Run("Gear: style armour needs its own style", StyleArmourNeedsOwnStyle);
        Run("Combat level: a monster at your level is never Deadly", MonsterLevelMatchesPlayer);
        Run("Save round trip", SaveRoundTrip);
        Run("Newer save version is refused", NewerVersion);
        Run("Profiles: create/list/load/delete", Profiles);
        Run("Profiles: slot limit", ProfileLimit);
        Run("Profiles: top skills in the summary", ProfileTopSkills);
        Run("Profiles: activity ids in the summary", ProfileActivityIds);
        Run("Profiles: export and import", ProfileExportImport);
        Run("Profiles: corrupt save falls back to backup", CorruptFallback);
        Run("Profiles: missing index is rebuilt", IndexRebuild);
        Run("Profiles: newer save is never replaced by its backup", NewerSaveKept);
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
        Run("Offline smithing stops when ores run out", OfflineRunsOut);
        Run("File storage keeps a backup", FileStorage);
        Run("Format helpers", FormatHelpers);
        Run("Daily tasks and streaks", DailyTasks);
        Run("Daily: a clock set back can't re-roll tasks", DailyClockBack);
        Run("Profiles: rename isn't a load", RenameKeepsLastPlayed);
        Run("Audit helpers: bank value, queue problem, slots, hp text", AuditHelpers);
        Run("Auto-eat raises FoodEaten", FoodEatenEvent);
        Run("Fights left on food estimate", FoodFightsEstimate);
        Run("Melee Training: faster swings", MeleeTraining);
        Run("Stats history for graphs", StatsHistory);
        Run("Wiki: item tooltips", ItemTips);
        Run("Wiki: node, monster and pet tooltips", OtherTips);
        Run("Selling items", Selling);
        Run("Exchange: goods, prices, trades, pressure", ExchangeTrading);
        Run("Exchange: capped stock, restock, shortages", ExchangeStock);
        Run("All content has art", ContentArt);
        Run("USS: themes, categories, no hard-coded colours", UssColours);
        Run("Statistics count actions, items, combat", StatsCounting);
        Run("Completion log", CompletionLog);
        Run("Pets: drop, bonus, never twice", PetsDrop);
        Run("Pets: rate and combat drops", PetRates);
        Run("Wish orbs: rare on any action, one of each", WishOrbs);
        Run("Pets drop offline", PetsOffline);
        Run("Save: stats and pets round trip", SaveStatsPets);
        Run("Save: v1 migrates and seeds the logs", MigrateV1);
        Run("Hitpoints starts at 1, 100 HP a level", HitpointsStartAndMaxHp);
        Run("Shop: buy rules and costs", ShopBuy);
        Run("Shop: workers, tools, know-how speed skills", ShopSpeed);
        Run("Shop: upgrades save and work offline", ShopSaveOffline);
        Run("Shop: five tools stack to +50%, five workers", ShopToolsAndWorkersMax);
        Run("Shop: thrift and surplus for processing skills", ShopProcessingUpgrades);
        Run("Wiki: search", WikiSearch);
        Run("Wiki: pages", WikiPages);
        Run("Wiki: node page chips, current and base rows", WikiNodeLayout);
        Run("Dev tool: spawn items", DevSpawn);
        Run("Dev tool: infinite resources", DevInfinite);
        Run("Dev tool: max and reset skill levels and ranks", DevLevels);
        Run("Thieving: success chance", TheftChance);
        Run("Thieving: loot rarity", TheftLoot);
        Run("Thieving: loot, stun, damage, knock-out", TheftPlay);
        Run("Thieving: hit range leans low with mastery", TheftHitRange);
        Run("Thieving offline", TheftOffline);
        Run("Thieving: Stature and teas", StatureTeas);
        Run("Queue: steps run in order", QueueSteps);
        Run("Queue: skip, pause, save, offline", QueueMore);
        Run("Achievements: unlock, reward once, save", AchievementsUnlock);
        Run("Bank: lock and sell all unlocked", BankLockSell);
        Run("Shop: new items in the Sell tab", SellNewItems);
        Run("Bank: new items", BankNewItems);
        Run("Bank: custom tabs", BankCustomTabs);
        Run("Bank: slot order and placeholders", BankSlotsAndPlaceholders);
        Run("Loop: every product feeds something", LoopUses);
        Run("Queue: big ticks match small ticks", QueueTickSize);
        Run("Queue: edit limits through Game", QueueEdit);
        Run("Queue: 24 hours in total", QueueDay);
        Run("Queue: warns when the early stop won't fit", QueueStopWarning);
        Run("Save: v2 queue gets times", MigrateV2Queue);
        Run("Save: real v1 and v2 saves load", RealOldSaves);
        Run("Combat: kill count per fight, food and style", CombatSettings);
        Run("Play time counts live play only", PlayTime);
        Run("Content: every system covers every definition", ContentWiredIn);
        Run("Content: a bare new skill/item is rejected", ContentRulesCatchGaps);
        Run("Content: shipped ids are never renamed or removed", ShippedIds);
        Run("Cosmetics: own, buy, equip", CosmeticsRules);
        Run("Cosmetics: save round trip and bad data", CosmeticsSave);
        Run("Gear: equip, swap, unequip, requirements", GearEquip);
        Run("Gear: pocket items fill either pocket", GearPockets);
        Run("Gear sets: each skill wears its own loadout, switched on start", GearSetsPerSkill);
        Run("Gear sets: three loadouts, saved slots, save round trip, old saves", GearSetsLoadouts);
        Run("Skilling outfits: shop, three slots as one item, XP, gear sets", SkillingOutfits);
        Run("Skill gloves: level 99 shop, gloves slot of their set, a perk each", SkillGlovesRules);
        Run("Gear: bonuses change combat", GearCombat);
        Run("Gear: smithed in every metal, monsters drop it, saves", GearContent);
        Run("Metal tiers: ore, bar, gear and tools, each tier above the last", MetalTiers);
        Run("Food: fish ladder from Fishing through Cooking", FoodLadder);
        Run("Late monsters: beatable with the matching gear and food", LateMonsters);
        Run("Totems: pockets, bonus, charges, stack, swap, placeholder, save", TotemRules);
        Run("Totems: v9 active totems become pockets", PocketMigration);
        Run("Totems: tiers I-V, each carved from the one below", TotemTierRules);
        Run("Overtime: needs workers, cost, speed, runs down only while training, cap, save", OvertimeRules);
        Run("Foreman: shop, assign, 25% rate, no XP, rests while you train, overtime, ticks, save, offline", ForemanRules);
        Run("Crafting: every sell-only item now has a use; jewellery slots", CraftingUses);
        Run("Gems: a rock, a ring and a use each", GemRules);
        Run("Fletching: stringing bows and making arrows earns coins", FletchingProfit);
        Run("XP rate and time to next level", XpRateToLevel);
        Run("Saves: v5 drops the old nest-searching node", MigrateV5NestNode);
        Run("Inscription: bark tiers; basic glyphs take any bark, Silverbark binds combinations; old saves", InscriptionBark);
        Run("Spells: a staff casts with glyphs; out of glyphs, the fight stops", GlyphSpells);
        Run("Arrows: a bow fires the best arrow you have; out of arrows, the fight stops", BowArrows);

        Run("Combat styles: the weapon picks Melee, Ranged or Magic", CombatStyles);
        Run("Combat styles: bows and staves in every wood", StyleWeapons);
        Run("Combat stances: speed, damage, defence, counters, slowed enemies; picking a style", CombatStances);
        Run("Foraging: flax becomes bowstrings, which string every bow", ForagingFlax);
        Run("Foraging: junk instead of the plant, fading out with mastery; loot shows it", ForagingJunk);
        Run("Style armour: plate Melee, leather Ranged, robes Magic; bonuses only with their style", StyleArmour);
        Run("Skill trees: points, ranks, requirements, reset, save", SkillTreeRules);
        Run("Skill trees: bonuses change combat, only for the style in use", SkillTreeCombat);
        Run("Music slots: menu, gameplay, combat, per skill", MusicSlots);
        Run("Quests: requirements, steps in order, quest nodes and boss only on their step, XP, rewards", QuestFlow);
        Run("Quests: offline node steps, save round trip, choices change rewards and lines", QuestOfflineSaveChoice);
        Run("Quests: The Hen Thief is done by a brand-new player in minutes", HenThiefNewPlayer);
        Run("ItemGained fires for gains, not moves", ItemGainedEvent);
        Run("Ranks: Sailing's career, apprentice to master; only a master hires; save", SailingRanks);
        Run("Ranks: every trade has a career; workplace, guild fee, old saves seeded", Careers);
        Run("Ranks: Validate catches a broken career", RanksValidate);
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
        Run("Quest nodes ignore the shop's keep and double chances", QuestNodesNoShopChances);
        Run("Infinite dev resources can't equip (and so duplicate) an unowned item", DevEquipNoDupe);
        Run("Saves list NaN fields they had to write as 0", SaveReportsNonFinite);
        Run("Shop: know-how is never flagged NEW", KnowhowNotNew);
        Run("Shop: every combat style has Training", StyleTraining);
        Run("Shop: loaded upgrades are capped to the shop", UpgradesNormalizedOnLoad);
        Run("Equip best never arms empty hands with a weapon it has no ammo for", EquipBestNeedsAmmo);
        Run("Combat: clicked attacks add no pet or wish orb time", CombatClicksNoPetTime);
        Run("Offline: the report's stop reason matches its stop time", OfflineFirstStop);
        Run("Reaper: dying in gear, he waits for a piece of it", ReaperTakesGear);
        Run("Reaper: buying an item back from his Keep", ReaperKeepToll);
        Run("Reaper: dying with nothing on leaves his Mark", ReaperMark);
        Run("Reaper: offered items gone, he settles for the Mark", ReaperOfferGone);
        Run("Reaper: saved, and waiting after an offline death", ReaperSavedAndOffline);
        Run("Dev: instant death and instant Stature knockout", DevInstantDeaths);
        Run("Mining: new rocks every 20 levels or less, up to 99", MiningReaches99);
        Run("Cooking: dishes up to 99, each heals more, and uses every ingredient", CookingReaches99);
        Run("Farming: plots grow on their own, wait ripe and are harvested by hand", FarmPlotsGrow);
        Run("Farming: farmhands harvest from the far end, offline the same as online", FarmFarmhands);
        Run("Farming: saves, gloves, and no foreman, overtime or dailies", FarmExtras);
        Run("Fishing: new spots every 20 levels or less, up to 99, and Cooking cooks every catch", FishingReaches99);

        Console.WriteLine(failed == 0 ? "PASS " + passed + " checks" : "FAIL " + failed + " (" + passed + " passed)");
        return failed == 0 ? 0 : 1;
    }

    static void FarmPlotsGrow()
    {
        var g = NewGame();
        var potato = content.Node("farming", "potato_patch");
        var onion = content.Node("farming", "onion_patch");
        double grow = g.ActionSeconds(potato);
        Check(g.PlotOpen(potato) && !g.PlotOpen(onion), "level 1 opens the first plot only");
        g.Tick(grow / 2);
        Check(Math.Abs(g.PlotProgress01(potato) - 0.5) < 1e-6 && !g.PlotRipe(potato), "half grown: " + g.PlotProgress01(potato));
        Check(g.PlotGrown(onion) == 0, "a locked plot doesn't grow");
        string why;
        Check(!g.Harvest("farming", potato.Id, out why) && why.Contains("still growing"), "can't harvest while growing: " + why);
        g.Tick(grow * 10);
        Check(g.PlotRipe(potato) && g.PlotGrown(potato) == grow, "ripe, and waits there");
        Check(g.State.Stats.Get(Stat.SkillSeconds("farming")) > grow, "time trained counts the field growing");
        bool heard = false;
        g.ActionCompleted += info => { if (info.NodeId == potato.Id && !info.Farmhand) heard = true; };
        double xp = g.State.Skill("farming").Xp;
        Check(g.Harvest("farming", potato.Id, out why), "harvest: " + why);
        long got = g.State.Bank.Count("potato");
        Check(got >= 4 && got <= 12, "4-6 potatoes (doubled at most): " + got);
        Check(g.State.Skill("farming").Xp - xp == potato.Xp, "a harvest's xp");
        Check(heard && g.State.Stats.Get(Stat.NodeActions(potato.Id)) == 1, "counts as one action");
        Check(g.PlotGrown(potato) == 0 && !g.PlotRipe(potato), "replanted");
        Check(!g.StartSkill("farming", potato.Id, out why), "plots aren't started like nodes: " + why);
        g.State.Skill("farming").Xp = XpTable.XpForLevel(10);
        g.Tick(g.ActionSeconds(onion) + 1);
        Check(g.HarvestAll("farming") == 2, "harvest all takes both ripe plots");
    }

    static void FarmFarmhands()
    {
        Func<Game> make = () =>
        {
            var g = NewGame();
            g.State.Skill("farming").Xp = XpTable.XpForLevel(10);
            g.State.Ranks["farming"] = 2;
            g.State.Upgrades["farming_worker2"] = 1;
            return g;
        };
        var potato = content.Node("farming", "potato_patch");
        var onion = content.Node("farming", "onion_patch");
        var a = make();
        a.State.Skill("farming").Xp = XpTable.XpForLevel(99); // every plot open: no new one opens while it runs
        Check(a.Boosts("farming").Hired == 1, "one farmhand hired: " + a.Boosts("farming").Hired);
        var starwheat = content.Node("farming", "starwheat_field");
        Check(a.FarmhandAt(starwheat) == 0 && a.FarmhandAt(onion) == -1, "the first farmhand takes the last open plot");
        Check(a.ActionSeconds(onion) == make().ActionSeconds(onion), "hiring doesn't change grow time");
        double hours = 48 * 3600;
        a.Tick(hours);
        var b = make();
        b.State.Skill("farming").Xp = XpTable.XpForLevel(99);
        for (int i = 0; i < 3600; i++) b.Tick(hours / 3600);
        double na = a.State.Stats.Get(Stat.NodeActions(starwheat.Id)), nb = b.State.Stats.Get(Stat.NodeActions(starwheat.Id));
        Check(na >= 15 && Math.Abs(na - nb) <= 1, "farmhand harvests: one big tick " + na + " vs small ticks " + nb);
        Check(a.State.Stats.Get(Stat.NodeActions(potato.Id)) == 0 && a.PlotRipe(potato), "your own plot waits for you");
        Check(a.State.Bank.Count("starwheat") >= na * 3, "the farmhand's crop goes to the bank");
        var c = make();
        Check(c.FarmhandAt(onion) == 0 && c.FarmhandAt(potato) == -1, "at level 10 the farmhand works the onions");
        c.State.Skill("farming").Xp = XpTable.XpForLevel(15);
        var cabbage = content.Node("farming", "cabbage_patch");
        Check(c.FarmhandAt(cabbage) == 0 && c.FarmhandAt(onion) == -1, "a new plot at the end: the farmhand moves to it");
    }

    static void FarmExtras()
    {
        var g = NewGame();
        var potato = content.Node("farming", "potato_patch");
        g.Tick(100);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Math.Abs(back.PlotGrown(potato) - 100) < 1e-9, "growth is saved: " + back.PlotGrown(potato));
        Check(g.CanBuyOvertime("farming") != null, "no overtime for crops");
        g.State.Skill("farming").Xp = XpTable.XpForLevel(99);
        g.DevGive("gloves_farming", 1);
        string why;
        Check(g.EquipTo("farming", 0, "gloves_farming", out why), "wear the farmer's gloves in the farming set: " + why);
        double grow = g.ActionSeconds(potato);
        g.Tick(grow);
        Check(g.Harvest("farming", potato.Id, out why), "harvest: " + why);
        Check(Math.Abs(g.PlotGrown(potato) - grow * 0.25) < 1e-6, "gloves: the plot starts 25% grown: " + g.PlotGrown(potato) / grow);
        for (int seed = 0; seed < 30; seed++)
            foreach (var d in Dailies.Generate(g, seed))
                Check(d.SkillId != "farming", "no farming dailies");
    }

    static void CookingReaches99()
    {
        var sk = content.Skill("cooking");
        int top = 0, lastHeal = 0;
        var nodes = new List<NodeDef>(sk.Nodes);
        nodes.Sort((a, b) => a.LevelRequired.CompareTo(b.LevelRequired));
        foreach (var n in nodes)
        {
            top = Math.Max(top, n.LevelRequired);
            if (content.Item(n.Outputs[0].ItemId).Stature > 0) continue; // teas: their own ladder (StatureTeas)
            int heal = content.Item(n.Outputs[0].ItemId).Heal;
            Check(heal > lastHeal, n.Id + " heals more than the dish before it");
            lastHeal = heal;
        }
        Check(top == XpTable.MaxLevel, "a cooking recipe at level 99: top is " + top);
        var g = NewGame();
        g.State.Skill("cooking").Xp = XpTable.XpForLevel(99);
        g.State.Bank.Add("moonray", 3);
        g.State.Bank.Add("glowcap", 3);
        g.State.Bank.Add("sunfruit", 2);
        string why;
        Check(g.StartSkill("cooking", "cook_starfeast", out why), "cook a starfeast: " + why);
        g.Tick(60);
        Check(g.State.Bank.Count("starfeast") == 2, "two feasts from two sunfruit: " + g.State.Bank.Count("starfeast"));
        Check(g.State.Bank.Count("moonray") == 1 && g.State.Bank.Count("glowcap") == 1, "one of each input used per feast");
    }

    static void FishingReaches99()
    {
        var lv = new List<int>();
        foreach (var n in content.Skill("fishing").Nodes) lv.Add(n.LevelRequired);
        lv.Sort();
        Check(lv[lv.Count - 1] == XpTable.MaxLevel, "a fishing spot at level 99: top is " + lv[lv.Count - 1]);
        for (int i = 1; i < lv.Count; i++) Check(lv[i] - lv[i - 1] <= 20, "fishing gap " + lv[i - 1] + " -> " + lv[i]);
        // Every raw fish has a Cooking recipe.
        foreach (var n in content.Skill("fishing").Nodes)
        {
            string raw = n.Outputs[0].ItemId;
            bool cooked = false;
            foreach (var r in content.Skill("cooking").Nodes) if (r.Inputs.Count == 1 && r.Inputs[0].ItemId == raw) cooked = true;
            Check(cooked, raw + " can be cooked");
        }
        var g = NewGame();
        g.State.Skill("fishing").Xp = XpTable.XpForLevel(99);
        string why;
        Check(g.StartSkill("fishing", "spot_leviathan_pool", out why), "fish the leviathan's pool: " + why);
        g.Tick(95);
        Check(g.State.Bank.Count("raw_anglerfish") >= 10, "anglerfish in 95s: " + g.State.Bank.Count("raw_anglerfish"));
    }

    static void MiningReaches99()
    {
        var lv = new List<int>();
        foreach (var n in content.Skill("mining").Nodes) lv.Add(n.LevelRequired);
        lv.Sort();
        Check(lv[lv.Count - 1] == XpTable.MaxLevel, "a mining rock at level 99: top is " + lv[lv.Count - 1]);
        for (int i = 1; i < lv.Count; i++) Check(lv[i] - lv[i - 1] <= 20, "mining gap " + lv[i - 1] + " -> " + lv[i]);
        // The Fallen Star gives the most starsteel ore a second.
        var g = NewGame();
        g.State.Skill("mining").Xp = XpTable.XpForLevel(99);
        string why;
        Check(g.StartSkill("mining", "rock_fallen_star", out why), "mine the fallen star: " + why);
        g.Tick(90);
        long ore = g.State.Bank.Count("ore_starsteel");
        Check(ore >= 15, "fallen star ore in 90s: " + ore);
        Check(g.State.Level("mining") == 99, "still level 99");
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
        if (masters) AllMasters(g);
        return g;
    }

    static void AllMasters(Game g)
    {
        foreach (var sk in g.Content.SkillList) if (sk.HasRanks) g.State.Ranks[sk.Id] = sk.Ranks.Count - 1;
    }

    // ---------------------------------------------------------------

    static void XpCurve()
    {
        Check(XpTable.LevelForXp(0) == 1, "0 xp = level 1");
        Check(XpTable.XpForLevel(2) == 83, "level 2 = 83 xp");
        Check(XpTable.XpForLevel(10) == 1154, "level 10 = 1154 xp");
        Check(XpTable.LevelForXp(1153) == 9 && XpTable.LevelForXp(1154) == 10, "boundary at level 10");
        Check(XpTable.LevelForXp(1e12) == 99, "cap at 99");
        Check(Math.Abs(XpTable.XpForLevel(99) - 13034431) < 1, "level 99 = 13,034,431 xp");
    }

    static void BankBasics()
    {
        var b = new Bank();
        long delta = 0;
        b.Changed += (id, n) => delta += n;
        b.Add("a", 5);
        b.Add("b", 2);
        Check(b.Count("a") == 5 && b.Has("b", 2) && !b.Has("b", 3), "counts");
        Check(!b.TryRemove("a", 6) && b.Count("a") == 5, "can't overdraw");
        Check(b.TryRemove("a", 5) && b.Count("a") == 0 && b.DistinctItems == 1, "remove to zero drops the entry");
        var need = new List<ItemStack> { new ItemStack("b", 1), new ItemStack("c", 1) };
        Check(!b.TryRemoveAll(need) && b.Count("b") == 2, "all-or-nothing removal");
        Check(delta == 2, "change events sum to net delta");
    }

    static void JsonRoundTrip()
    {
        var d = new Dictionary<string, object>
        {
            { "s", "quote\" slash\\ nl\n tab\t é" }, { "i", 42L }, { "neg", -7L }, { "f", 1.5 },
            { "big", 9007199254740993L }, { "t", true }, { "n", null },
            { "arr", new List<object> { 1L, "x", new Dictionary<string, object>() } },
        };
        var back = Json.ParseObject(Json.Write(d));
        Check((string)back["s"] == (string)d["s"], "string escapes");
        Check((long)back["i"] == 42 && (long)back["neg"] == -7 && (double)back["f"] == 1.5, "numbers");
        Check((long)back["big"] == 9007199254740993L, "longs keep precision");
        Check((bool)back["t"] && back["n"] == null, "bool/null");
        Check(((List<object>)back["arr"]).Count == 3, "array");
        bool threw = false;
        try { Json.Parse("{\"a\":1,}"); } catch (FormatException) { threw = true; }
        Check(threw, "rejects bad json");

        var e = Json.ParseObject("{\"u\":\"\\u00e9\\u0041\\n\", \"x\": 1e-7, \"y\": 1E+20, \"z\": -2.5e3, \"c\": \"\\u0001\"}");
        Check((string)e["u"] == "\u00e9A\n", "\\u escapes");
        Check(Math.Abs((double)e["x"] - 1e-7) < 1e-20 && (double)e["y"] == 1e20 && (double)e["z"] == -2500, "exponent numbers");
        Check((string)Json.ParseObject(Json.Write(new Dictionary<string, object> { { "c", "\u0001\u001f" } }))["c"] == "\u0001\u001f", "control chars round trip");
        Check(Json.GetInt(new Dictionary<string, object> { { "v", 4294967299L } }, "v") == int.MaxValue, "GetInt clamps, never wraps");
        Check(Json.GetLong(new Dictionary<string, object> { { "v", 1e30 } }, "v") == long.MaxValue, "GetLong clamps huge doubles");
        // Deep nesting is refused cleanly instead of overflowing the stack.
        threw = false;
        try { Json.Parse(new string('[', 100000)); } catch (FormatException) { threw = true; }
        Check(threw, "deep nesting refused");
        Check(Json.Parse(new string('[', Json.MaxDepth) + new string(']', Json.MaxDepth)) != null, "max depth allowed");
        // Saves don't depend on the player's locale (comma decimals).
        var culture = System.Threading.Thread.CurrentThread.CurrentCulture;
        try
        {
            System.Threading.Thread.CurrentThread.CurrentCulture = new System.Globalization.CultureInfo("de-DE");
            var g = NewGame();
            g.State.PlayerHp = 12.75;
            g.State.PlayTimeSeconds = 1234.5;
            var json = SaveSerializer.ToJson(g.State);
            var b2 = SaveSerializer.FromJson(json);
            Check(b2.PlayerHp == 12.75 && b2.PlayTimeSeconds == 1234.5 && json.Contains("1234.5"), "save round trip under de-DE");
        }
        finally { System.Threading.Thread.CurrentThread.CurrentCulture = culture; }
    }

    static void ContentValidates()
    {
        var errors = content.Validate();
        Check(errors.Count == 0, "content errors: " + string.Join("; ", errors.ToArray()));
    }

    static void Woodcutting()
    {
        var g = NewGame();
        int completions = 0;
        g.ActionCompleted += i => completions++;
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "start: " + why);
        g.Tick(30); // 3s per log
        Check(completions == 10, "10 chops in 30s, got " + completions);
        Check(g.State.Bank.Count("log_normal") >= 10, "logs in bank");
        Check(g.State.Skill("woodcutting").Xp == 100, "100 xp");
        Check(g.State.Skill("woodcutting").GetMasteryXp("tree_normal") > 0, "mastery xp");
        Check(!g.IsIdle && Math.Abs(g.CurrentAction.Progress01) < 1e-9, "still running, fresh progress");
    }

    static void LevelRequirement()
    {
        var g = NewGame();
        string why;
        Check(!g.StartSkill("woodcutting", "tree_oak", out why) && why.Contains("level 15"), "oak needs 15");
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(15);
        Check(g.StartSkill("woodcutting", "tree_oak", out why), "oak ok at 15");
    }

    static void CraftingGroups()
    {
        var c = content;
        var order = new List<string>();
        foreach (var n in c.Skill("crafting").Nodes)
        {
            if (!order.Contains(n.Group)) order.Add(n.Group);
            var it = c.Item(n.Outputs[0].ItemId);
            string want = c.IsRankWorkplace(it.Id) ? "Workplaces" : it.Id.StartsWith("bark_") ? "Bark" : it.Id == "bowstring" || it.Id.StartsWith("unstrung_") ? "Bows" : it.Id.StartsWith("blank_staff_") ? "Staves" : it.Id == "thread" ? "Leather" : it.Id == "cloth" ? "Robes"
                : it.Totem != null ? (it.Totem.Kind == TotemKind.Combat ? "Bone Totems" : "Totems")
                : it.Equip == null ? null : Gear.ArmourStyle(it.Equip) == SkillIds.Ranged ? "Leather" : Gear.ArmourStyle(it.Equip) == SkillIds.Magic ? "Robes"
                : it.Equip.SkillId == SkillIds.Ranged ? "Bows" : it.Equip.SkillId == SkillIds.Magic ? "Staves" : "Jewellery";
            Check(n.Group == want, n.Id + " is under " + n.Group + ", expected " + want);
        }
        Check(string.Join(",", order.ToArray()) == "Bows,Staves,Totems,Bone Totems,Jewellery,Bark,Leather,Robes,Workplaces", "crafting header order: " + string.Join(",", order.ToArray()));

        // A new player can craft a crude staff, or carve a crude bow (Crafting) and string it (Fletching), from plain
        // logs and fight with it straight away.
        var g = NewGame(4);
        g.State.Bank.Add("log_normal", 8);
        g.State.Bank.Add("bowstring", 1);
        foreach (var step in new[] { new { S = "crafting", N = "craft_unstrung_crude_bow", Out = "unstrung_crude_bow" },
            new { S = "fletching", N = "fletch_crude_bow", Out = "crude_bow" }, new { S = "crafting", N = "craft_crude_staff", Out = "crude_staff" } })
        {
            var node = c.Node(step.S, step.N);
            Check(node != null && node.LevelRequired == 1, step.N + ": level 1");
            string why;
            Check(g.StartSkill(step.S, node.Id, out why), "make " + step.Out + ": " + why);
            g.Tick(g.ActionSeconds(node) + 0.01);
            g.StopAction();
            Check(g.State.Bank.Count(step.Out) == 1, "made " + step.Out);
            if (c.Item(step.Out).Equip != null) Check(g.Equip(step.Out, out why), "wear " + step.Out + " at level 1: " + why);
        }
        var fl = c.Node("fletching", "fletch_crude_bow");
        Check(fl.Inputs.Count == 2 && fl.Inputs[0].ItemId == "unstrung_crude_bow" && fl.Inputs[1].ItemId == "bowstring", "Fletching strings the unstrung bow");
        // Every bow: Crafting carves it unstrung from logs, Fletching strings it; stringing never loses coins.
        foreach (var it in c.ItemList)
        {
            if (it.Equip == null || it.Equip.Slot != EquipSlot.Weapon || it.Equip.SkillId != SkillIds.Ranged) continue;
            var carve = c.Node("crafting", "craft_unstrung_" + it.Id);
            var str = c.Node("fletching", "fletch_" + it.Id);
            Check(carve != null && str != null && carve.LevelRequired <= str.LevelRequired && carve.Group == "Bows" && str.Group == "Bows", it.Id + ": carved in Crafting, strung in Fletching");
            Check(c.Item("unstrung_" + it.Id).SellValue + c.Item("bowstring").SellValue <= it.SellValue + 1, it.Id + ": stringing adds value");
        }
        Check(c.Item("crude_bow").Equip.Accuracy < c.Item("bow_normal").Equip.Accuracy
            && c.Item("crude_staff").Equip.Strength < c.Item("staff_normal").Equip.Strength, "crude is weaker than wooden");
    }

    static void FishingGroups()
    {
        var want = new Dictionary<string, string> {
            { "spot_shrimp", "Coast" }, { "spot_mackerel", "Coast" }, { "spot_moonray", "Coast" }, { "spot_anglerfish", "Coast" },
            { "spot_trout", "River" }, { "spot_salmon", "River" }, { "spot_sturgeon", "River" }, { "spot_sturgeon_falls", "River" },
            { "spot_perch", "Lake" }, { "spot_glimmerfin", "Lake" }, { "spot_ferry_landing", "Lake" }, { "spot_leviathan_pool", "Lake" },
        };
        var nodes = content.Skill("fishing").Nodes;
        Check(nodes.Count == want.Count, "fishing has " + nodes.Count + " spots; file new ones under a body of water here");
        foreach (var n in nodes)
            Check(want.ContainsKey(n.Id) && want[n.Id] == n.Group, n.Id + " is under " + n.Group);
    }

    static void SmithingGroups()
    {
        var c = content;
        int bars = 0;
        foreach (var n in c.Skill("smithing").Nodes)
        {
            // A smelt is filed under the bar it makes, a gear recipe under the bar it uses.
            string bar = n.Id.StartsWith("smelt_") ? n.Outputs[0].ItemId : n.Inputs[0].ItemId;
            if (n.Id.StartsWith("smelt_")) bars++;
            Check(c.Item(bar).Name == n.Group + " Bar", n.Id + " is under " + n.Group + ", but its metal is " + c.Item(bar).Name);
        }
        Check(bars == 5, "one smelt per metal");
        foreach (var n in c.Skill("woodcutting").Nodes) Check(n.Group == null, "woodcutting has no groups");
    }

    static void SmithingChain()
    {
        var g = NewGame();
        string why;
        Check(!g.StartSkill("smithing", "smelt_bronze", out why), "no ores = can't smith");
        g.StartSkill("mining", "rock_copper", out why);
        g.Tick(15);
        g.StartSkill("mining", "rock_tin", out why);
        g.Tick(9);
        long copper = g.State.Bank.Count("ore_copper"), tin = g.State.Bank.Count("ore_tin");
        Check(copper >= 5 && tin >= 3, "mined ores " + copper + "/" + tin);
        string stopReason = null;
        g.ActionChanged += r => stopReason = r;
        Check(g.StartSkill("smithing", "smelt_bronze", out why), "start smithing: " + why);
        g.Tick(1000);
        Check(g.IsIdle && stopReason == "Out of materials", "stopped: " + stopReason);
        Check(g.State.Bank.Count("bar_bronze") >= Math.Min(copper, tin), "bars made");
        Check(g.State.Bank.Count("ore_tin") == 0 || g.State.Bank.Count("ore_copper") == 0, "used up one ore");
    }

    static void MasterySpeed()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        var a = (SkillAction)g.CurrentAction;
        Check(Math.Abs(a.Duration - 3.0) < 1e-9, "base 3s");
        g.State.Skill("woodcutting").MasteryXp["tree_normal"] = XpTable.XpForLevel(50);
        Check(Math.Abs(a.Duration - 2.7) < 1e-9, "mastery 50 = -10%");
        g.State.Skill("woodcutting").MasteryXp["tree_normal"] = XpTable.XpForLevel(99);
        Check(Math.Abs(a.Duration - 2.4) < 1e-9, "mastery 99 = -20%");

        Check(Mastery.NextMilestone(0) == 25 && Mastery.NextMilestone(25) == 50 && Mastery.NextMilestone(98) == 99
              && Mastery.NextMilestone(99) == 0, "next milestone");
        Check(Mastery.Benefits(0, true) == "No bonus yet", "no bonus at 0: " + Mastery.Benefits(0, true));
        Check(Mastery.Benefits(35, false) == "−5% time · 17.5% double", "benefits at 35: " + Mastery.Benefits(35, false));
        Check(Mastery.Benefits(54, true) == "−10% time · 27% double · 2% keep", "benefits at 54: " + Mastery.Benefits(54, true));
        var c = ContentDb.CreateDefault();
        foreach (var s in c.SkillList)
            foreach (var n in s.Nodes)
            {
                var tree = Mastery.Tree(n);
                Check(tree.Count == 5 && tree[0].Level == 1 && tree[4].Level == 99, "tree steps for " + n.Id);
                bool keeps = tree[2].Lines.Exists(l => l.StartsWith("Keep materials"));
                Check(keeps == (n.Inputs.Count > 0), "keep-materials step only on recipes: " + n.Id);
                Check(tree[0].Lines.Exists(l => l.Contains("pickpocket")) == (n.Theft != null), "theft line only on theft: " + n.Id);
            }
    }

    static void ActiveClick()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        bool fromClick = false;
        g.ActionCompleted += i => fromClick = i.FromClick;
        for (int i = 0; i < 7; i++) g.ActiveClick(); // 7 * 15% = 105%
        Check(g.State.Skill("woodcutting").Xp == 10 && fromClick, "7 clicks chop one log");
        Check(!NewGame().ActiveClick(), "click while idle does nothing");
    }

    static void CombatIdle()
    {
        var g = NewGame(7);
        int kills = 0, hits = 0;
        g.MonsterKilled += m => kills++;
        g.CombatHit += h => { if (h.ByPlayer && h.Hit) hits++; };
        string why;
        double xp0 = g.State.Skill(SkillIds.Melee).Xp + g.State.Skill(SkillIds.Hitpoints).Xp;
        Check(g.StartCombat("chicken", out why), "start combat");
        g.Tick(600);
        var ca = (CombatAction)g.CurrentAction;
        double partial = ca.MonsterAlive ? ca.Monster.Hitpoints - ca.MonsterHp : 0;
        double gained = g.State.Skill(SkillIds.Melee).Xp + g.State.Skill(SkillIds.Hitpoints).Xp - xp0;
        double expect = kills * CombatFormulas.XpPerKill(ca.Monster)
                        + partial * (CombatFormulas.StyleXpPerDamage + CombatFormulas.HitpointsXpPerDamage);
        Check(Math.Abs(gained - expect) < 1e-6, "XpPerKill matches xp gained: " + gained + " vs " + expect);
        Check(kills > 10, "kills in 10 min: " + kills);
        Check(g.State.Bank.Count("feather") >= kills * 5 && g.State.Bank.Count("bones") == kills, "loot per kill");
        Check(g.State.Skill(SkillIds.Melee).Xp > 0, "melee xp");
        Check(g.State.Skill(SkillIds.Hitpoints).Xp > 0, "hitpoints xp");
        Check(!g.IsIdle, "still fighting chickens");
    }

    static void AreasOpenInOrder()
    {
        // A new player starts in the Training Yard; the outskirts are locked.
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new SystemRng(4));
        string why;
        Check(Areas.IsOpen(g.State, content.Area("training_yard")) && !Areas.IsOpen(g.State, content.Area("town_outskirts")), "only the yard is open");
        Check(!g.StartCombat("chicken", out why) && why.Contains("Town Outskirts is locked") && why.Contains("Armoured Dummy (0/20)"), "chicken locked: " + why);
        Check(g.QueueProblem(QueueEntry.DefaultFor(content.Monster("chicken"))) != null, "queue warns about a locked area");
        Check(g.StartCombat("straw_dummy", out why), "dummies are open: " + why);
        Check(content.Monster("straw_dummy").MaxHit < content.Monster("chicken").MaxHit, "dummies barely hit back");

        // Beat 20 armoured dummies (no food needed) and the outskirts open, live or offline, with an event.
        var opened = new List<string>();
        g.AreaOpened += a => opened.Add(a.Id);
        Check(g.StartCombat("armoured_dummy", out why), "armoured dummy: " + why);
        for (int i = 0; i < 3600 && !Areas.IsOpen(g.State, content.Area("town_outskirts")); i++) g.Tick(1);
        Check(Areas.IsOpen(g.State, content.Area("town_outskirts")) && opened.Count == 1 && opened[0] == "town_outskirts", "outskirts opened: " + string.Join(",", opened.ToArray()));
        Check(g.State.Stats.Get(Stat.Kills("armoured_dummy")) >= 20 && g.State.Stats.Get(Stat.Deaths) == 0, "no deaths at the dummies");
        Check(!Areas.IsOpen(g.State, content.Area("forest_road")), "one area at a time");
        Check(g.StartCombat("chicken", out why), "chicken now: " + why);

        // Saved; and an old save with kills deep in the list opens everything up to there.
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Areas.IsOpen(back.State, content.Area("town_outskirts")), "open areas saved");
        var old = GameState.CreateNew("p", "T", T0);
        old.Stats.Add(Stat.Kills("troll"), 3);
        var og = new Game(content, old);
        Check(Areas.IsOpen(og.State, content.Area("troll_hills")) && Areas.IsOpen(og.State, content.Area("town_outskirts")) && !Areas.IsOpen(og.State, content.Area("wyvern_crags")), "old save keeps the areas it reached");
        Check(Areas.Progress(g.State, content.Area("forest_road")) == 0 && Areas.Progress(g.State, content.Area("town_outskirts")) == 20, "progress capped at the target");
    }

    static void CombatLevelFormula()
    {
        var g = NewGame();
        Check(CombatStyle.Level(g.State) == 1, "fresh profile is combat 1: " + CombatStyle.Level(g.State));
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, 99);
        Check(CombatStyle.Level(g.State) == 99, "all 99 is combat 99: " + CombatStyle.Level(g.State));
        g = NewGame();
        g.DevSetLevel(SkillIds.Melee, 50);
        g.DevSetLevel(SkillIds.Hitpoints, 50);
        int spec = CombatStyle.Level(g.State);
        Check(spec == 35, "Melee 50 + Hitpoints 50 is combat 35: " + spec);
        Check(CombatStyle.BestLevel(g.State) == 50, "best style still 50");
        g.DevSetLevel(SkillIds.Magic, 30);
        Check(CombatStyle.Level(g.State) > spec, "a second style raises combat level");
        g.DevSetLevel(SkillIds.Hitpoints, 70);
        Check(CombatStyle.Level(g.State) > spec + 4, "Hitpoints raises combat level");
    }

    static void StyleArmourNeedsOwnStyle()
    {
        var g = NewGame();
        ItemDef robe = null, any = null;
        foreach (var it in content.ItemList)
        {
            if (it.Equip == null || it.Equip.Slot == EquipSlot.Weapon || it.Equip.Level < 20) continue;
            if (robe == null && it.Equip.SkillId == SkillIds.Magic) robe = it;
            if (any == null && it.Equip.SkillId == null && Outfits.SkillOf(it) == null) any = it;
        }
        Check(robe != null && any != null, "content has Magic armour and an any-style piece at level 20+");
        if (robe == null || any == null) return;
        g.DevSetLevel(SkillIds.Melee, 99);
        Check(Gear.CanWear(content, g.State, robe.Id) != null, "Melee 99 can't wear " + robe.Id + " (Magic " + robe.Equip.Level + ")");
        Check(Gear.Requirement(content, robe.Equip).StartsWith("Magic level"), "requirement names Magic: " + Gear.Requirement(content, robe.Equip));
        Check(Gear.CanWear(content, g.State, any.Id) == null, "Melee 99 wears any-style " + any.Id);
        g.DevSetLevel(SkillIds.Magic, robe.Equip.Level);
        Check(Gear.CanWear(content, g.State, robe.Id) == null, "Magic " + robe.Equip.Level + " wears " + robe.Id);

        // Gear already worn stays on when you no longer meet its level.
        g.State.Bank.Add(robe.Id, 1);
        string why;
        Check(g.Equip(robe.Id, out why), "equip " + robe.Id + ": " + why);
        g.DevSetLevel(SkillIds.Magic, 1);
        g.EquipBest();
        Check(Gear.Worn(g.State, robe.Equip.Slot) == robe.Id, "worn robe stays on");
    }

    static void MonsterLevelMatchesPlayer()
    {
        foreach (var m in content.MonsterList)
        {
            Check(m.CombatLevel >= 1 && m.CombatLevel <= XpTable.MaxLevel, m.Id + " combat level in range: " + m.CombatLevel);
            // No gear: an even match may cost food, but you can win it.
            var g = NewGame();
            foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, m.CombatLevel);
            Check(CombatStyle.Level(g.State) == m.CombatLevel, m.Id + ": player built at its level");
            Check(CombatFormulas.MatchupOf(g.State, m) == Matchup.Within, m.Id + " is within reach at its level");
            Check(CombatFormulas.ThreatOf(content, g.State, m) != Threat.Deadly, m.Id + " (Lv " + m.CombatLevel + ") isn't Deadly at combat " + m.CombatLevel);
        }
        var weak = NewGame();
        var top = content.MonsterList[content.MonsterList.Count - 1];
        Check(CombatFormulas.MatchupOf(weak.State, top) == Matchup.Beyond, "a fresh profile sees the last monster as beyond reach");
    }

    static void CombatDeath()
    {
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "dragon", Name = "Dragon", Hitpoints = 100000, MaxHit = 500, AttackLevel = 99, AttackSeconds = 1 });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(3));
        string stop = null, why;
        g.ActionChanged += r => stop = r;
        g.StartCombat("dragon", out why);
        g.Tick(60);
        Check(g.IsIdle && stop != null && stop.Contains("defeated"), "died: " + stop);
        Check(g.State.PlayerHp == 100, "hp refilled to max (" + g.State.PlayerHp + ")");

        // Auto-eat keeps you alive longer: with food, a goblin at level 1 shouldn't kill you in 30s.
        var g2 = NewGame(5);
        g2.State.Bank.Add("shrimp", 100);
        g2.State.FoodItemId = "shrimp";
        g2.StartCombat("goblin", out why);
        g2.Tick(300);
        Check(g2.State.Bank.Count("shrimp") < 100, "ate food");
    }

    static void SaveRoundTrip()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(31);
        g.State.FoodItemId = "shrimp";
        g.State.PlayTimeSeconds = 123.5;
        g.SyncState();
        var json = SaveSerializer.ToJson(g.State);
        var s = SaveSerializer.FromJson(json);
        Check(s.ProfileId == "p1" && s.ProfileName == "Test" && s.CreatedUtc == T0, "header");
        Check(s.Bank.Count("log_normal") == g.State.Bank.Count("log_normal"), "bank");
        Check(s.Skill("woodcutting").Xp == 100 && s.Skill("woodcutting").GetMasteryXp("tree_normal") == g.State.Skill("woodcutting").GetMasteryXp("tree_normal"), "skills + mastery");
        Check(s.Level(SkillIds.Hitpoints) == 1, "hitpoints level kept");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "tree_normal" && Math.Abs(s.CurrentAction.Timer - 1) < 1e-9, "action + timer");
        Check(s.FoodItemId == "shrimp" && s.PlayTimeSeconds == 123.5, "settings");
        var g2 = new Game(content, s);
        Check(!g2.IsIdle && g2.CurrentAction.Describe == "Woodcutting: Normal Tree", "action resumes");
    }

    static void NewerVersion()
    {
        var json = SaveSerializer.ToJson(GameState.CreateNew("x", "X", T0)).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 999");
        bool threw = false;
        try { SaveSerializer.FromJson(json); } catch (FormatException) { threw = true; }
        Check(threw, "refuses version 999");
        // A version past int range must not wrap around to an old one.
        threw = false;
        try { SaveSerializer.FromJson(json.Replace("\"version\": 999", "\"version\": 4294967299")); } catch (SaveTooNewException) { threw = true; }
        Check(threw, "huge version is too new, not truncated");
    }

    static void Profiles()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var a = pm.Create("Alice");
        clock.Advance(TimeSpan.FromMinutes(1));
        var b = pm.Create("  Bob  ");
        Check(pm.List().Count == 2 && pm.List()[0].Name == "Bob", "two profiles, newest first, name trimmed");

        var g = new Game(content, pm.Load(a.ProfileId));
        g.State.Bank.Add("coins", 50);
        pm.Save(g.State);
        Check(pm.LastProfileId == a.ProfileId, "last played tracked");

        // A fresh manager (next app launch) sees the same thing.
        var pm2 = new ProfileManager(store, content, clock);
        Check(pm2.List().Count == 2 && pm2.LastProfileId == a.ProfileId, "index persisted");
        Check(pm2.Load(a.ProfileId).Bank.Count("coins") == 50, "profiles are separate (a)");
        Check(pm2.Load(b.ProfileId).Bank.Count("coins") == 0, "profiles are separate (b)");

        pm2.Rename(b.ProfileId, "Robert");
        Check(pm2.Load(b.ProfileId).ProfileName == "Robert", "rename");
        pm2.Delete(a.ProfileId);
        Check(pm2.List().Count == 1 && !store.Exists("profile_" + a.ProfileId), "delete");
    }

    static void HitpointsStartAndMaxHp()
    {
        var g = NewGame();
        Check(g.State.Level(SkillIds.Hitpoints) == 1, "hitpoints starts at 1: " + g.State.Level(SkillIds.Hitpoints));
        Check(PlayerHealth.Max(g.State) == 100, "100 HP at level 1");
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(5);
        Check(PlayerHealth.Max(g.State) == 500, "100 HP a level: " + PlayerHealth.Max(g.State));
    }

    static void ProfileActivityIds()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        Check(pm.List()[0].ActivitySkillId == null, "idle: no activity ids");
        var node = content.Skill("woodcutting").Nodes[0];
        s.CurrentAction = new ActionSave { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = node.Id };
        pm.Save(s);
        var sum = pm.List()[0];
        Check(sum.ActivitySkillId == "woodcutting" && sum.ActivityNodeId == node.Id, "skilling: skill and node ids");

        var pm2 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm2.List()[0].ActivityNodeId == node.Id, "persisted in index");

        // An index from before activity ids were stored is filled in from the profile file.
        store.Files["profiles"] = store.Files["profiles"].Replace("\"askill\"", "\"old_askill\"");
        var pm3 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm3.List().Count == 1 && pm3.List()[0].ActivitySkillId == "woodcutting", "old index upgraded");
    }

    static void ProfileTopSkills()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        Check(pm.List()[0].TopSkills.Count == 0, "new profile has no top skills (hitpoints' start doesn't count)");
        s.Skill("mining").Xp = XpTable.XpForLevel(30);
        s.Skill("woodcutting").Xp = XpTable.XpForLevel(12);
        s.Skill("fishing").Xp = XpTable.XpForLevel(12);
        pm.Save(s);
        var top = pm.List()[0].TopSkills;
        Check(top.Count == 3 && top[0].SkillId == "mining" && top[0].Level == 30, "highest first");
        int wc = content.SkillList.FindIndex(k => k.Id == "woodcutting"), fi = content.SkillList.FindIndex(k => k.Id == "fishing");
        Check(top[1].SkillId == (wc < fi ? "woodcutting" : "fishing"), "ties in content order");
        foreach (var k in content.SkillList) s.Skill(k.Id).Xp = XpTable.XpForLevel(20);
        pm.Save(s);
        Check(pm.List()[0].TopSkills.Count == ProfileManager.TopSkillCount, "capped");

        // Next launch reads them from the index.
        var pm2 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm2.List()[0].TopSkills.Count == ProfileManager.TopSkillCount && pm2.List()[0].TopSkills[0].Level == 20, "persisted in index");

        // An index from before top skills were stored is filled in from the profile file.
        store.Files["profiles"] = store.Files["profiles"].Replace("\"skills\"", "\"old_skills\"");
        var pm3 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm3.List().Count == 1 && pm3.List()[0].TopSkills.Count == ProfileManager.TopSkillCount, "old index upgraded");
    }

    static void ProfileLimit()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0), 2);
        pm.Create("a");
        pm.Create("b");
        bool threw = false;
        try { pm.Create("c"); } catch (InvalidOperationException) { threw = true; }
        Check(!pm.CanCreate && threw, "third profile refused");
    }

    static void ProfileExportImport()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0), 3);
        var s = pm.Create("A very long player name");
        s.Bank.Add("coins", 1234);
        s.LockedItems.Add("logs_normal");
        pm.Save(s);
        string code = ProfileManager.Export(s);
        Check(code.StartsWith(ProfileManager.ExportPrefix), "export prefix");
        string plainJson = SaveSerializer.ToJson(s);
        Check(code.Length * 2 < plainJson.Length, "export is compressed: " + code.Length + " vs " + plainJson.Length);
        var imp = pm.Import(code);
        Check(imp.ProfileId != s.ProfileId, "import gets a new id");
        Check(imp.ProfileName.EndsWith("(imported)") && imp.ProfileName.Length <= 24, "import name: " + imp.ProfileName);
        Check(pm.List().Count == 2, "import listed");
        var back = pm.Load(imp.ProfileId);
        Check(back.Bank.Count("coins") == 1234 && back.LockedItems.Contains("logs_normal"), "import keeps bank and locks");
        Check(pm.Load(s.ProfileId).Bank.Count("coins") == 1234, "original untouched");
        // Old uncompressed codes, and codes that picked up line breaks when pasted, still import.
        string legacy = ProfileManager.LegacyPrefix + Convert.ToBase64String(System.Text.Encoding.UTF8.GetBytes(plainJson));
        string tmp = pm.Import(legacy).ProfileId;
        Check(pm.Load(tmp).Bank.Count("coins") == 1234, "legacy code imports");
        pm.Delete(tmp);
        tmp = pm.Import(code.Substring(0, 20) + "\n " + code.Substring(20)).ProfileId;
        Check(pm.Load(tmp).Bank.Count("coins") == 1234, "wrapped code imports");
        pm.Delete(tmp);
        string err = null;
        try { pm.Import("hello"); } catch (InvalidOperationException e) { err = e.Message; }
        Check(err != null && err.Contains("isn't"), "garbage refused");
        err = null;
        try { pm.Import(ProfileManager.ExportPrefix + "!!!"); } catch (InvalidOperationException e) { err = e.Message; }
        Check(err != null && err.Contains("damaged"), "damaged refused");
        pm.Import(code);
        err = null;
        try { pm.Import(code); } catch (InvalidOperationException e) { err = e.Message; }
        Check(err != null && err.Contains("slots"), "full slots refused");
    }

    static void CorruptFallback()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        s.Bank.Add("coins", 7);
        pm.Save(s); // backup = fresh profile, main = 7 coins
        s.Bank.Add("coins", 3);
        pm.Save(s); // backup = 7 coins, main = 10 coins
        store.Files["profile_" + s.ProfileId] = "{ broken";
        var loaded = pm.Load(s.ProfileId);
        Check(loaded.Bank.Count("coins") == 7, "loaded backup");
        Check(pm.LoadWarning != null, "player is told");
        Check(store.Quarantined.Count == 1 && store.Quarantined[0] == "{ broken", "damaged file kept aside");
        pm.Save(loaded);
        pm.Save(loaded);
        Check(store.Quarantined.Count == 1 && store.Backups["profile_" + s.ProfileId].Contains("\"coins\""), "later saves don't lose it");
        Check(new ProfileManager(store, content, new FakeClock(T0)).List().Count == 1, "still listed");
    }

    static void NewerSaveKept()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        pm.Save(s); // backup exists, so a fallback would be possible
        string key = "profile_" + s.ProfileId;
        string newer = store.Files[key].Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 999");
        store.Files[key] = newer;
        string err = null;
        try { pm.Load(s.ProfileId); } catch (InvalidOperationException e) { err = e.Message; }
        Check(err == ProfileManager.TooNewMessage, "newer save refused with a clear message: " + err);
        Check(store.Files[key] == newer && store.Quarantined.Count == 0 && pm.LoadWarning == null, "newer save untouched, backup not used");
        err = null;
        try { pm.Import(ProfileManager.LegacyPrefix + Convert.ToBase64String(System.Text.Encoding.UTF8.GetBytes(newer))); }
        catch (InvalidOperationException e) { err = e.Message; }
        Check(err != null && err.Contains("newer version"), "import says newer, not damaged: " + err);
    }

    static void IndexRebuild()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        pm.Create("A");
        pm.Create("B");
        store.Files.Remove("profiles");
        Check(new ProfileManager(store, content, new FakeClock(T0)).List().Count == 2, "rebuilt from files (missing)");
        store.Files["profiles"] = "garbage";
        Check(new ProfileManager(store, content, new FakeClock(T0)).List().Count == 2, "rebuilt from files (corrupt)");
    }

    static void OfflineViaSave()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var g = new Game(content, pm.Create("A"), new SystemRng(1));
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.SyncState();
        pm.Save(g.State);

        clock.Advance(TimeSpan.FromHours(1));
        var loaded = pm.Load(g.State.ProfileId);
        var g2 = new Game(content, loaded, new SystemRng(2));
        var report = OfflineProgress.Apply(g2, (clock.UtcNow - loaded.LastSavedUtc).TotalSeconds);
        Check(report.SecondsSimulated == 3600 && !report.Capped, "simulated 1h");
        Check(report.Items.ContainsKey("log_normal") && report.Items["log_normal"] >= 1200, "logs >= 1200: " + (report.Items.ContainsKey("log_normal") ? report.Items["log_normal"] : 0));
        Check(report.Xp["woodcutting"] >= 12000, "xp >= 12000");
        Check(report.Levels.ContainsKey("woodcutting"), "levelled up");
        Check(report.ActionDescription == "Woodcutting: Normal Tree" && report.StopReason == null, "still running");
    }

    static void OfflineCap()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        var r = OfflineProgress.Apply(g, 48 * 3600);
        Check(r.Capped && r.SecondsSimulated == 24 * 3600, "capped at 24h");
        var r2 = OfflineProgress.Apply(NewGame(), -500);
        Check(r2.SecondsAway == 0 && !r2.HasAnything, "negative (clock moved back) = nothing");
        var r3 = OfflineProgress.Apply(NewGame(), 3600);
        Check(!r3.HasAnything, "idle = nothing");
    }

    static void OfflineRunsOut()
    {
        var g = NewGame();
        g.State.Bank.Add("ore_iron", 10);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(15);
        string why;
        Check(g.StartSkill("smithing", "smelt_iron", out why), "start: " + why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(r.StopReason == "Out of materials" && g.IsIdle && g.State.CurrentAction == null, "stopped while away");
        Check(r.Items["ore_iron"] == -10 && r.Items["bar_iron"] >= 10, "report shows ores used and bars made");
        Check(r.SecondsSimulated == 3600, "the rest of the time still runs (Exchange, history), idle");
        Check(r.StoppedAfterSeconds > 0 && r.StoppedAfterSeconds < 3600, "the report says when it stopped: " + r.StoppedAfterSeconds);
    }

    static void FileStorage()
    {
        var dir = Path.Combine(Path.GetTempPath(), "rovlem_test_" + Guid.NewGuid().ToString("N"));
        try
        {
            var fs = new FileSaveStorage(dir);
            fs.Write("k", "one");
            fs.Write("k", "two");
            Check(fs.Read("k") == "two" && fs.ReadBackup("k") == "one", "main + backup");
            Check(new List<string>(fs.Keys()).Count == 1, "keys skip .bak/.tmp");
            var pm = new ProfileManager(fs, content, new FakeClock(T0));
            var s = pm.Create("Disk");
            Check(new ProfileManager(new FileSaveStorage(dir), content, new FakeClock(T0)).Load(s.ProfileId).ProfileName == "Disk", "profile on disk");
            fs.Delete("k");
            Check(!fs.Exists("k") && fs.ReadBackup("k") == null, "delete removes backup");
            // Crash mid-write: only the .bak (and a stray .tmp) survive. The profile must still show and load.
            var lost = pm.Create("Lost");
            pm.Save(lost);
            string main = Path.Combine(dir, "profile_" + lost.ProfileId + ".json");
            File.Delete(main);
            File.WriteAllText(main + ".tmp", "{ half writ");
            var pm2 = new ProfileManager(new FileSaveStorage(dir), content, new FakeClock(T0));
            Check(pm2.List().Exists(p => p.Id == lost.ProfileId), "profile with only .bak still listed");
            Check(pm2.Load(lost.ProfileId).ProfileName == "Lost" && pm2.LoadWarning == null, "loads from .bak quietly");
            pm2.Save(pm2.Load(lost.ProfileId));
            Check(File.Exists(main) && fs.Read("profile_" + lost.ProfileId) != null, "next save restores the main file");
            // Quarantine moves the main file aside where Keys() and rotation can't touch it.
            fs.Write("q", "bad");
            fs.Write("q", "bad2");
            fs.Quarantine("q");
            Check(fs.Read("q") == null && fs.ReadBackup("q") == "bad" && Directory.GetFiles(dir, "q.json.corrupt-*").Length == 1, "quarantine");
        }
        finally { Directory.Delete(dir, true); }
    }

    static void ItemTips()
    {
        var g = new Game(content, GameState.CreateNew("p", "P", T0));
        var wiki = new Wiki(content);
        g.State.Bank.Add("ore_copper", 12);
        g.SetLocked("ore_copper", true);
        var tip = wiki.ItemTip("ore_copper", g);
        Check(tip != null && tip.Entry.Name == "Copper Ore", "tip for copper ore");
        string all = TipText(tip);
        // Sell price and bank count are chips beside the name, not rows.
        Check(HasChip(tip, WikiIcons.Coins, content.Item("ore_copper").SellValue + "g") && HasChip(tip, WikiIcons.Bank, "12"), "price and bank chips: " + ChipText(tip));
        Check(!all.Contains("Sells for") && !all.Contains("In your bank"), "no price / bank rows: " + all);
        Check(all.Contains("Locked"), "locked: " + all);
        Check(all.Contains("Where to get it|Mining: Copper Rock|"), "bare source: " + all);
        Check(all.Contains("Used for|Smithing: Bronze Bar|"), "use: " + all);
        Check(!all.Contains("Obtained in total") && !all.Contains("Completion log"), "trimmed overview");
        Check(!all.Contains("Used for|Selling"), "no selling use: " + all);
        Check(tip.Subtitle == "Resource" && tip.Summary != null && tip.Summary == content.Item(tip.Entry.Id).Description, "item card subtitle/summary: " + tip.Subtitle + " / " + tip.Summary);
        // Lists are whole (the hover card scrolls them); a cap ends in "+N more".
        var logs = wiki.ItemTip("log_normal", g);
        int uses = SectionLines(logs, "Used for");
        Check(uses > 3, "logs keep every use: " + uses);
        var capped = wiki.ItemTip("log_normal", g, 3);
        Check(SectionLines(capped, "Used for") == 4 && TipText(capped).Contains("Used for|+" + (uses - 3) + " more|"), "capped list: " + TipText(capped));
        Check(wiki.ItemTip("nope", g) == null, "unknown item");
        // Food: heals as a stat box; its only use (combat food) isn't listed.
        var bread = wiki.ItemTip("bread", g);
        Check(HasStat(bread, "HP healed when eaten") && !TipText(bread).Contains("Heals") && !TipText(bread).Contains("Combat food"), "food card: " + TipText(bread));
        // Equipment: slot in the subtitle, bonuses as boxes, the level need as the notice, no "Used for: Combat gear".
        var helm = wiki.ItemTip("bronze_helmet", g);
        string ht = TipText(helm);
        Check(helm.Subtitle == "Equipment · Head", "gear subtitle: " + helm.Subtitle);
        Check(HasStat(helm, "accuracy") && HasStat(helm, "defence") && !ht.Contains("Bonuses") && !ht.Contains("Worn on"), "gear bonuses: " + ht);
        Check(helm.Notice != null && helm.Notice.Label.StartsWith("Requires") && helm.Notice.Tone == Wiki.ToneGood, "gear requirement met");
        Check(!ht.Contains("Combat gear"), "no combat gear use: " + ht);
        var staff = wiki.ItemTip("staff_elderwood", g);
        Check(staff.Notice != null && staff.Notice.Tone == Wiki.ToneBad && !staff.Notice.Label.Contains("you are"), "gear requirement not met");
    }

    static string TipText(WikiPage tip)
    {
        var lines = new List<string>();
        foreach (var sec in tip.Sections) foreach (var l in sec.Lines) lines.Add(sec.Title + "|" + l.Label + "|" + l.Value);
        return string.Join("\n", lines.ToArray());
    }

    static bool HasChip(WikiPage tip, string icon, string text)
    {
        foreach (var ch in tip.Chips) if (ch.Icon == icon && (text == null || ch.Text == text)) return true;
        return false;
    }

    static string ChipText(WikiPage tip)
    {
        var parts = new List<string>();
        foreach (var ch in tip.Chips) parts.Add(ch.Icon + ":" + ch.Text);
        return string.Join(", ", parts.ToArray());
    }

    static WikiStat FindStat(WikiPage tip, string label)
    {
        foreach (var sec in tip.Sections) foreach (var st in sec.Stats) if (st.Label == label) return st;
        return null;
    }

    static bool HasStat(WikiPage tip, string label) { return FindStat(tip, label) != null; }

    static int SectionLines(WikiPage tip, string title)
    {
        foreach (var sec in tip.Sections) if (sec.Title == title) return sec.Lines.Count;
        return 0;
    }

    static void OtherTips()
    {
        var g = new Game(content, GameState.CreateNew("p", "P", T0));
        var wiki = new Wiki(content);
        // Nodes: role in the subtitle, mastery chip, time / xp / mastery xp boxes, level (and rank) as the notice.
        var node = wiki.Tip(WikiKind.Node, "rock_copper", g);
        string n = TipText(node);
        Check(node.Subtitle == "Mining · gathering" && node.Summary != null && node.Summary == Descriptions.For("rock_copper"), "node card subtitle/summary: " + node.Subtitle);
        Check(HasChip(node, WikiIcons.Mastery, "1") && HasStat(node, "per action") && HasStat(node, "xp") && HasStat(node, "mastery xp"), "node chips and stats");
        Check(!HasStat(node, "xp / hour") && !n.Contains("xp/h"), "no xp per hour: " + n);
        Check(node.Notice != null && node.Notice.Label == "Requires Mining 1" && node.Notice.Tone == Wiki.ToneGood, "node requirement: " + (node.Notice != null ? node.Notice.Label : "none"));
        Check(n.Contains("Gives|1 × Copper Ore|") && !n.Contains("Selling it all") && !n.Contains("Level needed") && !n.Contains("Times done"), "simple node tip: " + n);
        var recipeTip = wiki.Tip(WikiKind.Node, "smelt_bronze", g);
        string recipe = TipText(recipeTip);
        Check(recipeTip.Subtitle == "Smithing · recipe" && recipeTip.Summary != null && recipeTip.Summary == content.Item(content.Node("smithing", "smelt_bronze").Outputs[0].ItemId).Description, "recipe subtitle, summary from its output");
        Check(recipe.Contains("Needs|1 × Copper Ore|") && recipe.Contains("Needs|1 × Tin Ore|"), "recipe needs: " + recipe);
        var locked = wiki.Tip(WikiKind.Node, "smith_iron_shield", g);
        Check(locked.Notice.Tone == Wiki.ToneBad && locked.Notice.Label.Contains("Smithing 20") && !locked.Notice.Label.Contains("you are"), "locked recipe: " + locked.Notice.Label);
        var thief = wiki.Tip(WikiKind.Node, "npc_guard", g);
        Check(thief.Subtitle.EndsWith("pickpocket") && HasStat(thief, "success") && HasStat(thief, "Stature if caught") && SectionLines(thief, "Loot") > 0, "theft tip: " + TipText(thief));
        // Monsters: kills chip, hitpoints / max hit / attack boxes, no time per kill.
        var monTip = wiki.Tip(WikiKind.Monster, "goblin", g);
        string mon = TipText(monTip);
        Check(monTip.Subtitle == "Monster" && monTip.Summary != null && monTip.Summary == content.Monster("goblin").Description, "monster card subtitle/summary");
        Check(HasChip(monTip, WikiIcons.Kills, "0") && FindStat(monTip, "hitpoints").Value == "70" && FindStat(monTip, "max hit").Value == "50" && HasStat(monTip, "per attack"), "monster stats");
        Check(!mon.Contains("Time per kill") && !mon.Contains("Attack level") && !mon.Contains("Your kills") && mon.Contains("Drops|"), "simple monster tip: " + mon);
        foreach (var sec in monTip.Sections)
            if (sec.Title == "Drops") foreach (var l in sec.Lines) Check(l.Value == "", "bare drop name: " + l.Label + " " + l.Value);
        // Pets: bonus and drop rate boxes, found as the notice.
        var petTip = wiki.Tip(WikiKind.Pet, "pet_mining", g);
        Check(petTip.Subtitle == "Pet · Mining" && petTip.Summary == content.Pet("pet_mining").Flavour && HasStat(petTip, "Mining xp") && HasStat(petTip, "Mining per drop"), "pet card");
        Check(petTip.Notice != null && petTip.Notice.Tone == Wiki.ToneBad && petTip.Notice.Label == "Not found yet", "pet not found");
        // Upgrades: description, price chip, one requirement notice, materials as a list.
        foreach (var u in content.UpgradeList)
        {
            if (u.Materials.Count == 0 || u.Requires == null) continue;
            var ut = wiki.Tip(WikiKind.Upgrade, u.Id, g);
            Check(ut.Summary == u.Description + "." && ut.Subtitle.Contains(content.Skill(u.SkillId).Name), "upgrade card head " + u.Id);
            Check(HasChip(ut, WikiIcons.Coins, null) && ut.Notice != null && ut.Notice.Label.Contains(content.Upgrade(u.Requires).Name) && ut.Notice.Tone == Wiki.ToneBad, "upgrade notice " + u.Id);
            Check(SectionLines(ut, "Also costs") == u.Materials.Count && !TipText(ut).Contains("Owned"), "upgrade materials: " + TipText(ut));
            break;
        }
        var ach = content.AchievementList[0];
        var achTip = wiki.AchievementTip(ach.Id, g);
        Check(achTip.Entry.Name == ach.Name && achTip.Subtitle == ach.Category + " achievement" && achTip.Summary == ach.Description, "achievement card head");
        Check(achTip.Progress != null && achTip.Progress.Target == ach.Target && (ach.RewardCoins == 0 || HasChip(achTip, WikiIcons.Coins, null)), "achievement progress and reward");
        Check(wiki.AchievementTip("nope", g) == null, "no card for unknown achievement");
        foreach (var cos in content.CosmeticList)
        {
            var ct = wiki.CosmeticTip(cos.Id, g);
            Check(ct.Entry.Name == cos.Name && ct.Subtitle == cos.Slot.ToString() && ct.Summary == cos.Description, "cosmetic card head " + cos.Id);
            Check(cos.IsDefault ? ct.Notice != null && ct.Notice.Label == "Equipped" : cos.Cost > 0 ? HasChip(ct, WikiIcons.Coins, null) : ct.Notice != null, "cosmetic card " + cos.Id);
        }
        Check(wiki.CosmeticTip("nope", g) == null, "no card for unknown cosmetic");
        // Skills: level / xp to next / trained boxes, rank as the notice, whole lists.
        var skillTip = wiki.Tip(WikiKind.Skill, "mining", g);
        string sk = TipText(skillTip);
        Check(skillTip.Subtitle == "Gathering skill" && skillTip.Summary == null, "skill card subtitle/summary: " + skillTip.Subtitle);
        Check(FindStat(skillTip, "level").Value == "1" && HasStat(skillTip, "xp to next") && skillTip.Notice != null && skillTip.Notice.Label.StartsWith("Rank: "), "skill stats and rank");
        Check(sk.Contains("Nodes|Copper Rock|") && !sk.Contains("Ranks") && SectionLines(skillTip, "Nodes") == content.Skill("mining").Nodes.Count, "skill lists: " + sk);
        Check(wiki.Tip(WikiKind.Monster, "nope", g) == null && wiki.Tip(WikiKind.Skill, "nope", g) == null, "no tip for unknowns");
        foreach (var e in wiki.Entries)
        {
            var t = wiki.Tip(e.Kind, e.Id, g);
            if (t == null) continue;
            foreach (var sec in t.Sections) foreach (var l in sec.Lines)
                if (l.Value != null && l.Value.Length > 80) Check(false, "long tip value in " + e.Id + ": " + l.Value);
            foreach (var sec in t.Sections) foreach (var st in sec.Stats)
                Check(st.Value.Length <= 8 && st.Label.Length <= 24, "short stat box in " + e.Id + ": " + st.Value + " / " + st.Label);
        }
    }

    static void OfflineLastChunk()
    {
        var g = NewGame();
        g.Now = () => T0;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.State.Stats.Add(Stat.SkillActions("woodcutting"), 99);
        int live = 0;
        g.AchievementUnlocked += a => { if (!g.IsSimulating) live++; };
        var r = OfflineProgress.Apply(g, 10.5); // one short chunk ending in a part-second
        Check(r.Achievements.Exists(a => a.Id == "act_woodcutting_100"), "achievement from the last chunk is in the report");
        g.Tick(1.5);
        Check(live == 0, "and doesn't fire again live");
        var g2 = NewGame();
        g2.StartSkill("woodcutting", "tree_normal", out why);
        g2.Tick(10);
        int wc = g2.State.History.SkillIndex("woodcutting");
        Check(g2.State.History.Samples.Count == 1 && g2.State.History.Samples[0].Xp[wc] > 0, "first sample includes the tick's progress");
    }

    static void OfflineClock()
    {
        var g = NewGame();
        var now = T0; // Jan 1, 12:00
        g.Now = () => now;
        g.CheckDailies();
        int day0 = Dailies.DayOf(T0);
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.State.Stats.Add(Stat.SkillActions("woodcutting"), 99);
        now = T0.AddHours(20); // back on Jan 2, 08:00
        OfflineProgress.Apply(g, 20 * 3600);
        var d = g.State.Daily;
        Check(d.Day == day0 + 1, "new day's tasks rolled during catch-up");
        Check(d.Streak == 1 && d.LastLoginDay == day0, "catch-up isn't a login: streak unchanged");
        DateTime when;
        Check(g.State.Achievements.TryGetValue("act_woodcutting_100", out when) && when <= T0.AddMinutes(1), "achievement dated when it happened: " + when);
        Check(g.Now() == now, "real clock restored");
        // A woodcutting task rolled at midnight only counts progress after midnight, not the whole absence.
        foreach (var t in d.Tasks)
            if (t.Kind == DailyKind.Gather && t.TargetId == "log_normal")
                Check(t.Baseline > 0, "baseline taken at midnight, not on load");
        g.CheckDailies();
        Check(d.Streak == 2 && d.LastLoginDay == day0 + 1, "playing on the new day counts for the streak");
    }

    static void TheftRegenTickSize()
    {
        Func<bool, GameState> run = big =>
        {
            var g = NewGame(7);
            string why;
            g.StartSkill("thieving", "npc_farmer", out why);
            g.State.Bank.Add("nettle_tea", 500);
            g.State.TeaItemId = "nettle_tea";
            if (big) OfflineProgress.Apply(g, 1200);
            else for (int i = 0; i < 1200 * 8; i++) g.Tick(0.125);
            return g.State;
        };
        var a = run(true);
        var b = run(false);
        Check(a.Stats.Get(Stat.SkillFails("thieving")) > 0 && a.Bank.Count("nettle_tea") < 500, "some attempts failed, tea drunk");
        Check(a.Bank.Count("nettle_tea") == b.Bank.Count("nettle_tea") && Math.Abs(a.PlayerStature - b.PlayerStature) < 1e-6,
            "same tea and Stature: " + a.Bank.Count("nettle_tea") + " vs " + b.Bank.Count("nettle_tea") + ", " + a.PlayerStature + " vs " + b.PlayerStature);
    }

    static void CombatTimersSaved()
    {
        var g = NewGame();
        string why;
        g.StartCombat("goblin", out why);
        var c = (CombatAction)g.CurrentAction;
        g.Tick(1.3); // half-way through the goblin's 2.6 s swing
        double swing = c.MonsterSwing01;
        g.SyncState();
        var c2 = (CombatAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State))).CurrentAction;
        Check(Math.Abs(c2.MonsterSwing01 - swing) < 1e-6 && swing > 0.4, "monster swing kept: " + c2.MonsterSwing01 + " vs " + swing);
        // Kill a chicken, save while it respawns.
        var g3 = NewGame();
        g3.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
        g3.StartCombat("chicken", out why);
        var c3 = (CombatAction)g3.CurrentAction;
        for (int i = 0; i < 2000 && c3.MonsterAlive; i++) g3.Tick(0.01);
        Check(!c3.MonsterAlive, "chicken died");
        g3.Tick(0.5);
        g3.SyncState();
        var c4 = (CombatAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g3.State))).CurrentAction;
        Check(!c4.MonsterAlive && Math.Abs(c4.Respawn01 - c3.Respawn01) < 1e-6, "still respawning after load");
        // Old saves without the fields: full swing, live monster.
        var old = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g3.State).Replace("\"respawn\"", "\"x1\"").Replace("\"monsterTimer\"", "\"x2\"")));
        var c5 = (CombatAction)old.CurrentAction;
        Check(c5.MonsterAlive && c5.MonsterSwing01 == 0, "older save defaults");
    }

    static void ClockTamper()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var s = pm.Create("A");
        clock.Advance(TimeSpan.FromHours(2));
        Check(OfflineProgress.SecondsAway(s, clock.UtcNow) == 7200, "normal absence counts");
        // Forward a day, play, save; then back to the real time.
        clock.Advance(TimeSpan.FromHours(24));
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(-24));
        Check(OfflineProgress.SecondsAway(s, clock.UtcNow) == 0, "clock set back: nothing");
        pm.Save(s); // saved at the real time again
        clock.Advance(TimeSpan.FromHours(24)); // forward to the same future again
        Check(OfflineProgress.SecondsAway(s, clock.UtcNow) == 0, "same jump again earns nothing");
        clock.Advance(TimeSpan.FromHours(1));
        Check(OfflineProgress.SecondsAway(s, clock.UtcNow) == 3600, "real time past the mark counts");
        var back = pm.Load(s.ProfileId);
        Check(back.ClockHighUtc == T0.AddHours(26), "high-water mark saved");
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(back).Replace("\"clockHighUtc\"", "\"x\""));
        Check(old.ClockHighUtc == old.LastSavedUtc, "older saves start the mark at their last save");
    }

    static void HpFloor()
    {
        var s = GameState.CreateNew("hp", "H", T0);
        PlayerHealth.Hurt(s, 1e9);
        Check(s.PlayerHp == 0 && PlayerHealth.Current(s) == 0, "lethal hit reads as 0, not full");
    }

    // Tools/CoreTests/Saves/v1.json to v4.json were written by the game at those versions (built from the
    // commits before 671eb8b and 3bc54d0, v3 from the one before Melee replaced Attack/Strength/Defence, v4 from the one before 623d484). Never regenerate them with today's code.
    static void RealOldSaves()
    {
        var v1 = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v1.json"));
        Check(v1.ProfileId == "v1sample" && v1.ProfileName == "Old Timer", "v1: profile");
        Check(v1.Bank.Count("coins") == 1234 && v1.Bank.Count("log_normal") == 101, "v1: bank");
        Check(Math.Abs(v1.Skill("woodcutting").Xp - 1000) < 1e-9 && Math.Abs(v1.Skill("woodcutting").GetMasteryXp("tree_normal") - 900) < 1e-9, "v1: skill xp and mastery");
        Check(v1.Stats.Get(Stat.ItemGained("log_normal")) == 101 && v1.Stats.Get(Stat.SkillXp("woodcutting")) == 1000, "v1: logs seeded from bank and skills");
        var a = v1.CurrentAction;
        Check(a != null && a.Kind == ActionSave.KindCombat && a.MonsterId == "chicken" && a.Timer == 1.5 && a.MonsterHp == 20, "v1: combat action");
        Check(Math.Abs(v1.PlayerHp - 98.45) < 1e-9, "v1: combat hp");
        var g1 = new Game(content, v1);
        Check(!g1.IsIdle && ((CombatAction)g1.CurrentAction).MonsterAlive, "v1: fight resumes");

        var v2 = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v2.json"));
        Check(v2.Bank.Count("coins") == 877 && v2.Bank.Count("log_normal") == 20, "v2: bank");
        var q = v2.QueueActive;
        Check(q != null && q.SkillId == "woodcutting" && q.Limit == QueueLimit.Actions && q.Amount == 500 && q.Done == 20 && q.Minutes == 60, "v2: running step gets an hour, keeps its limit");
        Check(v2.Queue.Count == 1 && v2.Queue[0].NodeId == "rock_copper" && v2.Queue[0].Limit == QueueLimit.Level && v2.Queue[0].Amount == 10 && v2.Queue[0].Minutes == 60, "v2: waiting step");
        Check(v2.Achievements.ContainsKey("lvl_hitpoints_10") && v2.Stats.Get(Stat.SkillActions("woodcutting")) == 20, "v2: achievements and stats");
        var g2 = new Game(content, v2);
        g2.Tick(1);
        Check(!g2.IsIdle && g2.QueueRunning, "v2: queue keeps running");

        // v3 -> v4: Attack, Strength and Defence merge into Melee.
        var v3 = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v3.json"));
        Check(Math.Abs(v3.Skill(SkillIds.Melee).Xp - (13363 + 8626 + 5230)) < 1e-6, "v3: melee xp is the three added up: " + v3.Skill(SkillIds.Melee).Xp);
        Check(!v3.Skills.ContainsKey("attack") && !v3.Skills.ContainsKey("strength") && !v3.Skills.ContainsKey("defence"), "v3: old skills gone");
        Check(Math.Abs(v3.Stats.Get(Stat.SkillXp(SkillIds.Melee)) - 1544) < 1e-6 && v3.Stats.Get(Stat.SkillActions(SkillIds.Melee)) == 339
            && v3.Stats.Get(Stat.SkillActions("strength")) == 0, "v3: skill stats merged");
        Check(v3.Pets.Count == 1 && v3.Pets.ContainsKey("pet_melee") && v3.Pets["pet_melee"].SkillActions == 625, "v3: earliest pet becomes pet_melee");
        Check(v3.Achievements.ContainsKey("lvl_melee_10") && v3.Achievements.ContainsKey("lvl_melee_25") && !v3.Achievements.ContainsKey("lvl_attack_10")
            && v3.Achievements.ContainsKey("lvl_hitpoints_10"), "v3: level achievements become Melee's");
        int mi = v3.History.SkillIndex(SkillIds.Melee);
        Check(v3.History.SkillIds.Count == 9 && mi >= 0 && v3.History.SkillIndex("attack") < 0, "v3: history columns merged");
        foreach (var smp in v3.History.Samples) Check(smp.Xp.Length == 9, "v3: sample width");
        var g3 = new Game(content, v3);
        g3.Tick(1);
        Check(!g3.IsIdle && v3.Level(SkillIds.Melee) == 36, "v3: fight resumes at Melee " + v3.Level(SkillIds.Melee));
        // v4 -> v5: Hitpoints starts at 1, so the old free level-10 XP is taken off.
        double hpXp = v3.Skill(SkillIds.Hitpoints).Xp;
        Check(hpXp >= 0 && v3.Level(SkillIds.Hitpoints) < 10, "v4: hitpoints start removed: " + hpXp);
        // A real v4 save: Hitpoints 11 from the old free level 10 plus fighting. Only the fighting XP is kept.
        var v4 = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v4.json"));
        Check(v4.ProfileId == "v4sample" && v4.Stats.Get(Stat.Kills("chicken")) == 127 && v4.Bank.Count("coins") == 7325, "v4: profile, kills, bank");
        Check(Math.Abs(v4.Skill(SkillIds.Hitpoints).Xp - (1493.549 - XpTable.XpForLevel(GameRules.OldStartingHitpointsLevel))) < 1e-6, "v4: free hitpoints start removed: " + v4.Skill(SkillIds.Hitpoints).Xp);
        Check(Math.Abs(v4.Skill(SkillIds.Melee).Xp - 1021.2) < 1e-6 && v4.FoodItemId == "shrimp", "v4: melee xp and food kept");
        var g4 = new Game(content, v4);
        g4.Tick(1);
        Check(!g4.IsIdle && g4.CurrentAction is CombatAction && PlayerHealth.Current(v4) <= PlayerHealth.Max(v4), "v4: fight resumes, hp within the new maximum");
        // And they save at the current version.
        Check(SaveSerializer.ToJson(v2).Contains("\"version\": " + SaveSerializer.CurrentVersion), "re-saved at current version");
    }

    static void DailyRemovedContent()
    {
        var kill = new DailyTask { Kind = DailyKind.Kill, TargetId = "gone_monster", Amount = 3 };
        var train = new DailyTask { Kind = DailyKind.Train, SkillId = "gone_skill", Amount = 600 };
        var gather = new DailyTask { Kind = DailyKind.Gather, SkillId = "gone_skill", TargetId = "gone_item", Amount = 5 };
        Check(kill.Describe(content) == "Defeat 3 gone_monsters", kill.Describe(content));
        Check(train.Describe(content) == "Train gone_skill for 10 min", train.Describe(content));
        Check(gather.Describe(content) == "Gather 5 gone_item", gather.Describe(content));
    }

    static void DailyTasks()
    {
        var g = new Game(content, GameState.CreateNew("daily", "D", T0), new SystemRng(3));
        var now = T0;
        g.Now = () => now;
        g.CheckDailies();
        var d = g.State.Daily;
        int day0 = Dailies.DayOf(T0);
        Check(d.Day == day0 && d.Tasks.Count == Dailies.TaskCount && d.Streak == 1, "first day: 3 tasks, streak 1");
        var skills = new HashSet<string>();
        foreach (var t in d.Tasks)
        {
            Check(t.Amount > 0 && t.RewardCoins > 0 && t.Describe(content).Length > 5, "task sane: " + t.Describe(content));
            if (t.SkillId != null) Check(skills.Add(t.SkillId), "one task per skill");
        }
        // Same profile and day = same tasks.
        var again = Dailies.Generate(g, day0);
        Check(again[0].Describe(content) == d.Tasks[0].Describe(content), "tasks are stable for a day");

        // Progress counts the stat's growth since the task was made; claim pays once.
        var task = d.Tasks[0];
        Check(!task.Complete(g.State) && Dailies.Claim(g, 0) == 0, "can't claim unfinished");
        int done = 0;
        g.DailyTaskDone += t => done++;
        g.State.Stats.Add(task.StatKey, task.Amount);
        g.CheckDailies();
        Check(task.Complete(g.State) && done == 1 && Dailies.Claimable(g.State) == 1, "finished task announced once: " + done);
        g.CheckDailies();
        Check(done == 1, "not announced twice");
        long before = g.State.Bank.Count(ItemIds.Coins);
        long paid = Dailies.Claim(g, 0);
        Check(paid == task.RewardCoins && g.State.Bank.Count(ItemIds.Coins) == before + paid, "claim pays the reward (streak 1 = x1)");
        Check(Dailies.Claim(g, 0) == 0, "claim only once");

        // All three claimed -> bonus.
        for (int i = 1; i < d.Tasks.Count; i++) { g.State.Stats.Add(d.Tasks[i].StatKey, d.Tasks[i].Amount); Dailies.Claim(g, i); }
        Check(Dailies.CanClaimBonus(g.State) && Dailies.ClaimBonus(g) > 0 && !Dailies.CanClaimBonus(g.State), "bonus once all are claimed");
        Check(g.State.Stats.Get(Stat.CoinsFromDailies) > 0, "coins from dailies counted");

        // Saves keep everything.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Daily.Day == day0 && back.Daily.Tasks.Count == 3 && back.Daily.Tasks[0].Claimed && back.Daily.BonusClaimed && back.Daily.Streak == 1, "daily state saved");
        Check(back.Daily.Tasks[1].Describe(content) == d.Tasks[1].Describe(content), "task saved exactly");
        Check(back.Daily.BonusCoins == d.BonusCoins && d.BonusCoins == 2 * d.Tasks[0].RewardCoins, "bonus fixed at roll time and saved");

        // Next day: streak 2 and a reward bonus; skipping a day resets it.
        now = T0.AddDays(1);
        g.CheckDailies();
        Check(d.Day == day0 + 1 && d.Streak == 2 && !d.BonusClaimed && d.Tasks.Count == 3 && !d.Tasks[0].Claimed, "next day: new tasks, streak 2");
        Check(Math.Abs(Dailies.StreakMultiplier(2) - 1.1) < 1e-9 && Math.Abs(Dailies.StreakMultiplier(50) - 2.0) < 1e-9, "streak bonus +10%/day up to x2");
        now = T0.AddDays(3);
        g.CheckDailies();
        Check(d.Streak == 1 && d.BestStreak == 2, "missed a day: streak resets, best kept");
        Check(Dailies.Nice(137) == 140 && Dailies.Nice(412) == 410 && Dailies.Nice(2380) == 2400 && Dailies.Nice(3) == 3, "friendly numbers");
    }

    static void DailyClockBack()
    {
        var g = new Game(content, GameState.CreateNew("daily2", "D", T0), new SystemRng(3));
        var now = T0.AddDays(5);
        g.Now = () => now;
        g.CheckDailies();
        var d = g.State.Daily;
        int day = d.Day;
        string first = d.Tasks[0].Describe(content);
        d.Tasks[0].Claimed = true;
        // Back three days, then forward again: same day, same tasks, same streak. Nothing to farm.
        now = T0.AddDays(2);
        int rolled = 0;
        g.DailyRolled += () => rolled++;
        g.CheckDailies();
        Check(d.Day == day && d.Tasks[0].Claimed && d.Tasks[0].Describe(content) == first && d.Streak == 1 && d.LastLoginDay == day, "clock back: tasks and streak stay");
        now = T0.AddDays(5);
        g.CheckDailies();
        Check(rolled == 0 && d.Tasks[0].Claimed && d.Streak == 1, "forward again to the same day: no new tasks, no streak");
        now = T0.AddDays(6);
        g.CheckDailies();
        Check(rolled == 1 && d.Day == day + 1 && !d.Tasks[0].Claimed && d.Streak == 2, "a real new day still rolls");
    }

    static void RenameKeepsLastPlayed()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0), 3);
        var a = pm.Create("Ann");
        var b = pm.Create("Bob");
        pm.Load(a.ProfileId);
        pm.Rename(b.ProfileId, "Robert");
        Check(pm.LastProfileId == a.ProfileId, "renaming another profile keeps the last played one");
        Check(pm.Load(b.ProfileId).ProfileName == "Robert" && pm.LastProfileId == b.ProfileId, "loading still marks it");
    }

    static void AuditHelpers()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 10);
        g.State.Bank.Add("ore_copper", 5);
        g.State.Bank.Add(ItemIds.Coins, 999);
        long want = 10 * content.Item("log_normal").SellValue + 5 * content.Item("ore_copper").SellValue;
        g.SetLocked("log_normal", true);
        Check(g.BankValue() == want && want > 0, "bank value counts locked items, not coins: " + g.BankValue());

        // Dropping onto a slot takes it; the rest shift along (from before or after).
        g.State.Bank.Add("bar_bronze", 2);
        g.MoveBankItemOnto("bar_bronze", "log_normal");
        var slots = g.BankSlots(-1);
        Check(slots.IndexOf("bar_bronze") + 1 == slots.IndexOf("log_normal"), "dropped onto logs from behind: sits just before them");
        g.MoveBankItemOnto("bar_bronze", "ore_copper");
        slots = g.BankSlots(-1);
        Check(slots.IndexOf("bar_bronze") == slots.IndexOf("ore_copper") + 1 || slots.IndexOf("bar_bronze") + 1 == slots.IndexOf("ore_copper"), "dropped onto ore: next to it");
        g.AddBankTab("Ores", "ore_copper");
        g.MoveBankItem("ore_copper", 0, -1);
        g.MoveBankItemOnto("bar_bronze", "ore_copper");
        Check(g.BankTabOf("bar_bronze") == 0 && g.BankSlots(0)[0] == "bar_bronze", "dropped onto an item in a tab: joins that tab, in its slot");

        // Queue steps: what would be skipped.
        var hard = content.Skill("woodcutting").Nodes[content.Skill("woodcutting").Nodes.Count - 1];
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = hard.Id }).Contains("level " + hard.LevelRequired), "queue problem: level");
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = "tree_normal" }) == null, "queue problem: fine");
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = "nope" }) != null
            && g.QueueProblem(new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = "nope" }) != null
            && g.QueueProblem(new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = "chicken" }) == null, "queue problem: unknown node or monster");

        // HP text rounds up, so it never reads 0 while alive.
        PlayerHealth.Ensure(g.State);
        g.State.PlayerHp = 9.4;
        Check(PlayerHealth.Shown(g.State) == 10, "9.4 hp shows as 10");
        g.State.PlayerHp = 0.01;
        Check(PlayerHealth.Shown(g.State) == 1, "0.01 hp shows as 1");
        g.State.PlayerHp = 0;
        Check(PlayerHealth.Shown(g.State) == 0, "0 hp shows as 0");

        Check(Mastery.WorthAnnouncing(10) && Mastery.WorthAnnouncing(25) && Mastery.WorthAnnouncing(75) && Mastery.WorthAnnouncing(99)
            && !Mastery.WorthAnnouncing(11) && !Mastery.WorthAnnouncing(98), "mastery levels worth a toast");

        var s = new Statistics();
        s.Add(Stat.Kills("chicken"), 3);
        s.Add(Stat.Kills("goblin"), 4);
        s.Add(Stat.CombatClicks, 9);
        Check(s.SumPrefix("combat.kills.") == 7, "sum of a stat prefix: " + s.SumPrefix("combat.kills."));

        // A weak player against the toughest monster is in danger; against a chicken, not.
        var chicken = content.Monster("chicken");
        MonsterDef worst = chicken;
        foreach (var m in content.MonsterList) if (m.MaxHit > worst.MaxHit) worst = m;
        Check(CombatFormulas.IsDangerous(content, g.State, worst) && !CombatFormulas.IsDangerous(content, g.State, chicken), "danger warning: " + worst.Name + " yes, chicken no");
        // Threat tag: the dangerous one is Deadly; a training dummy barely scratches you, so it's below Fair.
        Check(CombatFormulas.ThreatOf(content, g.State, worst) == Threat.Deadly, "threat: " + worst.Name + " is Deadly");
        Check(CombatFormulas.ThreatOf(content, g.State, content.Monster("straw_dummy")) <= Threat.Easy, "threat: straw dummy is Trivial or Easy, got " + CombatFormulas.ThreatOf(content, g.State, content.Monster("straw_dummy")));

        // The format version moves when the setting does, so stamped UI text is rebuilt.
        bool was = Format.FullNumbers;
        int v = Format.Version;
        Format.FullNumbers = !was;
        Check(Format.Version == v + 1, "format version bumps on change");
        Format.FullNumbers = !was;
        Check(Format.Version == v + 1, "and not when set to the same value");
        Format.FullNumbers = was;
    }

    static void FoodEatenEvent()
    {
        var g = NewGame(5);
        g.State.Bank.Add("shrimp", 50);
        Check(g.SetFood("shrimp"), "shrimp is food");
        int eaten = 0;
        g.FoodEaten += f => { if (f.Id == "shrimp") eaten++; };
        PlayerHealth.Ensure(g.State);
        g.State.PlayerHp = 1;
        PlayerHealth.AutoEat(g);
        Check(eaten > 0 && eaten == 50 - g.State.Bank.Count("shrimp") && eaten == g.State.Stats.Get(Stat.FoodEaten), "one event per food eaten: " + eaten);
    }

    static void FoodFightsEstimate()
    {
        var g = NewGame(5);
        var m = content.Monster("bandit");
        Check(CombatFormulas.KillsOnFood(content, g.State, m) == 0, "no food, no fights on food");
        // High levels, so the stats barely move over the test fight; moonray refills you, so nobody dies.
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(20);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(40);
        g.State.Bank.Add("moonray", 1000);
        g.SetFood("moonray");
        double taken = CombatFormulas.DamageTakenPerKill(content, g.State, m), lost = CombatFormulas.HpLostPerKill(content, g.State, m);
        double regen = PlayerHealth.Max(g.State) * GameRules.HpRegenPerSecond * CombatFormulas.SecondsPerKill(content, g.State, m);
        Check(taken > 0 && Math.Abs(lost - Math.Max(0, taken - regen)) < 1e-6, "HP lost = damage taken - regen: " + taken + " - " + regen);
        if (lost > 0) Check(CombatFormulas.KillsOnFood(content, g.State, m) == Math.Floor(1000 * 2400 / lost), "kills = food healing / HP lost per kill");
        string why;
        g.StartCombat("bandit", out why);
        g.Tick(900);
        double kills = g.State.Stats.Get(Stat.Kills("bandit")), real = kills > 0 ? g.State.Stats.Get(Stat.DamageTaken) / kills : 0;
        Check(kills > 20 && real > taken * 0.75 && real < taken * 1.33, "damage estimate near a real fight: " + kills + " kills, " + taken + " est vs " + real + " per kill");
        Check(CombatFormulas.KillsOnFood(content, g.State, content.Monster("straw_dummy")) == double.PositiveInfinity, "regen out-heals the straw dummy");
    }

    static void MeleeTraining()
    {
        Func<int, double> swingsIn10Min = levels =>
        {
            var g = NewGame(9);
            g.State.Bank.Add(ItemIds.Coins, 100000000);
            string why;
            for (int i = 0; i < levels; i++) Check(g.Buy("melee_knowhow", out why), "buy training " + i + ": " + why);
            Check(Math.Abs(CombatFormulas.AttackSeconds(content, g.State) - GameRules.PlayerAttackSeconds / (1 + 0.05 * levels)) < 1e-9, "swing time at " + levels);
            g.StartCombat("chicken", out why);
            g.Tick(600);
            return g.State.Stats.Get(Stat.SkillActions(SkillIds.Melee));
        };
        double slow = swingsIn10Min(0), fast = swingsIn10Min(20);
        Check(fast > slow * 1.6, "20 levels swing about twice as often: " + slow + " -> " + fast);
        var t = NewGame(9);
        Check(t.CanBuy("melee_knowhow") != null && content.UpgradesForSkill(SkillIds.Hitpoints).Count == 0, "costs coins; hitpoints has no shop line");
        var sk = content.Monster("skeleton");
        double before = CombatFormulas.SecondsPerKill(content, t.State, sk);
        t.State.Upgrades["melee_knowhow"] = 20;
        Check(CombatFormulas.SecondsPerKill(content, t.State, sk) < before, "kill estimate uses the swing time");
    }

    static void StatsHistory()
    {
        var g = new Game(content, GameState.CreateNew("h", "H", T0), new SystemRng(4));
        g.Now = () => T0;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        for (int i = 0; i < 3600; i++) g.Tick(1);
        var h = g.State.History;
        Check(h.Samples.Count == 6 && Math.Abs(h.Clock - 3600) < 1e-6, "a sample every 10 min: " + h.Samples.Count);
        var w = h.Window(g.State, content, 3600);
        int wc = h.SkillIndex("woodcutting");
        double xph = History.PerHour(w, smp => smp.Xp[wc]);
        Check(xph > 9000 && xph < 13000, "woodcutting xp/h about 12K: " + xph);
        Check(w[w.Count - 1].Xp[wc] == g.State.Skill("woodcutting").Xp, "window ends at the live value");
        // Offline time counts and the cap keeps a week.
        OfflineProgress.Apply(g, 3 * 3600);
        Check(h.Samples.Count == 6 + 18 && Math.Abs(h.Clock - 4 * 3600) < 1, "offline time sampled too: " + h.Samples.Count);
        for (int i = 0; i < 8 * 24 * 6 + 5; i++) g.Tick(600);
        Check(h.Samples.Count == History.MaxSamples, "keeps 7 days");
        // Saved and loaded.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).History;
        Check(back.Samples.Count == h.Samples.Count && Math.Abs(back.Clock - h.Clock) < 1 && back.SkillIds.Count == h.SkillIds.Count, "history saved");
        var last = h.Samples[h.Samples.Count - 1];
        var lastBack = back.Samples[back.Samples.Count - 1];
        Check(Math.Abs(lastBack.Xp[wc] - last.Xp[wc]) < 1 && lastBack.Coins == last.Coins && lastBack.TotalLevel == last.TotalLevel, "sample values saved");
    }

    static void FormatHelpers()
    {
        Check(Format.Compact(9999) == "9,999", "9,999: " + Format.Compact(9999));
        Check(Format.Compact(12345) == "12.3K", "12.3K: " + Format.Compact(12345));
        Check(Format.Compact(999999) == "999K", "999K: " + Format.Compact(999999));
        Check(Format.Compact(4567000) == "4.56M", "4.56M: " + Format.Compact(4567000));
        Check(Format.Compact(-20000) == "-20K", "-20K: " + Format.Compact(-20000));
        Check(Format.Duration(11520) == "3h 12m" && Format.Duration(303) == "5m 3s" && Format.Duration(183600) == "2d 3h", "durations");
        Check(Format.Ago(T0, T0.AddMinutes(5)) == "5m ago" && Format.Ago(T0, T0) == "just now", "ago");
        Check(Format.Seconds(2.7) == "2.7s" && Format.Seconds(3) == "3.0s", "seconds: " + Format.Seconds(3));
        Format.FullNumbers = true;
        string full = Format.Compact(12345678);
        Format.FullNumbers = false;
        Check(full == "12,345,678", "full numbers: " + full);
    }

    static void Selling()
    {
        var g = NewGame();
        g.State.Bank.Add("log_oak", 10);
        g.State.Bank.Add("shrimp", 2);
        g.State.FoodItemId = "shrimp";
        Check(g.SellItem("log_oak", 4) == 20 && g.State.Bank.Count("coins") == 20 && g.State.Bank.Count("log_oak") == 6, "sell 4 oak at 5");
        Check(g.SellItem("log_oak", 100) == 30 && !g.State.Bank.Has("log_oak"), "sell more than owned sells all");
        Check(g.SellItem("coins", 5) == 0, "coins can't be sold");
        g.SellItem("shrimp", 2);
        Check(g.State.FoodItemId == null, "selling all food clears food choice");
        Check(History.CoinsEarned(g.State) == 50 + 2 * content.Item("shrimp").SellValue, "sales counted once in coins earned: " + History.CoinsEarned(g.State));
    }

    static void ExchangeTrading()
    {
        var goods = Exchange.Goods(content);
        foreach (var id in new[] { "log_normal", "ore_copper", "ore_tin", "raw_shrimp", "flax" })
            Check(goods.Contains(id), "exchange trades " + id);
        Check(!goods.Contains("log_oak") && !goods.Contains("coins"), "only level 1 gathering outputs");

        // Prices are a pure function of time, stay in the band, and move.
        double lo = 9, hi = 0;
        for (int h = 0; h < 24 * 14; h++)
        {
            double m = Exchange.Multiplier("log_normal", T0.AddHours(h));
            lo = Math.Min(lo, m); hi = Math.Max(hi, m);
        }
        Check(lo >= Exchange.MinMultiplier && hi <= Exchange.MaxMultiplier, "multiplier in band: " + lo + ".." + hi);
        Check(hi - lo > 0.3, "prices fluctuate: " + lo + ".." + hi);
        Check(Exchange.Multiplier("flax", T0) == Exchange.Multiplier("flax", T0), "deterministic");
        Check(Exchange.Multiplier("flax", T0) != Exchange.Multiplier("ore_tin", T0), "each item has its own curve");

        var g = NewGame();
        var inSupply = T0;
        while (Exchange.ShortageEnds("flax", inSupply) != null) inSupply = inSupply.AddHours(1);
        g.Now = () => inSupply;
        var flax = content.Item("flax");
        Check(g.ExchangeBuyPrice("flax") > g.ExchangeSellPrice("flax"), "buying costs more than selling");
        Check(g.ExchangeBuyPrice("flax") > flax.SellValue, "buying never undercuts the bank's sell price");
        Check(g.ExchangeSell("log_oak", 1) == 0 && g.ExchangeBuy("log_oak", 1) == 0, "other items aren't traded");

        g.State.Bank.Add("flax", 5000);
        double before = g.ExchangeSellPrice("flax");
        long expect = g.ExchangeSellValue("flax", 5000);
        Check(expect < 5000 * before && expect > 5000 * before * Exchange.MinPressureFactor, "a big sale moves its own price: " + expect);
        Check(g.ExchangeSell("flax", 5000) == expect && g.State.Coins == expect && !g.State.Bank.Has("flax"), "sell for the quoted value");
        Check(g.ExchangeSellPrice("flax") < before * 0.95, "selling a lot pushes the price down");

        // Pressure fades through Tick, and round-trips through a save.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Math.Abs(back.ExchangePressure["flax"] - 5000) < 1e-6, "pressure saved");
        g.Tick(Exchange.PressureHalfLifeSeconds);
        Check(Math.Abs(g.State.ExchangePressure["flax"] - 2500) < 1, "pressure halves per half-life");
        g.Tick(Exchange.PressureHalfLifeSeconds * 20);
        Check(!g.State.ExchangePressure.ContainsKey("flax"), "pressure fades away");

        long coins = g.State.Coins;
        long cost = g.ExchangeBuyCost("flax", 10);
        Check(g.ExchangeBuy("flax", 10) == 10 && g.State.Bank.Count("flax") == 10 && g.State.Coins == coins - cost, "buy");
        Check(g.State.Stats.Get(Stat.ItemGained("flax")) == 0, "bought items don't count as obtained");
        g.State.Bank.Take("coins", g.State.Coins);
        g.State.Bank.Add("coins", cost / 2);
        long got = g.ExchangeBuy("flax", 10);
        Check(got > 0 && got < 10 && g.State.Coins >= 0, "buy only what you can afford: " + got);
        g.State.LockedItems.Add("flax");
        Check(g.ExchangeSell("flax", 1) == 0, "locked items aren't sold");
    }

    static void ExchangeStock()
    {
        // Shortages: some windows, not most, and each ends at its window's end.
        int shortHours = 0, hours = 24 * 60;
        for (int h = 0; h < hours; h++)
        {
            var t = T0.AddHours(h);
            var end = Exchange.ShortageEnds("ore_copper", t);
            if (end == null) continue;
            shortHours++;
            Check(end.Value > t && (end.Value - t).TotalSeconds <= Exchange.ShortageWindowSeconds, "shortage ends within its window");
            Check(Exchange.ShortageEnds("ore_copper", end.Value.AddSeconds(-1)) == end, "same shortage until it ends");
        }
        Check(shortHours > 0 && shortHours < hours * 0.3, "shortages happen sometimes: " + shortHours + "/" + hours + "h");

        var g = NewGame();
        var now = T0;
        while (Exchange.ShortageEnds("ore_copper", now) != null) now = now.AddHours(1);
        g.Now = () => now;
        g.State.Bank.Add("coins", 1000000);
        Check(g.ExchangeStock("ore_copper") == Exchange.StockCap, "starts full");
        Check(g.ExchangeBuy("ore_copper", 100000) == Exchange.StockCap, "can't buy past the cap");
        Check(g.ExchangeStock("ore_copper") == 0 && g.ExchangeBuy("ore_copper", 1) == 0, "sold out");
        Check(g.ExchangeStock("ore_tin") == Exchange.StockCap || g.ExchangeShortageEnds("ore_tin") != null, "stock is per item");

        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Math.Abs(back.ExchangeTaken["ore_copper"] - Exchange.StockCap) < 1e-6, "stock saved");
        g.Tick(Exchange.RestockSeconds / 2);
        Check(Math.Abs(g.ExchangeStock("ore_copper") - Exchange.StockCap / 2) <= 1, "half restocked: " + g.ExchangeStock("ore_copper"));
        g.Tick(Exchange.RestockSeconds);
        Check(g.ExchangeStock("ore_copper") == Exchange.StockCap && !g.State.ExchangeTaken.ContainsKey("ore_copper"), "fully restocked");

        // In a shortage nothing can be bought; selling still works.
        var shortAt = T0;
        while (Exchange.ShortageEnds("ore_copper", shortAt) == null) shortAt = shortAt.AddHours(1);
        g.Now = () => shortAt;
        Check(g.ExchangeStock("ore_copper") == 0 && g.ExchangeBuy("ore_copper", 1) == 0, "nothing to buy in a shortage");
        Check(g.ExchangeSell("ore_copper", 10) > 0, "can still sell in a shortage");
    }

    static void ContentArt()
    {
        // Sprites come from Tools/ArtGen/artgen.py build. Recipes reuse their output item's sprite.
        const string art = "Assets/Resources/Art/";
        var missing = new List<string>();
        foreach (var it in content.ItemList) if (!File.Exists(art + "Items/" + it.Id + ".png")) missing.Add("Items/" + it.Id);
        foreach (var m in content.MonsterList) if (!File.Exists(art + "Monsters/" + m.Id + ".png")) missing.Add("Monsters/" + m.Id);
        foreach (var sk in content.SkillList)
        {
            if (!File.Exists(art + "Skills/" + sk.Id + ".png")) missing.Add("Skills/" + sk.Id);
            if (sk.Kind == SkillKind.Gathering)
                foreach (var n in sk.Nodes) if (!File.Exists(art + "Nodes/" + n.Id + ".png")) missing.Add("Nodes/" + n.Id);
        }
        // Every non-combat skill has a work scene: background, worker clips per tool tier, and each node's clips
        // (WorkScene.Verbs / anim.py SKILL_VERB; trees and rocks also deplete, NPCs have a "caught" alert).
        foreach (var sk in content.SkillList)
        {
            if (sk.Kind == SkillKind.Combat || sk.Kind == SkillKind.Quest) continue;
            string verb = sk.Verb;
            if (verb == null) { missing.Add("scene verb for " + sk.Id); continue; }
            if (!File.Exists(art + "Anim/bg_" + sk.Id + ".png")) missing.Add("Anim/bg_" + sk.Id);
            foreach (var n in sk.Nodes)
            {
                var clips = new List<string> { "idle", "hit" };
                if (sk.Depletes) clips.AddRange(new[] { "deplete", "empty", "respawn" });
                if (n.Theft != null) clips.Add("alert");
                foreach (var clip in clips)
                    if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            }
            var whos = new List<string> { "player" };
            foreach (var u in content.UpgradesForSkill(sk.Id)) if (u.Kind == UpgradeKind.Worker) whos.Add(u.Id.Substring(u.Id.LastIndexOf('_') + 1));
            var verbs = new List<string> { verb }; // plus nodes' own scene verbs (Sailing's "steer")
            foreach (var n in sk.Nodes)
            {
                if (n.SceneVerb == "ship")
                {
                    // A ship node's own clips: the ship with 0-4 hired sailors, and with the First Mate in your place.
                    for (int k = 0; k <= 4; k++)
                        foreach (var kind in k == 0 ? new[] { "_ship" } : new[] { "_ship", "_mate" })
                            foreach (var tail in new[] { "", "_idle" })
                                if (!File.Exists(art + "Anim/" + n.Id + kind + k + tail + ".png")) missing.Add("Anim/" + n.Id + kind + k + tail);
                    if (!File.Exists(art + "Anim/bg_" + n.Id + ".png")) missing.Add("Anim/bg_" + n.Id);
                }
                else if (n.SceneVerb != null && !verbs.Contains(n.SceneVerb)) verbs.Add(n.SceneVerb);
            }
            foreach (var who in whos)
                foreach (var v in verbs)
                    foreach (var name in new[] { v, v + "_idle" })
                    {
                        if (!File.Exists(art + "Anim/" + who + "_" + name + ".png")) missing.Add("Anim/" + who + "_" + name);
                        foreach (var u in content.UpgradeList)
                            if (u.Kind == UpgradeKind.Tool && u.SkillId == sk.Id && !File.Exists(art + "Anim/" + who + "_" + name + "_" + u.Material + ".png"))
                                missing.Add("Anim/" + who + "_" + name + "_" + u.Material);
                    }
        }
        // The foreman's work-scene clips (WorkScene.cs, anim.py foreman_clips), shared by every skill that sells one.
        foreach (var u in content.UpgradeList)
            if (u.Kind == UpgradeKind.Foreman)
            {
                foreach (var name in new[] { "foreman_idle", "foreman_point" })
                    if (!File.Exists(art + "Anim/" + name + ".png")) missing.Add("Anim/" + name);
                break;
            }
        // Fight scene clips (CombatScene.cs, anim.py build_combat): each style, its sword metals, and every monster.
        foreach (var style in CombatStyle.Skills)
            foreach (var name in new[] { "player_fight_" + style, "player_fight_" + style + "_idle" })
                if (!File.Exists(art + "Anim/" + name + ".png")) missing.Add("Anim/" + name);
        if (!File.Exists(art + "Anim/player_hurt.png")) missing.Add("Anim/player_hurt");
        foreach (var it in content.ItemList)
            if (it.Equip != null && it.Id.EndsWith("_sword"))
            {
                string metal = it.Id.Substring(0, it.Id.Length - "_sword".Length);
                foreach (var name in new[] { "player_fight_melee_" + metal, "player_fight_melee_idle_" + metal })
                    if (!File.Exists(art + "Anim/" + name + ".png")) missing.Add("Anim/" + name);
            }
        foreach (var m in content.MonsterList)
            foreach (var clip in new[] { "idle", "attack", "hit", "death" })
                if (!File.Exists(art + "Anim/" + m.Id + "_" + clip + ".png")) missing.Add("Anim/" + m.Id + "_" + clip);
        // Every combat area has a fight-scene backdrop (CombatScene.cs, anim.py AREA_BACKGROUNDS).
        foreach (var a in content.AreaList)
            if (!File.Exists(art + "Anim/bg_area_" + a.Id + ".png")) missing.Add("Anim/bg_area_" + a.Id);
        foreach (var p in content.PetList) if (!File.Exists(art + "Pets/" + p.Id + ".png")) missing.Add("Pets/" + p.Id);
        // Quests: an icon per quest, a portrait per NPC, a sprite per quest node, and each boss's sprite and fight clips.
        foreach (var q in content.QuestList) if (!File.Exists(art + "Quests/" + q.Id + ".png")) missing.Add("Quests/" + q.Id);
        foreach (var n in content.NpcList) if (!File.Exists(art + "Quests/npc_" + n.Id + ".png")) missing.Add("Quests/npc_" + n.Id);
        foreach (var sk in content.SkillList)
            foreach (var n in sk.QuestNodes) if (!File.Exists(art + "Nodes/" + n.Id + ".png")) missing.Add("Nodes/" + n.Id);
        foreach (var m in content.QuestBossList)
        {
            if (!File.Exists(art + "Monsters/" + m.Id + ".png")) missing.Add("Monsters/" + m.Id);
            foreach (var clip in new[] { "idle", "attack", "hit", "death" })
                if (!File.Exists(art + "Anim/" + m.Id + "_" + clip + ".png")) missing.Add("Anim/" + m.Id + "_" + clip);
        }
        // Skill tree talents share one icon per effect.
        foreach (var t in content.TalentList)
            if (!File.Exists(art + "Talents/" + Talents.IconId(t.Effect) + ".png") && !missing.Contains("Talents/" + Talents.IconId(t.Effect))) missing.Add("Talents/" + Talents.IconId(t.Effect));
        // Shop: tools have their own icon; know-how and workers share one (Art.Upgrade); scene workers per axe tier.
        foreach (var u in content.UpgradeList)
        {
            string id = u.Kind == UpgradeKind.Tool ? u.Id : u.Kind == UpgradeKind.Efficiency ? "knowhow"
                : u.Kind == UpgradeKind.Thrift ? "thrift" : u.Kind == UpgradeKind.Surplus ? "surplus" : u.Id.Substring(u.Id.LastIndexOf('_') + 1);
            if (!File.Exists(art + "Upgrades/" + id + ".png")) missing.Add("Upgrades/" + id);
        }
        // Background cosmetics are pixel tiles (ArtGen BACKGROUNDS), named by cosmetic id.
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Background))
            if (!c.IsDefault && !File.Exists(art + "Backgrounds/" + c.Id + ".png")) missing.Add("Backgrounds/" + c.Id);
        // Button cosmetics are 9-sliced sprites (ArtGen buttons()): main button in three states.
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Button))
            if (!c.IsDefault)
                foreach (var state in new[] { "", "_hover", "_pressed" })
                    if (!File.Exists(art + "Buttons/" + c.Id + "_primary" + state + ".png")) missing.Add("Buttons/" + c.Id + "_primary" + state);
        // Cursor cosmetics are sprites (ArtGen cursors()), named by cosmetic id.
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Cursor))
            if (!c.IsDefault && !File.Exists(art + "Cursors/" + c.Id + ".png")) missing.Add("Cursors/" + c.Id);
        foreach (var id in new[] { "Skills/shop", "Skills/wiki", "Ui/fade_top", "Ui/chevron_up" }) if (!File.Exists(art + id + ".png")) missing.Add(id);
        foreach (var id in new[] { "Skills/pets", "Skills/completion", "Skills/statistics", "Skills/bank", "Skills/combat", "Characters/player", "Anim/player_chop", "Anim/player_chop_idle" })
            if (!File.Exists(art + id + ".png")) missing.Add(id);
        Check(missing.Count == 0, "missing sprites: " + string.Join(", ", missing.ToArray()));
    }

    /// <summary>Always rolls 0: every chance succeeds (pets drop on the first roll).</summary>
    sealed class LuckyRng : IRng
    {
        public double NextDouble() { return 0; }
        public int Range(int a, int b) { return a; }
    }

    static void StatsCounting()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(30);
        g.ActiveClick();
        var st = g.State.Stats;
        Check(st.Get(Stat.SkillActions("woodcutting")) == 10, "10 actions: " + st.Get(Stat.SkillActions("woodcutting")));
        Check(st.Get(Stat.NodeActions("tree_normal")) == 10, "node actions");
        Check(Math.Abs(st.Get(Stat.SkillSeconds("woodcutting")) - 30) < 1e-9, "30s trained");
        Check(st.Get(Stat.ItemGained("log_normal")) == g.State.Bank.Count("log_normal"), "logs gained = bank");
        Check(st.Get(Stat.SkillXp("woodcutting")) == 100, "xp stat");
        Check(st.Get(Stat.SkillClicks("woodcutting")) == 1, "click counted");
        g.SellItem("log_normal", 2);
        Check(st.Get(Stat.ItemSold("log_normal")) == 2 && st.Get(Stat.CoinsFromSales) == 2, "sales");

        var c = NewGame(7);
        c.StartCombat("chicken", out why);
        c.Tick(300);
        var cs = c.State.Stats;
        Check(cs.Get(Stat.Kills("chicken")) > 0 && cs.Get(Stat.Kills("chicken")) == cs.Get(Stat.ItemGained("bones")), "kills = bones");
        Check(cs.Get(Stat.Hits) + cs.Get(Stat.Misses) == cs.Get(Stat.SkillActions(SkillIds.Melee)), "every swing counted");
        Check(cs.Get(Stat.DamageDealt) > 0 && Math.Abs(cs.Get(Stat.CombatSeconds) - 300) < 1e-6, "damage + time");
    }

    static void CompletionLog()
    {
        var g = NewGame();
        var c0 = Completion.Of(content, g.State);
        Check(c0.Items.Found == 0 && c0.Items.Total == content.ItemList.Count, "fresh profile: no items");
        Check(c0.Pets.Total == content.PetList.Count && c0.Monsters.Total == content.MonsterList.Count, "totals");
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(3);
        g.SellItem("log_normal", 1);
        var c1 = Completion.Of(content, g.State);
        Check(Completion.HasItem(g.State, "log_normal") && !g.State.Bank.Has("log_normal"), "found stays after selling");
        Check(c1.Items.Found == 2, "logs + coins found: " + c1.Items.Found);
        g.StartCombat("chicken", out why);
        g.Tick(120);
        Check(Completion.HasKilled(g.State, "chicken") && Completion.Of(content, g.State).Monsters.Found == 1, "chicken logged");
        Check(Completion.Sources(content, "ore_copper").Count == 3, "copper: mining + armoured dummy + goblin");
    }

    static void PetsDrop()
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        g.Now = () => T0;
        PetDef found = null;
        g.PetFound += p => found = p;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(3);
        Check(found != null && found.Id == "pet_woodcutting", "woodcutting drops the woodcutting pet");
        var rec = g.State.Pets["pet_woodcutting"];
        Check(rec.FoundUtc == T0 && rec.SkillActions == 1 && Math.Abs(rec.SkillSeconds - 3) < 1e-9 && !rec.FoundOffline, "record");
        Check(g.State.Stats.Get(Stat.PetsFound) == 1, "pets stat");
        double xp = g.State.Skill("woodcutting").Xp;
        found = null;
        g.Tick(3);
        Check(found == null, "never drops twice");
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - xp - 10 * 1.03) < 1e-9, "+3% woodcutting xp after");
        Check(g.State.Pets.Count == 1, "only its own skill's pet");
    }

    static void PetRates()
    {
        Check(Math.Abs(PetChance.PerAction(3) - 3.0 / (30 * 3600)) < 1e-15, "3s action chance");
        Check(Math.Abs(1 / PetChance.PerAction(3) * 3 / 3600 - 30) < 1e-9, "30h average");
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); g.DevOpenAllAreas();
        string why;
        g.StartCombat("chicken", out why);
        g.Tick(2.5);
        Check(g.State.Pets.ContainsKey("pet_melee") && g.State.Pets.ContainsKey("pet_hitpoints"), "combat drops melee + hitpoints pets");
        Check(!g.State.Pets.ContainsKey("pet_strength"), "not other styles");
    }

    static void WishOrbs()
    {
        Check(content.WishOrbList.Count == 7, "seven orbs");
        Check(Math.Abs(1 / Game.WishOrbChance(3) * 3 / 3600 - GameRules.WishOrbAverageHours) < 1e-9, "average hours per orb");
        Check(Completion.Sources(content, "wish_orb_1").Count == 1, "completion log names any action as the source");
        Check(content.IsMaterial("wish_orb_7"), "Sell all keeps them");

        // Lucky: one orb per action, each a new one, until all seven are held; then none.
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        int found = 0;
        g.WishOrbFound += o => found++;
        for (int i = 0; i < 10; i++) g.RollWishOrb(3);
        Check(found == 7 && g.State.Stats.Get(Stat.WishOrbsFound) == 7, "all seven, then no more");
        foreach (var o in content.WishOrbList) Check(g.State.Bank.Count(o.Id) == 1, o.Id + ": exactly one held");

        // Never more than one, whatever gives it.
        g.GainItem("wish_orb_3", 5);
        Check(g.State.Bank.Count("wish_orb_3") == 1, "GainItem caps a unique item at one");
        g.State.Bank.Take("wish_orb_3", 1);
        Check(g.RollWishOrb(3).Id == "wish_orb_3", "a sold orb can turn up again");

        // Any action rolls: skilling and combat.
        var s = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        string why;
        s.StartSkill("woodcutting", "tree_normal", out why);
        s.Tick(3.5);
        Check(s.State.Stats.Get(Stat.WishOrbsFound) >= 1, "skilling finds orbs");
        var f = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); f.DevOpenAllAreas();
        f.StartCombat("chicken", out why);
        f.Tick(2.5);
        Check(f.State.Stats.Get(Stat.WishOrbsFound) >= 1, "combat finds orbs");

        // Unlucky: none.
        var n = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 });
        n.StartSkill("woodcutting", "tree_normal", out why);
        n.Tick(60);
        Check(n.State.Stats.Get(Stat.WishOrbsFound) == 0, "very rare: none in a minute of bad luck");
    }

    static void PetsOffline()
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        string why;
        g.StartSkill("mining", "rock_copper", out why);
        var r = OfflineProgress.Apply(g, 600);
        Check(r.Pets.Count == 1 && r.Pets[0].Id == "pet_mining" && r.HasAnything, "report lists the pet");
        Check(g.State.Pets["pet_mining"].FoundOffline, "marked offline");
        double after;
        Check(r.PetFoundAfterSeconds.TryGetValue("pet_mining", out after) && after > 0 && after <= 600, "report says when the pet was found");
        Check(g.State.Stats.Get(Stat.OfflineSeconds) == 600, "offline time stat");
    }

    static void SaveStatsPets()
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        g.Now = () => T0;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(9);
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Stats.Get(Stat.SkillActions("woodcutting")) == 3 && s.Stats.Count == g.State.Stats.Count, "stats");
        var rec = s.Pets["pet_woodcutting"];
        Check(rec.FoundUtc == T0 && rec.SkillActions == 1, "pet record");
    }

    static void MigrateV1()
    {
        // A v1 save: same as today's minus stats/pets.
        var st = GameState.CreateNew("old", "Old", T0);
        st.Bank.Add("ore_tin", 4);
        st.Skill("mining").Xp = 500;
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 1L;
        d.Remove("stats");
        d.Remove("pets");
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(Completion.HasItem(s, "ore_tin") && s.Stats.Get(Stat.ItemGained("ore_tin")) == 4, "bank items seeded as found");
        Check(s.Stats.Get(Stat.SkillXp("mining")) == 500, "skill xp seeded");
        Check(s.Pets.Count == 0, "no pets");
    }

    static void ShopBuy()
    {
        var g = NewGame();
        string why;
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why.StartsWith("Need"), "no coins: " + why);
        g.State.Bank.Add(ItemIds.Coins, 1000000);
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why == "Need 10 more Bronze Bars", "tools need bars too: " + why);
        Check(Format.Plural("Bronze Bar", 1) == "Bronze Bar" && Format.Plural("Lockpicks", 4) == "Lockpicks", "plurals");
        g.State.Bank.Add("bar_bronze", 12);
        g.State.Bank.Add("bar_iron", 30);
        Check(!g.Buy("woodcutting_tool_iron", out why) && why.Contains("Bronze"), "tiers in order: " + why);
        Check(g.Buy("woodcutting_tool_bronze", out why), "bronze: " + why);
        Check(g.State.Coins == 1000000 - 250 && g.State.Bank.Count("bar_bronze") == 2, "coins and bars spent");
        Check(content.IsMaterial("bar_bronze") && content.IsMaterial("ore_tin") && content.IsMaterial("log_normal") && content.IsMaterial("feather") && !content.IsMaterial("bronze_sword"), "materials: bars, ores, logs and feathers (Crafting); not gear");
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why == "Owned", "one-off");
        Check(!g.Buy("woodcutting_tool_iron", out why) && why.Contains("level 10"), "level gate: " + why);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(70);
        Check(g.Buy("woodcutting_tool_iron", out why) && g.Buy("woodcutting_worker2", out why) && g.Buy("woodcutting_worker3", out why), "buy chain: " + why);

        var kh = content.Upgrade("woodcutting_knowhow");
        long c0 = kh.CostAt(0), c1 = kh.CostAt(1);
        Check(c1 > c0, "know-how cost rises");
        g.Buy(kh.Id, out why);
        g.Buy(kh.Id, out why);
        Check(g.State.UpgradeLevel(kh.Id) == 2, "repeatable");
        Check(g.State.Stats.Get(Stat.Bought(kh.Id)) == 2 && g.State.Stats.Get(Stat.CoinsSpent) > 0, "stats");
        foreach (var u in content.UpgradeList)
            Check(u.MaxLevel >= 1 && u.CostAt(u.MaxLevel - 1) > 0, u.Id + " has a cost");
    }

    static void ShopSpeed()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        g.State.Bank.Add("bar_bronze", 100);
        g.State.Bank.Add("bar_iron", 100);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(70);
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        var sa = (SkillAction)g.CurrentAction;
        double baseDur = sa.Duration;
        g.Buy("woodcutting_worker2", out why);
        Check(Math.Abs(sa.Duration - baseDur / 2) < 1e-9, "2 workers = half time");
        g.Buy("woodcutting_worker3", out why);
        Check(Math.Abs(sa.Duration - baseDur / 3) < 1e-9, "3 workers = third time");
        g.Buy("woodcutting_tool_bronze", out why);
        g.Buy("woodcutting_tool_iron", out why);
        var b = g.Boosts("woodcutting");
        Check(b.Tool != null && b.Tool.Material == "iron" && b.Tools == 2 && Math.Abs(b.ToolBonus - 0.20) < 1e-9, "tools stack: bronze + iron = +20%");
        g.Buy("woodcutting_knowhow", out why);
        Check(Math.Abs(g.Boosts("woodcutting").SpeedMultiplier - 3 * 1.05 * 1.2) < 1e-9, "multiplier = workers x know-how x tools");
        Check(g.Boosts("mining").SpeedMultiplier == 1, "other skills untouched");

        // 30 s of 3 s chops at 3.5x speed: 35 chops
        int done = 0;
        g.ActionCompleted += info => done++;
        g.Tick(30.001); // float slack on the last chop
        Check(done == 37, "37 chops in 30 s at 3.78x, got " + done);
    }

    static void ShopToolsAndWorkersMax()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 100000000);
        foreach (var m in new[] { "bronze", "iron", "steel", "duskite", "starsteel" }) g.State.Bank.Add("bar_" + m, 300);
        g.State.Skill("mining").Xp = XpTable.XpForLevel(99);
        string why;
        foreach (var m in new[] { "bronze", "iron", "steel", "duskite", "starsteel" })
            Check(g.Buy("mining_tool_" + m, out why), "buy " + m + " pickaxe: " + why);
        for (int n = 2; n <= 5; n++) Check(g.Buy("mining_worker" + n, out why), "hire worker " + n + ": " + why);
        var b = g.Boosts("mining");
        Check(Math.Abs(b.ToolBonus - 0.5) < 1e-9 && b.Tool.Material == "starsteel", "all five tools = +50%, starsteel shown");
        Check(b.Workers == 5 && Math.Abs(b.SpeedMultiplier - 5 * 1.5) < 1e-9, "5 workers x 1.5 tools = 7.5x");
        Check(g.CanBuy("mining_worker5") == "Owned", "fifth worker is the last");
    }

    static void ShopProcessingUpgrades()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 100000000);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(30);
        string why;
        Check(content.Upgrade("woodcutting_thrift") == null && content.Upgrade("woodcutting_surplus") == null, "gathering has no thrift/surplus");
        var node = content.Skill("smithing").Nodes[0];
        double baseDouble = g.DoubleChance(node); // mastery's own
        Check(g.KeepChance(node) == 0 && Math.Abs(baseDouble - Mastery.DoubleChance(1)) < 1e-9, "only mastery's chances without upgrades");
        for (int i = 0; i < 10; i++) g.Buy("smithing_thrift", out why);
        for (int i = 0; i < 10; i++) g.Buy("smithing_surplus", out why);
        Check(g.State.UpgradeLevel("smithing_thrift") == 10 && g.State.UpgradeLevel("smithing_surplus") == 10, "both maxed");
        Check(Math.Abs(g.KeepChance(node) - 0.20) < 1e-9 && Math.Abs(g.DoubleChance(node) - baseDouble - 0.25) < 1e-9, "thrift 20% keep, surplus 25% double");
        Check(g.KeepChance(content.Skill("mining").Nodes[0]) == 0, "gathering nodes never keep inputs");

        // 2000 smelts: about 20% keep their ore (mastery's keep only starts at 50) and at least 25% double
        // (mastery adds its own 0.5% per level as it grows).
        g.State.Bank.Add("ore_copper", 2000);
        g.State.Bank.Add("ore_tin", 2000);
        g.StartSkill("smithing", "smelt_bronze", out why);
        int actions = 0, kept = 0, doubled = 0;
        g.ActionCompleted += info => { actions++; if (info.Preserved) kept++; if (info.Doubled) doubled++; };
        while (actions < 2000 && g.CurrentAction != null) g.Tick(1);
        Check(actions >= 2000, "2000 smelts done, got " + actions);
        Check(kept > 340 && kept < 460, "~400 of 2000 smelts kept their ore, got " + kept);
        Check(doubled > 440, "at least ~25% of smelts doubled, got " + doubled);
        Check(2000 - g.State.Bank.Count("ore_copper") == actions - kept, "kept smelts use no ore");
    }

    static void ShopSaveOffline()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(60);
        string why;
        g.Buy("woodcutting_worker2", out why);
        g.Buy("woodcutting_knowhow", out why);
        g.Buy("woodcutting_knowhow", out why);
        g.StartSkill("woodcutting", "tree_normal", out why);
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.UpgradeLevel("woodcutting_worker2") == 1 && s.UpgradeLevel("woodcutting_knowhow") == 2, "upgrades round trip");

        var g2 = new Game(content, s, new SystemRng(1));
        long logs = s.Bank.Count("log_normal");
        OfflineProgress.Apply(g2, 300);
        // 300 s / (3 s / (2 x 1.10)) = 220 chops
        Check(s.Bank.Count("log_normal") - logs >= 220, "offline uses the boosts: " + (s.Bank.Count("log_normal") - logs));

        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d.Remove("upgrades");
        Check(SaveSerializer.FromJson(Json.Write(d)).Upgrades.Count == 0, "older saves load with no upgrades");
    }

    static void UssColours()
    {
        // Every cosmetic and item category has its rules; skill colours come from content (SkillDef.Color).
        var uss = File.ReadAllText("Assets/Resources/UI/Rovlem.uss");
        foreach (ItemCategory cat in Enum.GetValues(typeof(ItemCategory)))
            Check(uss.Contains(".tone-cat-" + cat.ToString().ToLowerInvariant() + " {"), "USS colour for item category " + cat);
        foreach (var c in content.CosmeticList)
            Check(c.IsDefault || c.Slot == CosmeticSlot.Cursor || uss.Contains("." + c.Id + " "), "USS rules for cosmetic " + c.Id);
        // Cursors are sprites set by CursorSkin: each one needs its hotspot there, and CursorSkin names real cursors.
        var cursorSkin = File.ReadAllText("Assets/Scripts/Game/UI/CursorSkin.cs");
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Cursor))
            Check(c.IsDefault || cursorSkin.Contains("{ \"" + c.Id + "\", new Look("), "CursorSkin look for " + c.Id);
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(cursorSkin, @"\{ ""(\w+)"", new Look\("))
            Check(content.Cosmetic(m.Groups[1].Value) != null, "CursorSkin names unknown cosmetic " + m.Groups[1].Value);
        // Each slot's Appearance preview (AppearancePanel.Preview) is styled by its own selector.
        var preview = new Dictionary<CosmeticSlot, string>
        {
            { CosmeticSlot.Frame, ".frame-swatch." }, { CosmeticSlot.Background, ".bg-swatch." }, { CosmeticSlot.Button, ".btn-swatch." },
        };
        foreach (var c in content.CosmeticList)
        {
            string sel;
            if (!c.IsDefault && preview.TryGetValue(c.Slot, out sel)) Check(uss.Contains(sel + c.Id), "USS preview " + sel + c.Id);
            if (!c.IsDefault && c.Slot == CosmeticSlot.Button)
                foreach (var state in new[] { "", "_hover", "_pressed" })
                    Check(uss.Contains("resource(\"Art/Buttons/" + c.Id + "_primary" + state + "\")"), "USS sprite for " + c.Id + "_primary" + state);
            if (!c.IsDefault && c.Slot == CosmeticSlot.Background)
                Check(uss.Contains("resource(\"Art/Backgrounds/" + c.Id + "\")"), "USS tile for " + c.Id);
        }
        // CosmeticFx (moving cosmetics) names real cosmetics.
        var fx = File.ReadAllText("Assets/Scripts/Game/UI/CosmeticFx.cs");
        int fxIds = 0;
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(fx, @"\{ ""(\w+)"", FxKind\.(\w+) \}"))
        {
            fxIds++;
            Check(content.Cosmetic(m.Groups[1].Value) != null, "CosmeticFx names unknown cosmetic " + m.Groups[1].Value);
        }
        Check(fxIds > 0, "CosmeticFx kinds found");

        // Colours live in variables so themes reach them: outside "--name: value;" declarations only
        // black (shadows) and transparent rgba are allowed. A variable must not point at itself.
        var rx = System.Text.RegularExpressions.RegexOptions.Singleline;
        var rules = System.Text.RegularExpressions.Regex.Replace(uss, @"/\*.*?\*/", "", rx);
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(rules, @"(--[\w-]+)\s*:\s*var\(\1\)"))
            Check(false, "USS variable refers to itself: " + m.Value);
        rules = System.Text.RegularExpressions.Regex.Replace(rules, @"--[\w-]+\s*:[^;]*;", "");
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(rules, @"#[0-9a-fA-F]{3,8}\b|rgba\((?!0, 0, 0,)[^)]*\)"))
            Check(false, "hard-coded USS colour " + m.Value + " (use a palette variable)");
    }

    static void CosmeticsRules()
    {
        var g = NewGame();
        foreach (CosmeticSlot slot in Enum.GetValues(typeof(CosmeticSlot)))
        {
            var def = g.EquippedCosmetic(slot);
            Check(def != null && def.IsDefault && g.OwnsCosmetic(def.Id), slot + ": default equipped and owned");
        }
        string why;
        Check(!g.EquipCosmetic("theme_ember"), "can't equip what you don't own");
        Check(!g.BuyCosmetic("theme_ember", out why) && why.StartsWith("Need"), "too poor: " + why);
        Check(g.CanBuyCosmetic("theme_stone") == "Owned", "default is owned");

        g.State.Bank.Add(ItemIds.Coins, 60000);
        Check(g.BuyCosmetic("theme_ember", out why), "buy: " + why);
        Check(g.State.Coins == 10000, "cost taken: " + g.State.Coins);
        Check(g.State.Stats.Get(Stat.CoinsSpent) == 50000 && g.State.Stats.Get(Stat.CosmeticBought("theme_ember")) == 1, "counted in stats");
        Check(g.CanBuyCosmetic("theme_ember") == "Owned", "no double buy");
        Check(g.EquippedCosmetic(CosmeticSlot.Theme).Id == "theme_stone", "buying doesn't equip");

        int changes = 0;
        g.CosmeticsChanged += c => changes++;
        Check(g.EquipCosmetic("theme_ember") && g.EquippedCosmetic(CosmeticSlot.Theme).Id == "theme_ember", "equip");
        Check(g.EquippedCosmetic(CosmeticSlot.Frame).IsDefault, "other slot untouched");
        Check(g.EquipCosmetic("theme_stone") && !g.State.Cosmetics.Equipped.ContainsKey(CosmeticSlot.Theme), "default clears the slot");
        Check(g.UnlockCosmetic("frame_gilded") && !g.UnlockCosmetic("frame_gilded"), "grant once");
        Check(g.EquipCosmetic("frame_gilded") && g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_gilded", "equip granted");
        Check(changes == 4, "change events: " + changes);
        g.UnlockCosmetic("bg_night_sky");
        g.UnlockCosmetic("button_neon_fill");
        Check(g.EquipCosmetic("bg_night_sky") && g.EquipCosmetic("button_neon_fill"), "equip background and button");
        Check(g.EquippedCosmetic(CosmeticSlot.Background).Id == "bg_night_sky" && g.EquippedCosmetic(CosmeticSlot.Button).Id == "button_neon_fill"
              && g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_gilded", "each slot keeps its own");
        Check(!g.EquipCosmetic("bg_embers"), "can't equip an unowned background");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        g.UnlockCosmetic("cursor_comet");
        Check(g.EquipCosmetic("cursor_comet") && g.EquippedCosmetic(CosmeticSlot.Cursor).Id == "cursor_comet", "equip a cursor");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Cosmetics.Equipped[CosmeticSlot.Cursor] == "cursor_comet", "cursor saved");
        Check(back.Cosmetics.Equipped[CosmeticSlot.Background] == "bg_night_sky" && back.Cosmetics.Equipped[CosmeticSlot.Button] == "button_neon_fill", "new slots saved");
    }

    static void CosmeticsSave()
    {
        var g = NewGame();
        g.UnlockCosmetic("theme_frost");
        g.EquipCosmetic("theme_frost");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Cosmetics.Owned.Contains("theme_frost") && s.Cosmetics.Equipped[CosmeticSlot.Theme] == "theme_frost", "round trip");

        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d.Remove("cosmetics");
        var old = new Game(content, SaveSerializer.FromJson(Json.Write(d)), new SystemRng(1));
        Check(old.EquippedCosmetic(CosmeticSlot.Theme).IsDefault, "older saves load with defaults");

        // Removed or unowned cosmetics fall back to the default instead of breaking the UI.
        var bad = NewGame();
        bad.State.Cosmetics.Equipped[CosmeticSlot.Theme] = "theme_gone";
        bad.State.Cosmetics.Equipped[CosmeticSlot.Frame] = "frame_iron";
        Check(bad.EquippedCosmetic(CosmeticSlot.Theme).IsDefault && bad.EquippedCosmetic(CosmeticSlot.Frame).IsDefault, "invalid equips fall back");
        bad.State.Cosmetics.Equipped[CosmeticSlot.Theme] = "frame_gilded";
        bad.UnlockCosmetic("frame_gilded");
        Check(bad.EquippedCosmetic(CosmeticSlot.Theme).IsDefault, "wrong-slot equip falls back");
    }

    static WikiEntry First(Wiki w, string q) { var r = w.Search(q); return r.Count > 0 ? r[0] : null; }

    static void WikiSearch()
    {
        var w = new Wiki(content);
        int expected = content.ItemList.Count + content.SkillList.Count + content.MonsterList.Count + content.PetList.Count + content.UpgradeList.Count + content.QuestList.Count + 4; // 4 topics: Gathering, Processing, Combat, Mastery
        foreach (var s in content.SkillList) expected += s.Nodes.Count;
        Check(w.Entries.Count == expected && w.Search("", 1000).Count == expected, "every thing has an entry");
        var e = First(w, "bronze bar");
        Check(e != null && e.Id == "bar_bronze", "exact name first: " + (e != null ? e.Id : "none"));
        e = First(w, "copper");
        Check(e != null && e.Kind == WikiKind.Item && e.Id == "ore_copper", "item before its node: " + (e != null ? e.Id : "none"));
        Check(w.Search("copper").Exists(x => x.Id == "rock_copper"), "node found too");
        e = First(w, "cooper ore");
        Check(e != null && e.Id == "ore_copper", "typo forgiven");
        e = First(w, "feathers");
        Check(e != null && e.Id == "feather", "plural forgiven");
        Check(w.Search("pet").Count >= content.PetList.Count, "keyword: pet");
        Check(w.Search("xqzv").Count == 0, "nonsense finds nothing");
        Check(w.Search("goblin").Exists(x => x.Id == "coins"), "drops are searchable by monster");
    }

    static void WikiNodeLayout()
    {
        var w = new Wiki(content);
        var g = NewGame();
        var oak = content.Node("woodcutting", "tree_oak");
        var p = w.Page(w.Find(WikiKind.Node, oak.Id), g);
        // Skill, level and both xps are chips; the skill chip links to its page, the level is red below it.
        Check(p.Chips.Count == 4 && p.Chips[0].Link != null && p.Chips[0].Link.Id == "woodcutting", "skill chip links: " + p.Chips.Count);
        Check(p.Chips[1].Text == "Lv " + oak.LevelRequired && p.Chips[1].Tone == Wiki.ToneBad, "level chip");
        Check(p.Chips[2].Icon == WikiIcons.Xp && p.Chips[3].Icon == WikiIcons.Mastery, "xp and mastery xp chips");
        string text = TipText(p);
        foreach (var gone in new[] { "|Skill|", "Level needed", "Action time", "XP per action", "|Mastery|", "Selling it all", "Mastery 25", "you have" })
            Check(!text.Contains(gone), "node page drops " + gone);
        var speed = p.Sections[0].Lines[0];
        Check(speed.Label == "Current harvest speed" && speed.Base == Format.Seconds(oak.ActionSeconds), "speed with its base");
        Check(p.Sections[0].Lines.Exists(l => l.Label == "Current double output chance" && l.Base == Format.Percent(Mastery.DoubleChance(1)) && !l.Value.Contains("(")), "double output: percent only, with base");
        Check(text.Contains("Gives|1 × Oak Logs|100%"), "gives: amount, name and chance: " + text);
        // Recipes add the keep chance; their needs are per action only.
        var bar = content.Node("smithing", "smelt_bronze");
        var rp = w.Page(w.Find(WikiKind.Node, bar.Id), g);
        Check(rp.Sections[0].Lines.Exists(l => l.Label == "Current keep materials chance" && l.Base != null), "keep chance with base");
        Check(rp.Sections.Find(x => x.Title == "Needs").Lines.TrueForAll(l => l.Value.EndsWith("per action")), "needs: per action only");
    }

    static void WikiPages()
    {
        var w = new Wiki(content);
        var g = NewGame();
        foreach (var e in w.Entries)
        {
            var p = w.Page(e, g);
            Check(p.Sections.Count > 0 && p.Summary != null, "page for " + e.Kind + " " + e.Id);
            foreach (var s in p.Sections) foreach (var l in s.Lines) if (l.Link != null) Check(w.Find(l.Link.Kind, l.Link.Id) != null, "link " + l.Link.Id);
        }
        var copper = w.Page(w.Find(WikiKind.Item, "ore_copper"), g);
        string all = "";
        foreach (var s in copper.Sections) foreach (var l in s.Lines) all += s.Title + ">" + l.Label + "=" + l.Value + "\n";
        Check(all.Contains("Where to get it>Mining: Copper") && all.Contains("Dropped by Goblin"), "copper sources:\n" + all);
        Check(all.Contains("Used for>Smithing: Bronze"), "copper uses smithing");
        Check(all.Contains("Sells for=2g"), "sell price");
    }

    static void DevSpawn()
    {
        var g = NewGame();
        Check(g.DevGive("bar_steel", 250) == 250 && g.State.Bank.Count("bar_steel") == 250, "spawned into bank");
        Check(!Completion.HasItem(g.State, "bar_steel") && g.State.Stats.Get(Stat.DevSpawned("bar_steel")) == 250, "not counted as obtained");
        Check(g.DevGive("bar_steel", -1000) == -250 && g.State.Bank.Count("bar_steel") == 0, "remove clamps to owned");
        Check(g.DevGive("nope", 5) == 0, "unknown item ignored");
        g.DevGive(ItemIds.Coins, 1000000);
        g.DevGive("bar_bronze", 10);
        string why;
        Check(g.Buy("woodcutting_tool_bronze", out why), "spawned coins spend: " + why);
    }

    static void DevInfinite()
    {
        var g = NewGame();
        g.DevInfiniteResources = true;
        string why;
        SkillDef sk = null; NodeDef node = null;
        foreach (var s in content.SkillList) foreach (var n in s.Nodes)
            if (node == null && n.Inputs.Count > 0 && n.LevelRequired <= 1 && n.Theft == null) { sk = s; node = n; }
        Check(g.StartSkill(sk.Id, node.Id, out why), "processing starts with an empty bank: " + why);
        g.Tick(node.ActionSeconds * 3.5);
        Check(g.State.Stats.Get(Stat.NodeActions(node.Id)) >= 3 && g.CurrentAction != null, "keeps going without materials");
        foreach (var i in node.Inputs) Check(g.State.Bank.Count(i.ItemId) == 0, "nothing goes negative");
        Check(g.Buy("woodcutting_tool_bronze", out why) && g.State.Coins == 0, "upgrades are free: " + why);
        g.StopAction(null);
        g.DevGive("bar_steel", 5);
        Check(g.SellItem("bar_steel", 5) > 0 && g.State.Bank.Count("bar_steel") == 0, "selling still takes the items");
        g.DevInfiniteResources = false;
        Check(!g.State.Bank.Has("bar_steel") && g.CanStartSkill(sk.Id, node.Id) != null, "checks are real again");
    }

    static void DevLevels()
    {
        var g = NewGame();
        g.DevSetAllLevels(XpTable.MaxLevel);
        foreach (var s in content.SkillList) Check(g.State.Level(s.Id) == XpTable.MaxLevel, s.Id + " maxed");
        foreach (var s in content.SkillList)
            if (s.HasRanks) Check(Ranks.Of(g.State, s.Id) == s.Ranks.Count - 1, s.Id + " at its top rank");
        string style = null;
        foreach (var s in content.SkillList) if (style == null && content.TalentsFor(s.Id).Count > 0) style = s.Id;
        g.State.Talents[content.TalentsFor(style)[0].Id] = 1;
        g.State.PlayerHp = PlayerHealth.Max(g.State);
        g.DevSetAllLevels(1);
        foreach (var s in content.SkillList) Check(g.State.Level(s.Id) == 1 && g.State.Skill(s.Id).Xp == 0, s.Id + " reset");
        foreach (var s in content.SkillList) Check(Ranks.Of(g.State, s.Id) == 0, s.Id + " rank reset");
        SkillDef career = null;
        foreach (var s in content.SkillList) if (career == null && s.HasRanks) career = s;
        g.DevSetLevel(career.Id, career.Ranks[Ranks.Practitioner].Level);
        Check(Ranks.Of(g.State, career.Id) == Ranks.Practitioner, "rank follows a middle level");
        Check(Talents.PointsSpent(content, g.State, style) == 0, "spent skill points refunded");
        Check(g.State.PlayerHp <= PlayerHealth.Max(g.State), "HP kept within the new max");
    }

    /// <summary>Rolls fixed values: NextDouble always returns Value, Range returns its max.</summary>
    sealed class FixedRng : IRng
    {
        public double Value;
        public double NextDouble() { return Value; }
        public int Range(int a, int b) { return b; }
    }

    static void TheftLoot()
    {
        Check(Rarity.Of(1) == DropRarity.Always && Rarity.Of(0.25) == DropRarity.Common && Rarity.Of(0.2499) == DropRarity.Uncommon, "common from 25%");
        Check(Rarity.Of(0.05) == DropRarity.Uncommon && Rarity.Of(0.01) == DropRarity.Rare && Rarity.Of(0.005) == DropRarity.VeryRare, "rare from 1%");
        Check(Rarity.Name(DropRarity.VeryRare) == "Very rare" && Rarity.Key(DropRarity.VeryRare) == "veryrare", "names and keys");
        Check(Format.Percent(0.3) == "30%" && Format.Percent(0.005) == "0.5%" && Format.Qty(new Drop("x", 2, 4)) == "×2–4" && Format.Qty(new Drop("x", 3, 3)) == "×3", "percent and qty");

        // Every mark pays coins always, plus at least two chance drops, at least one of them rare or rarer.
        foreach (var n in content.Skill("thieving").Nodes)
        {
            bool coins = false; int chance = 0; bool rare = false;
            foreach (var d in n.Outputs)
            {
                if (d.ItemId == ItemIds.Coins && Rarity.Of(d) == DropRarity.Always) coins = true;
                if (d.Chance < 1) chance++;
                if (Rarity.Of(d) >= DropRarity.Rare) rare = true;
            }
            Check(coins && chance >= 2 && rare, n.Id + ": coins, 2+ chance drops, a rare one");
        }

        // The wiki shows each drop as "amount × name" with its chance, under a loot heading.
        var g = NewGame();
        var w = new Wiki(content);
        string text = TipText(w.Page(w.Find(WikiKind.Node, "npc_merchant"), g));
        Check(text.Contains("Loot (per successful pickpocket)|1 × Gold Ring|0.5%"), "wiki loot chance: " + text);
        Check(text.Contains("|5–15 × Coins|100%"), "coins always");
    }

    static void TheftChance()
    {
        var farmer = content.Node("thieving", "npc_farmer");
        Check(Math.Abs(TheftDef.Chance(farmer, 1, 1) - (0.50 + 0.005)) < 1e-9, "50% + mastery at the NPC's level");
        Check(Math.Abs(TheftDef.Chance(farmer, 21, 1) - (0.50 + 0.20 + 0.005)) < 1e-9, "+1% per level above");
        Check(TheftDef.Chance(farmer, 99, 99) == 1.0, "capped at 100%");
        var noble = content.Node("thieving", "npc_noble");
        Check(TheftDef.Chance(noble, 99, 99) == 1.0 && TheftDef.Chance(noble, 75, 50) == 1.0, "every NPC reaches 100% (idle-safe)");
        Check(TheftDef.Chance(noble, 50, 1) < 0.6, "a new NPC is risky");
        Check(noble.Theft != null && noble.LevelRequired == 50, "noble is a mark");
    }

    static void TheftHitRange()
    {
        var t = content.Node("thieving", "npc_farmer").Theft;
        Check(t.MinHit == 2 && t.MaxHit == 10, "farmer hits 2-10");
        foreach (int m in new[] { 1, 50, 99 })
        {
            Check(t.RollHit(0, m) == t.MinHit && t.RollHit(0.999999, m) == t.MaxHit, "roll covers min..max at mastery " + m);
            int prev = 0;
            for (double u = 0; u < 1; u += 0.01) { int h = t.RollHit(u, m); Check(h >= prev && h >= t.MinHit && h <= t.MaxHit, "monotonic, in range"); prev = h; }
        }
        Check(t.RollHit(0.5, 1) > t.RollHit(0.5, 50) && t.RollHit(0.5, 50) > t.RollHit(0.5, 99), "same roll hits lower with mastery");
        double a1 = t.AverageHit(1), a50 = t.AverageHit(50), a99 = t.AverageHit(99);
        Check(a1 > a50 && a50 > a99, "average falls with mastery: " + a1 + " " + a50 + " " + a99);
        Check(Math.Abs(a50 - 6) < 0.2, "mid mastery is about even: " + a50);
        // Average matches sampling.
        double sum = 0; int n = 100000;
        for (int i = 0; i < n; i++) sum += t.RollHit((i + 0.5) / n, 99);
        Check(Math.Abs(sum / n - a99) < 0.01, "AverageHit matches the roll: " + sum / n + " vs " + a99);
        foreach (var node in content.Skill("thieving").Nodes)
            Check(node.Theft.MinHit >= 1 && node.Theft.MinHit < node.Theft.MaxHit, node.Id + ": real range");
    }

    static void TheftPlay()
    {
        // Always succeed: coins and XP every 2.5 s.
        var rng = new FixedRng { Value = 0.5 }; // under the 55% chance, over the double-loot and pet rolls
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        string why;
        Check(g.StartSkill("thieving", "npc_farmer", out why), "start: " + why);
        g.Tick(10);
        Check(g.State.Coins >= 4 * 1 && g.State.Skill("thieving").Xp == 4 * 6, "4 successes: coins and xp");

        // Always fail (roll 0.999 at mastery 1): no loot, damage 10 (max), stunned 3 s, so 2.5 + 3 s per attempt.
        g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 });
        int fails = 0, hurt = 0;
        g.ActionCompleted += i => { if (i.Failed) { fails++; hurt += i.Damage; } };
        g.StartSkill("thieving", "npc_farmer", out why);
        double max = PlayerStature.Max(g.State);
        g.Tick(2.5);
        Check(fails == 1 && hurt == 10 && g.State.PlayerStature == max - 10 && g.State.PlayerHp < 0 && g.State.Stats.Get(Stat.ItemGained(ItemIds.Coins)) == 0 && g.State.Skill("thieving").Xp == 6 * GameRules.TheftFailXp, "fail: Stature down (not HP), no loot, 25% xp");
        var sa = (SkillAction)g.CurrentAction;
        Check(Math.Abs(sa.StunLeft - 3) < 1e-9 && sa.Progress01 == 0, "stunned 3 s");
        g.ActiveClick();
        Check(Math.Abs(sa.StunLeft - 3) < 1e-9, "clicks don't skip the stun");
        g.Tick(5.5);
        Check(fails == 2, "next attempt after stun + action time");

        // No tea: knocked out at 0 Stature. A long stun, Stature refilled, and the action carries on.
        bool ko = false;
        g.ActionCompleted += i => { if (i.KnockedOut) ko = true; };
        while (!ko && fails < 100) g.Tick(0.5);
        Check(ko && g.CurrentAction == sa && g.State.Stats.Get(Stat.KnockedOut) == 1, "knocked out, still thieving");
        Check(g.State.PlayerStature == max && sa.KnockedOut && sa.StunLeft > GameRules.KnockoutStunSeconds - 0.5, "refilled, long stun: " + sa.StunLeft);
        // The knockout survives a save.
        g.SyncState();
        var sa2 = (SkillAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State))).CurrentAction;
        Check(sa2.KnockedOut && Math.Abs(sa2.StunLeft - sa.StunLeft) < 1e-6, "knockout kept in the save");
        int before = fails;
        g.Tick(GameRules.KnockoutStunSeconds - 1);
        Check(fails == before && sa.KnockedOut, "no attempts while knocked out");
        g.Tick(4);
        Check(fails == before + 1 && !sa.KnockedOut, "back at it after the stun, a normal stun next");

        // With tea it drinks and doesn't get knocked out.
        g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 });
        g.State.Bank.Add("nettle_tea", 50);
        g.State.Bank.Add("bread", 50);
        g.State.FoodItemId = "bread";
        Check(!g.SetTea("bread") && g.SetTea("nettle_tea") && g.State.TeaItemId == "nettle_tea", "only teas go in the tea slot");
        int drunk = 0;
        g.FoodEaten += f => { if (f.Id == "nettle_tea") drunk++; };
        g.StartSkill("thieving", "npc_farmer", out why);
        g.Tick(600);
        Check(drunk > 0 && drunk == 50 - g.State.Bank.Count("nettle_tea") && drunk == g.State.Stats.Get(Stat.TeaDrunk), "drinks tea: " + drunk);
        Check(g.State.Stats.Get(Stat.KnockedOut) == 0 && g.State.Bank.Count("bread") == 50, "not knocked out, bread untouched");
    }

    static void StatureTeas()
    {
        // Max Stature grows with Thieving; HP plays no part.
        var g = NewGame();
        Check(PlayerStature.Max(g.State) == GameRules.StatureBase + GameRules.StaturePerThievingLevel, "level 1 max");
        g.DevSetLevel("thieving", 99);
        Check(PlayerStature.Max(g.State) == GameRules.StatureBase + 99 * GameRules.StaturePerThievingLevel, "level 99 max");
        g.State.PlayerStature = PlayerStature.Max(g.State);
        g.DevSetLevel("thieving", 1);
        Check(g.State.PlayerStature == PlayerStature.Max(g.State), "kept within the new max");

        // Teas: brewed by Cooking from a foraged plant, each restoring more and unlocking later; Food that heals no HP.
        int prevStature = 0, prevLevel = 0, teas = 0;
        foreach (var it in content.ItemList)
        {
            if (it.Stature <= 0) continue;
            teas++;
            var brew = content.Node("cooking", "brew_" + it.Id);
            Check(brew != null && brew.Outputs[0].ItemId == it.Id && brew.Inputs.Count == 1, it.Id + " is brewed by Cooking");
            Check(it.Category == ItemCategory.Food && it.Heal == 0, it.Id + " is a tea, not HP food");
            Check(it.Stature > prevStature && brew.LevelRequired > prevLevel, it.Id + " restores more and unlocks later");
            prevStature = it.Stature;
            prevLevel = brew.LevelRequired;
        }
        Check(teas == 6, "six teas: " + teas);

        // A tea can't be both; Validate says so.
        var c = ContentDb.CreateDefault();
        c.Item("nettle_tea").Heal = 10;
        Check(c.Validate().Exists(e => e.Contains("not both")), "Validate: heals or restores, not both");

        // Saved; Sell all keeps the tea you drink; selling the last one clears the slot.
        g = NewGame();
        g.State.Bank.Add("berry_tea", 3);
        Check(g.SetTea("berry_tea") && g.TeaChoices().Count == 1 && !g.SellsWithAll("berry_tea"), "tea slot set and kept from Sell all");
        g.State.PlayerStature = 42.5;
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.TeaItemId == "berry_tea" && back.PlayerStature == 42.5, "tea and Stature saved");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0))).PlayerStature < 0, "new profile: full");
        g.SellItem("berry_tea", 3);
        Check(g.State.TeaItemId == null, "selling the last tea clears the slot");
    }

    static void TheftOffline()
    {
        var g = NewGame();
        string why;
        g.StartSkill("thieving", "npc_farmer", out why);
        g.State.Bank.Add("nettle_tea", 200);
        g.State.TeaItemId = "nettle_tea";
        var r = OfflineProgress.Apply(g, 3600);
        long coins;
        r.Items.TryGetValue(ItemIds.Coins, out coins);
        Check(coins > 0 && r.Xp.ContainsKey("thieving"), "offline thieving earns coins and xp");
        Check(g.State.Stats.Get(Stat.SkillFails("thieving")) > 0, "some attempts fail at level 1");
    }

    static void QueueSteps()
    {
        var g = NewGame();
        g.State.Bank.Add("ore_copper", 3);
        g.State.Bank.Add("ore_tin", 3);
        var msgs = new List<string>();
        g.QueueMessage += m => msgs.Add(m);
        g.Enqueue(QueueEntry.Skill("smithing", "smelt_bronze", 60));
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 5));
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 1));
        g.StartQueue();
        Check(g.QueueRunning && ((SkillAction)g.CurrentAction).Node.Id == "smelt_bronze", "starts the first step");
        g.Tick(6.01); // 3 bars at 2 s, then out of ores
        Check(g.State.Bank.Count("bar_bronze") >= 3, "smelted everything");
        Check(((SkillAction)g.CurrentAction).Node.Id == "tree_normal", "moved on when out of materials");
        for (int i = 0; i < 20; i++) g.Tick(1);
        Check(g.State.Bank.Count("log_normal") == 5 || g.State.Bank.Count("log_normal") == 6, "5 chops then moved on: " + g.State.Bank.Count("log_normal"));
        Check(((SkillAction)g.CurrentAction).Node.Id == "rock_copper", "now mining");
        for (int i = 0; i < 70; i++) g.Tick(1);
        Check(g.IsIdle && !g.QueueRunning && g.State.Queue.Count == 0, "idle after the last step");
        Check(msgs.Contains("Queue finished"), "finished message");
    }

    static void QueueMore()
    {
        var g = NewGame();
        string why;
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_oak", 60, QueueLimit.Actions, 5)); // needs level 15
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 120, QueueLimit.Level, 5));
        g.StartQueue();
        Check(((SkillAction)g.CurrentAction).Node.Id == "tree_normal", "skips a step it can't start");

        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.QueueActive != null && s.QueueActive.Limit == QueueLimit.Level && s.QueueActive.Amount == 5, "running step saved");
        var g2 = new Game(content, s, new SystemRng(1));
        OfflineProgress.Apply(g2, 3600);
        Check(s.Level("woodcutting") >= 5 && g2.IsIdle && !g2.QueueRunning, "offline runs until level 5, then stops");

        g.StartSkill("mining", "rock_copper", out why);
        Check(!g.QueueRunning, "starting something by hand pauses the queue");
        g.Enqueue(QueueEntry.Combat("chicken", 60, QueueLimit.Actions, 2));
        g.StartQueue();
        Check(g.CurrentAction is CombatAction, "combat step");
        g.StopAction();
        Check(!g.QueueRunning && g.IsIdle, "Stop pauses the queue");
        g.Enqueue(QueueEntry.Skill("mining", "rock_tin", 60));
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 60));
        g.MoveQueued(1, -1);
        Check(g.State.Queue[0].NodeId == "rock_copper", "reorder");
        g.RemoveQueued(0);
        Check(g.State.Queue.Count == 1 && g.State.Queue[0].NodeId == "rock_tin", "remove");
    }

    static void AchievementsUnlock()
    {
        Check(content.AchievementList.Count > 50, "plenty of achievements: " + content.AchievementList.Count);
        Check(content.Achievement("lvl_thieving_99") != null && content.Achievement("kill_goblin_100") != null, "made for every skill and monster");
        var g = NewGame();
        g.Now = () => T0;
        var got = new List<string>();
        g.AchievementUnlocked += a => got.Add(a.Id);
        g.Tick(1);
        Check(got.Count == 0, "nothing unlocks on a fresh profile: " + string.Join(",", got));
        got.Clear();
        g.State.Skill("mining").Xp = XpTable.XpForLevel(25);
        long coins = g.State.Coins;
        g.Tick(1);
        Check(got.Contains("lvl_mining_10") && got.Contains("lvl_mining_25") && !got.Contains("lvl_mining_50"), "level achievements: " + string.Join(",", got.ToArray()));
        Check(g.State.Coins == coins + 100 + 1000, "rewards paid: " + (g.State.Coins - coins));
        int n = got.Count;
        g.Tick(5);
        Check(got.Count == n, "never twice");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Achievements.ContainsKey("lvl_mining_25") && s.Achievements["lvl_mining_25"] == T0, "saved with date");
        foreach (var a in content.AchievementList) Check(a.Target > 0 && a.Value(g.State) >= 0, a.Id + " evaluates");
    }

    static void LoopUses()
    {
        var cook = content.Node("cooking", "cook_shrimp");
        Check(cook.Inputs.Count == 1 && cook.Inputs[0].ItemId == "raw_shrimp" && cook.Xp == 12, "cooking takes only raw food, 12 xp");
        foreach (var u in content.UpgradeList)
            if (u.Kind == UpgradeKind.Tool) Check(u.Materials.Count == 1 && u.Materials[0].ItemId == "bar_" + u.Material, u.Id + " costs its bars");
        // Combat feeds the other skills: each monster drops coins and at least one material.
        foreach (var m in content.MonsterList)
        {
            bool coins = false, mat = false;
            foreach (var d in m.Drops) { if (d.ItemId == ItemIds.Coins) coins = true; if (content.IsMaterial(d.ItemId)) mat = true; }
            Check(coins && mat, m.Id + " drops coins and materials");
        }
        // Daily "Make" task hint names what's missing.
        var g = NewGame();
        var t = new DailyTask { Kind = DailyKind.Make, SkillId = "cooking", TargetId = "shrimp", Amount = 10 };
        Check(Dailies.MissingMaterials(g, t) == "Raw Shrimp", "missing raw shrimp: " + Dailies.MissingMaterials(g, t));
        g.State.Bank.Add("raw_shrimp", 1);
        Check(Dailies.MissingMaterials(g, t) == null, "nothing missing");
        Check(Dailies.MissingMaterials(g, new DailyTask { Kind = DailyKind.Train, SkillId = "cooking", Amount = 60 }) == null, "only Make tasks");
    }

    static void BankCustomTabs()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 10);
        g.State.Bank.Add("bronze_sword", 1);
        g.State.Bank.Add("bar_bronze", 5);
        Check(g.AddBankTab("  Smithing stuff  ", "bar_bronze") == 0, "first tab");
        Check(g.State.BankTabs[0].Name == "Smithing stuff" && g.State.BankTabs[0].IconId == "bar_bronze", "name trimmed, icon kept");
        Check(g.AddBankTab("", "no_such_item") == 1 && g.State.BankTabs[1].Name == "Tab 2" && g.State.BankTabs[1].IconId == null, "blank name and unknown icon");
        Check(g.EditBankTab(1, "  ", "log_normal") && g.State.BankTabs[1].Name == "" && g.BankTabLabel(1) == "Tab 2", "blank name with icon stays icon-only");
        Check(g.EditBankTab(1, "A name far too long for a tab", "log_normal") && g.State.BankTabs[1].Name.Length <= Game.MaxBankTabName, "long name cut");
        g.SetItemBankTab("bar_bronze", 0);
        g.SetItemBankTab("bronze_sword", 0);
        g.SetItemBankTab("log_normal", 1);
        Check(g.BankTabOf("bar_bronze") == 0 && g.BankTabOf("log_normal") == 1 && g.BankTabOf("coal") == -1, "items filed");
        g.SetItemBankTab("bronze_sword", 1);
        Check(g.BankTabOf("bronze_sword") == 1 && !g.State.BankTabs[0].Items.Contains("bronze_sword"), "an item is in one tab only");
        g.SetLocked("bar_bronze", true);
        Check(g.ValueOfSellAllInBankTab(0) == 0, "locked items in a tab don't count");
        Check(g.ValueOfSellAllInBankTab(1) == 20 && g.SellAllInBankTab(1) == 20, "sell all in a custom tab");
        Check(g.State.Bank.Count("bar_bronze") == 5 && g.BankTabOf("log_normal") == 1, "other tab kept, items stay filed when sold out");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.BankTabs.Count == 2 && s.BankTabs[0].Name == "Smithing stuff" && s.BankTabs[0].Items.Contains("bar_bronze")
            && s.BankTabs[1].IconId == "log_normal", "tabs saved");
        Check(g.MoveBankTab(0, 1) && g.State.BankTabs[1].Name == "Smithing stuff" && !g.MoveBankTab(1, 1), "tabs reorder");
        Check(g.RemoveBankTab(0) && g.State.BankTabs.Count == 1 && g.BankTabOf("log_normal") == -1, "removing a tab unfiles its items");
        for (int i = 0; i < Game.MaxBankTabs; i++) g.AddBankTab("t", null);
        Check(g.State.BankTabs.Count == Game.MaxBankTabs, "tab limit");
    }

    static void BankSlotsAndPlaceholders()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 10);
        g.State.Bank.Add("ore_copper", 5);
        g.State.Bank.Add("bar_bronze", 2);
        var slots = g.BankSlots(-1);
        int baseCount = slots.Count;
        Check(slots.Contains("log_normal") && slots.Contains("bar_bronze"), "every item gets a slot");
        g.MoveBankItem("bar_bronze", -1, 0);
        Check(g.BankSlots(-1)[0] == "bar_bronze", "dragged to the front");
        int logAt = g.BankSlots(-1).IndexOf("log_normal");
        g.MoveBankItem("bar_bronze", -1, logAt + 1);
        var after = g.BankSlots(-1);
        Check(after.IndexOf("bar_bronze") == after.IndexOf("log_normal") + 1, "dragged to just after logs");
        g.AddBankTab("Ores", "ore_copper");
        g.MoveBankItem("ore_copper", 0, 0);
        Check(g.BankTabOf("ore_copper") == 0 && !g.BankSlots(-1).Contains("ore_copper"), "dragged into a tab");
        Check(g.BankAllSlots()[0] == "ore_copper" && g.BankAllSlots().Count == baseCount, "All lists tabs first, nothing twice");

        g.State.Bank.TryRemove("log_normal", 10);
        Check(!g.BankSlots(-1).Contains("log_normal"), "placeholders are off by default: the slot goes");
        g.State.Bank.Add("log_normal", 10);
        g.SetBankPlaceholder("ore_copper", true);
        g.SetBankPlaceholder("bar_bronze", true);
        g.State.Bank.TryRemove("ore_copper", 5);
        Check(g.BankSlots(0).Contains("ore_copper") && g.IsBankPlaceholder("ore_copper"), "ran out: placeholder keeps the slot");
        g.State.Bank.Add("ore_copper", 3);
        Check(g.BankSlots(0)[0] == "ore_copper" && !g.IsBankPlaceholder("ore_copper") && !g.BankSlots(-1).Contains("ore_copper"), "refills its old slot");
        g.State.Bank.TryRemove("ore_copper", 3);
        Check(g.RemoveBankPlaceholder("ore_copper") && !g.BankSlots(0).Contains("ore_copper") && !g.HasBankPlaceholder("ore_copper"), "placeholder removed");
        Check(!g.RemoveBankPlaceholder("log_normal"), "a real stack isn't a placeholder");
        g.State.Bank.TryRemove("bar_bronze", 2);
        Check(g.IsBankPlaceholder("bar_bronze"), "another placeholder");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.BankOrder.Contains("bar_bronze") && s.BankPlaceholderItems.Contains("bar_bronze") && !s.BankPlaceholderItems.Contains("ore_copper"), "slots and settings saved");
        // Old saves: the single switch becomes per-item placeholders for the ghosts they had.
        var oldJson = SaveSerializer.ToJson(g.State).Replace("\"bankPlaceholderItems\"", "\"bankPlaceholders\":true,\"unusedOld\"");
        var old = SaveSerializer.FromJson(oldJson);
        Check(old.BankPlaceholderItems.Contains("bar_bronze") && !old.BankPlaceholderItems.Contains("log_normal"), "old switch migrated to the ghosts");
        g.SetBankPlaceholder("bar_bronze", false);
        Check(!g.BankSlots(-1).Contains("bar_bronze") && !g.HasBankPlaceholder("bar_bronze"), "turning an item's placeholder off clears its ghost");
        g.AddBankTab("B", null);
        Check(g.MoveBankTabTo(1, 0) && g.State.BankTabs[0].Name == "B", "tab dragged to the front");
    }

    static void BankLockSell()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 10);   // 1g, a material (Crafting totems)
        g.State.Bank.Add("bar_bronze", 5);    // 8g
        g.State.Bank.Add("shrimp", 4);        // 3g, food
        g.State.FoodItemId = "shrimp";
        g.State.Bank.Add("bronze_sword", 1);  // 10g, not a material
        g.State.Bank.Add("ore_tin", 3);       // 2g, a material
        g.SetLocked("bar_bronze", true);
        Check(g.SellItem("bar_bronze", 1) == 0 && g.State.Bank.Count("bar_bronze") == 5, "locked items don't sell");
        Check(g.ValueOfSellAll() == 26, "sell-all value skips locked and food");
        Check(g.ValueOfSellAll(ItemCategory.Equipment) == 10 && g.ValueOfSellAll(ItemCategory.Bar) == 0, "sell-all value per category");
        Check(g.SellAllUnlocked(ItemCategory.Equipment) == 10 && g.State.Bank.Count("log_normal") == 10, "category sell-all leaves other tabs");
        Check(g.ValueOfSellAll() == 16, "rest still sells");
        Check(g.SellAllUnlocked() == 16 && g.State.Bank.Count("log_normal") == 0, "sold the unlocked logs");
        Check(g.State.Bank.Count("bar_bronze") == 5 && g.State.Bank.Count("shrimp") == 4, "kept locked and food");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.LockedItems.Contains("bar_bronze"), "locks saved");
        g.SetLocked("bar_bronze", false);
        Check(g.SellItem("bar_bronze", 5) == 40, "unlocked sells again");
    }

    static void BankNewItems()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 3);
        Check(g.IsNewInBank("log_normal") && !g.IsNewInBank("ore_tin"), "a gained item is new; one not owned isn't");
        g.MarkBankSeen("log_normal");
        Check(!g.IsNewInBank("log_normal"), "seen items aren't new");
        g.State.Bank.Add("ore_tin", 1);
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.BankSeen.Contains("log_normal") && !s.BankSeen.Contains("ore_tin"), "bank seen saved");
        var d = Json.Parse(SaveSerializer.ToJson(g.State)) as Dictionary<string, object>;
        d.Remove("bankSeen");
        Check(SaveSerializer.FromJson(Json.Write(d)).BankSeen.Contains("ore_tin"), "older saves count the bank as seen");
    }

    static void SellNewItems()
    {
        var g = NewGame();
        g.State.Bank.Add("log_normal", 3);
        g.State.Bank.Add("coins", 100);
        Check(g.IsNewToSell("log_normal") && !g.IsNewToSell("coins") && g.NewToSellCount() == 1, "a new sellable item is new; coins never");
        g.MarkSellSeen("log_normal");
        Check(!g.IsNewToSell("log_normal") && g.NewToSellCount() == 0, "seen items aren't new");
        g.State.Bank.Add("ore_tin", 1);
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.SellSeen.Contains("log_normal") && !s.SellSeen.Contains("ore_tin"), "seen items saved, unseen stay new");
        var d = Json.Parse(SaveSerializer.ToJson(g.State)) as Dictionary<string, object>;
        d.Remove("sellSeen");
        var old = SaveSerializer.FromJson(Json.Write(d));
        Check(old.SellSeen.Contains("ore_tin"), "older saves count the bank as already seen");
    }

    static Game QueueGame()
    {
        var g = NewGame(3);
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 5));
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 1));
        g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 60, QueueLimit.Actions, 1000));
        g.StartQueue();
        return g;
    }

    static void QueueTickSize()
    {
        var small = QueueGame();
        for (int i = 0; i < 1500; i++) small.Tick(0.1);
        var big = QueueGame();
        big.Tick(150);
        var mixed = QueueGame();
        mixed.Tick(13.7); mixed.Tick(61); mixed.Tick(75.3);
        foreach (var id in new[] { "log_normal", "ore_copper" })
        {
            long a = small.State.Bank.Count(id), b = big.State.Bank.Count(id), c = mixed.State.Bank.Count(id);
            Check(a > 0 && Math.Abs(a - b) <= 1 && Math.Abs(a - c) <= 1, id + ": small " + a + ", big " + b + ", mixed " + c);
        }
        Check(Math.Abs(small.State.Stats.Get(Stat.SkillSeconds("fishing")) - big.State.Stats.Get(Stat.SkillSeconds("fishing"))) < 3.01,
            "the leftover goes on to the third step");
        double total = 0;
        foreach (var sk in new[] { "woodcutting", "mining", "fishing" }) total += big.State.Stats.Get(Stat.SkillSeconds(sk));
        Check(Math.Abs(total - 150) < 1e-6, "no time lost between steps: " + total);
        Check(Math.Abs(big.State.Stats.Get(Stat.SkillSeconds("mining")) - 60) < 1e-6, "minutes step runs exactly its minute");

        // Offline (60 s chunks) loses nothing at step changes either.
        var off = QueueGame();
        OfflineProgress.Apply(off, 150);
        Check(Math.Abs(off.State.Bank.Count("ore_copper") - small.State.Bank.Count("ore_copper")) <= 1, "offline matches live");
    }

    static void QueueEdit()
    {
        var g = NewGame();
        int changed = 0;
        g.QueueChanged += () => changed++;
        g.Enqueue(QueueEntry.DefaultFor(content.Node("woodcutting", "tree_normal")));
        Check(g.State.Queue[0].Limit == QueueLimit.UntilStops && g.State.Queue[0].Minutes == 60, "gathering default: 1 hour");
        g.Enqueue(QueueEntry.DefaultFor(content.Node("smithing", "smelt_bronze")));
        Check(g.State.Queue[1].Limit == QueueLimit.UntilStops && g.State.Queue[1].Minutes == 60, "processing default: 1 hour");
        g.Enqueue(QueueEntry.DefaultFor(content.Monster("chicken")));
        Check(g.State.Queue[2].IsCombat && g.State.Queue[2].Minutes == 60 && g.State.Queue[2].Amount == 50, "combat default: 1 hour or 50 kills");
        Check(g.State.Queue[2].LimitText() == "1h or 50 kills", "limit text: " + g.State.Queue[2].LimitText());
        changed = 0;
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.Actions && g.State.Queue[1].Amount == 100 && changed == 1, "cycle to actions, event fired");
        g.StepQueuedAmount(1, +1);
        Check(g.State.Queue[1].Amount == 150 && changed == 2, "+50 from 100");
        for (int i = 0; i < 20; i++) g.StepQueuedAmount(1, -1);
        Check(g.State.Queue[1].Amount == 10, "clamped at one step");
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.Level && g.State.Queue[1].Amount == 6, "level limit starts 5 above");
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.UntilStops, "back to no early stop");
        g.CycleQueuedLimit(2);
        Check(g.State.Queue[2].Limit == QueueLimit.UntilStops, "combat skips the level limit");
        changed = 0;
        g.StepQueuedAmount(99, 1);
        g.CycleQueuedLimit(-1);
        Check(changed == 0, "bad index ignored");
    }

    static void QueueDay()
    {
        var g = NewGame();
        string why;
        Check(g.QueueMinutesFree == 24 * 60, "empty queue: 24h free");
        Check(g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 23 * 60), out why), "23h of mining");
        Check(g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 120), out why) && g.State.Queue[1].Minutes == 60, "shortened to the free hour");
        Check(!g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 15), out why) && why.Contains("24 hours") && g.State.Queue.Count == 2, "full: " + why);
        g.StepQueuedMinutes(1, +1);
        Check(g.State.Queue[1].Minutes == 60, "can't grow past 24h");
        g.StepQueuedMinutes(0, -1);
        Check(g.State.Queue[0].Minutes == 22 * 60 && g.QueueMinutesFree == 60, "−1h");
        g.StepQueuedMinutes(1, 0);
        Check(g.State.Queue[1].Minutes == 120 && g.QueueMinutesFree == 0, "Max takes the free time");
        g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 60, "1h steps down to an hour: " + g.State.Queue[1].Minutes);
        g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 45, "then 15 min");
        for (int i = 0; i < 10; i++) g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 15, "at least 15 min");
        g.StepQueuedMinutes(1, +1);
        Check(g.State.Queue[1].Minutes == 30, "+15 under an hour");
        g.StepQueuedMinutes(1, 0);

        // The running step only counts what is left of it, so time frees up as it runs.
        g.StartQueue();
        Check(g.QueueMinutesFree == 0, "still full when it starts");
        g.Tick(3600);
        Check(g.QueueMinutesFree == 60, "an hour done, an hour free: " + g.QueueMinutesFree);
        Check(g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 60), out why), "room again");
        Check(Format.Minutes(90) == "1h 30m" && Format.Minutes(45) == "45m" && Format.Minutes(1440) == "24h", "minutes text");
    }

    static void QueueStopWarning()
    {
        var g = NewGame();
        var near = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Level, 5);
        Check(g.QueueStopWarning(near) == null, "level 5 fits in an hour");
        var far = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Level, 99);
        string w = g.QueueStopWarning(far);
        Check(w != null && w.StartsWith("Level 99 needs about ") && w.EndsWith("this step ends after 1h"), "level 99 won't: " + w);
        Check(g.QueueStopSeconds(far) > 24 * 3600, "level 99 takes days");
        var acts = QueueEntry.Skill("woodcutting", "tree_normal", 1, QueueLimit.Actions, 1000);
        Check(g.QueueStopWarning(acts) != null && g.QueueStopWarning(acts).StartsWith("1000 actions"), "1000 actions won't fit in a minute");
        Check(g.QueueStopWarning(QueueEntry.Skill("woodcutting", "tree_normal", 60)) == null, "no early stop, no warning");
        Check(g.QueueStopSeconds(QueueEntry.Combat("chicken", 60, QueueLimit.Actions, 5000)) < 0, "no estimate for combat");
        var thief = QueueEntry.Skill("thieving", "npc_farmer", 60, QueueLimit.Actions, 100);
        Check(g.QueueStopSeconds(thief) > 100 * 2.5, "theft counts failed attempts' stuns");

        // Checked against the real game: the estimate for 10 actions matches running them.
        var ten = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 10);
        double est = g.QueueStopSeconds(ten);
        g.Enqueue(ten);
        g.StartQueue();
        double t = 0;
        while (g.QueueRunning && t < 600) { g.Tick(0.1); t += 0.1; }
        Check(Math.Abs(t - est) < 1, "estimate " + est + "s, took " + t + "s");
    }

    static void MigrateV2Queue()
    {
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 2L;
        var queue = new List<object>();
        queue.Add(new Dictionary<string, object> { { "kind", "skill" }, { "skill", "mining" }, { "node", "rock_copper" }, { "limit", "Minutes" }, { "amount", 90L }, { "done", 0.0 } });
        for (int i = 0; i < 30; i++)
            queue.Add(new Dictionary<string, object> { { "kind", "skill" }, { "skill", "woodcutting" }, { "node", "tree_normal" }, { "limit", "Actions" }, { "amount", 10L }, { "done", 0.0 } });
        d["queue"] = queue;
        d["queueActive"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "fishing" }, { "node", "spot_shrimp" }, { "limit", "Minutes" }, { "amount", 30L }, { "done", 600.0 } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.QueueActive != null && s.QueueActive.Minutes == 30 && s.QueueActive.Elapsed == 600 && s.QueueActive.Limit == QueueLimit.UntilStops, "running minutes step keeps its time");
        Check(s.Queue[0].Minutes == 90 && s.Queue[0].Limit == QueueLimit.UntilStops, "minutes step keeps its time");
        Check(s.Queue[1].Minutes == 60 && s.Queue[1].Limit == QueueLimit.Actions && s.Queue[1].Amount == 10, "actions step: 1 hour or 10 actions");
        var g = new Game(content, s);
        Check(g.QueueSecondsPlanned <= 24 * 3600 + 1e-6 && g.QueueSecondsPlanned > 23 * 3600, "trimmed to 24h: " + g.QueueSecondsPlanned / 3600);
        var again = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(again.Queue.Count == s.Queue.Count && again.Queue[0].Minutes == 90 && again.QueueActive.Elapsed == 600, "times saved");
    }

    static void MigrateV5NestNode()
    {
        // The Crafting node that searched nests is gone: actions, queue steps and mastery on it are dropped.
        var st = GameState.CreateNew("old", "Old", T0);
        st.Skill("crafting").Xp = 500;
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 5L;
        Func<string, Dictionary<string, object>> step = node => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", "crafting" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "search_bird_nest" }, { "timer", 0.5 } };
        d["queueActive"] = step("search_bird_nest");
        d["queue"] = new List<object> { step("search_bird_nest"), step("craft_totem_normal") };
        var craft = Json.GetObject(Json.GetObject(d, "skills"), "crafting");
        craft["mastery"] = new Dictionary<string, object> { { "search_bird_nest", 100.0 }, { "craft_totem_normal", 50.0 } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.CurrentAction == null && s.QueueActive == null, "action and running step dropped");
        Check(s.Queue.Count == 1 && s.Queue[0].NodeId == "craft_totem_normal", "other steps kept");
        Check(!s.Skill("crafting").MasteryXp.ContainsKey("search_bird_nest") && s.Skill("crafting").MasteryXp.ContainsKey("craft_totem_normal") && s.Skill("crafting").Xp == 500,
            "its mastery goes, Crafting XP stays");
    }

    static void CombatSettings()
    {
        var g = NewGame(5);
        string why;
        g.StartCombat("chicken", out why);
        g.Tick(120);
        var first = (CombatAction)g.CurrentAction;
        Check(first.Kills > 0 && first.Kills == (int)g.State.Stats.Get(Stat.Kills("chicken")), "kills counted for the fight");
        g.Enqueue(QueueEntry.Combat("chicken", 60, QueueLimit.Actions, 3));
        g.StartQueue();
        Check(((CombatAction)g.CurrentAction).Kills == 0, "a queued fight starts its own count");

        Check(!g.SetFood("log_normal") && g.State.FoodItemId == null, "logs aren't food");
        g.State.Bank.Add("shrimp", 2);
        g.State.Bank.Add("bread", 1);
        g.CycleFood();
        string firstFood = g.State.FoodItemId;
        g.CycleFood();
        Check(firstFood != null && g.State.FoodItemId != null && g.State.FoodItemId != firstFood, "cycles through owned food");
        g.CycleFood();
        Check(g.State.FoodItemId == null, "then back to none");
        Check(PlayerHealth.Current(g.State) <= PlayerHealth.Max(g.State), "current hp");
    }

    static void PlayTime()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(10);
        Check(Math.Abs(g.State.PlayTimeSeconds - 10) < 1e-9, "live ticks count");
        OfflineProgress.Apply(g, 3600);
        Check(Math.Abs(g.State.PlayTimeSeconds - 10) < 1e-9, "offline time doesn't");
        Check(ReferenceEquals(Stat.SkillSeconds("woodcutting"), Stat.SkillSeconds("woodcutting")), "stat keys are cached");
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

    /// <summary>Idle the current quest node until its step is done (or give up after the time it should take x3).</summary>
    static void IdleQuestNode(Game g, QuestDef q)
    {
        var step = Quests.Current(g.State, q);
        string why = g.StartQuestNode(q.Id);
        Check(why == null, "start " + step.Id + ": " + why);
        double limit = step.Count * step.Node.ActionSeconds * 6;
        for (double t = 0; t < limit && Quests.Current(g.State, q) == step; t += 30)
        {
            if (g.IsIdle) g.StartQuestNode(q.Id); // knocked out while sneaking: go again
            g.Tick(30);
        }
        Check(Quests.Current(g.State, q) != step, step.Id + " finishes");
    }

    static void HenThiefNewPlayer()
    {
        const string id = "hen_thief";
        var q = content.Quest(id);
        var g = NewGame(3);
        string why;
        Check(g.CanStartQuest(id) != null, "locked before Town Outskirts: " + g.CanStartQuest(id));
        g.State.Areas.Add("town_outskirts");
        g.DevSetLevel("foraging", 5);
        Check(g.StartQuest(id) == null, "a new player can start it");
        Check(g.StartSkill("foraging", "henhouse", out why) == false && why.Contains("The Hen Thief"), "the henhouse waits for the quest: " + why);
        Check(g.QuestTalk(id) == null, "talk");
        double before = g.State.Stats.Get(Stat.SkillSeconds("foraging"));
        IdleQuestNode(g, q);
        Check(g.State.Stats.Get(Stat.SkillSeconds("foraging")) - before <= 10 * 60, "the feather trail takes minutes, not hours");
        Check(g.QuestHandIn(id) != null, "no shrimp, no bait");
        g.DevGive("shrimp", 40);
        Check(g.QuestHandIn(id) == null && g.State.Bank.Count("shrimp") == 30, "10 shrimp handed in");
        IdleQuestNode(g, q);
        Check(g.State.Stats.Get(Stat.SkillFails("thieving")) == 0, "the stake-out can't go wrong");

        // Grubb: beatable at starting combat levels with a little food.
        g.SetFood("shrimp");
        Check(g.StartQuestBoss(id) == null, "fight Grubb");
        for (int i = 0; i < 120 && Quests.Current(g.State, q).Kind == QuestStepKind.Boss; i++)
        {
            if (g.IsIdle) g.StartQuestBoss(id);
            g.Tick(5);
        }
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Choice, "a level 1 fighter beats Grubb within 10 minutes");
        Check(g.State.Stats.Get(Stat.Deaths) == 0, "without dying");

        Check(g.QuestChoose(id, "stay") == null && g.QuestTalk(id) == null && Quests.IsDone(g.State, id), "done");
        Check(g.State.Bank.Count("grubbs_tooth") == 1 && g.CanEquip("grubbs_tooth") == null, "the lucky tooth, wearable at level 1");
        Check(g.StartSkill("foraging", "henhouse", out why), "the henhouse opens: " + why);
        Check(g.State.Skill(SkillIds.Questing).Xp == q.TotalXp, "Questing XP");
    }

    static void QuestFlow()
    {
        var q = content.Quest(Lantern);
        Check(q != null && content.Skill(SkillIds.Questing).Kind == SkillKind.Quest, "the quest and the Questing skill exist");
        var fresh = NewGame();
        Check(Quests.Status(content, fresh.State, q) == QuestStatus.Locked && fresh.StartQuest(Lantern) != null, "locked without the levels");
        Check(fresh.CanStartQuest(Lantern).Contains("Foraging 60"), "says what is missing: " + fresh.CanStartQuest(Lantern));

        var g = QuestReady();
        Check(Quests.Status(content, g.State, q) == QuestStatus.Ready, "ready once requirements are met");
        string why;
        var wade = q.Step("wade_reeds").Node;
        Check(!g.StartSkill("foraging", wade.Id, out why), "a quest node can't be worked before its step");
        Check(!g.StartCombat("drowned_lamplighter", out why), "the boss can't be fought off its step");
        Check(!g.StartSkill("fishing", "spot_ferry_landing", out why) && why.Contains(q.Name), "the ferry landing waits for the quest");
        Check(g.StartQuest(Lantern) == null && g.StartQuest(Lantern) != null, "start once");
        Check(Quests.Current(g.State, q).Id == "marens_plea" && g.QuestHandIn(Lantern) != null, "first step is talking; other answers are refused");
        Check(g.QuestTalk(Lantern) == null && Quests.Current(g.State, q).Id == "wade_reeds", "talking moves on");
        Check(g.State.Skill(SkillIds.Questing).Xp == q.Steps[0].Xp, "a step pays Questing XP");

        // Node step: stops exactly at the count, gives skill XP but no mastery, and ignores shop speed.
        g.DevGive("coins", 10000000);
        g.DevGive("bar_bronze", 100);
        Check(g.Buy("foraging_tool_bronze", out why), "buy a sickle: " + why);
        Check(g.ActionSeconds(wade) == wade.ActionSeconds, "quest nodes take their base time");
        double foragingXp = g.State.Skill("foraging").Xp;
        IdleQuestNode(g, q);
        Check(g.IsIdle && g.State.Stats.Get(Stat.NodeActions(wade.Id)) == q.Step("wade_reeds").Count, "stopped at exactly the count");
        Check(g.State.Skill("foraging").Xp > foragingXp && g.State.Skill("foraging").GetMasteryXp(wade.Id) == 0, "skill XP, no mastery");
        Check(Quests.KeyItems(g.State, q).Contains("Tobin's Lantern") && Quests.Journal(g.State, q).Count == 2, "key item and journal");
        Check(!g.StartSkill("foraging", wade.Id, out why), "a finished step's node closes");

        IdleQuestNode(g, q); // read glyphs: uses Silverbark
        Check(g.State.Bank.Count("bark_silver") == 300 - q.Step("read_glyphs").Count, "reading uses one Silverbark an action");
        IdleQuestNode(g, q); // ward the lantern: sapphires and smoke glyphs
        Check(g.State.Bank.Count("sapphire") == 0 && g.State.Bank.Count("glyph_smoke") == 0, "warding uses its materials");
        IdleQuestNode(g, q); // slip past the Lightkeepers: thieving, can fail
        Check(g.State.Stats.Get(Stat.SkillFails("thieving")) > 0, "sneaking can get you caught");

        // Boss: fight once, then the fight ends.
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Boss, "boss step");
        g.DevSetAllLevels(99);
        Check(g.StartQuestBoss(Lantern) == null, "fight the boss on its step");
        for (int i = 0; i < 600 && Quests.Current(g.State, q).Kind == QuestStepKind.Boss; i++)
        {
            if (g.IsIdle) g.StartQuestBoss(Lantern);
            g.Tick(5);
        }
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Choice && g.IsIdle, "beating the boss ends the fight and moves on");
        Check(g.State.Stats.Get(Stat.Kills("drowned_lamplighter")) == 1, "fought once");
        Check(Completion.Of(content, g.State).Monsters.Total == content.MonsterList.Count, "the boss isn't in the completion log");

        long coins = g.State.Coins;
        Check(g.QuestChoose(Lantern, "nope") != null && g.QuestChoose(Lantern, "shatter") == null, "pick a real answer");
        Check(Quests.Current(g.State, q).Id == "landing" && Quests.Lines(g.State, q, q.Step("landing")).TrueForAll(l => l.IfChoice != "keep"), "lines follow the choice");
        double before = g.ActionSeconds(content.Node("foraging", "flax_patch"));
        Check(g.QuestTalk(Lantern) == null && Quests.IsDone(g.State, Lantern), "done after the last step");
        Check(g.State.Coins == coins + q.Reward.Coins, "coins paid once");
        Check(Math.Abs(g.ActionSeconds(content.Node("foraging", "flax_patch")) - before / 1.05) < 1e-9, "shattering gives +5% Foraging speed");
        Check(g.State.Bank.Count("lamplighter_lantern") == 0, "no lantern when shattered");
        Check(g.StartSkill("fishing", "spot_ferry_landing", out why), "the ferry landing opens: " + why);
        g.CheckAchievements();
        Check(g.State.Achievements.ContainsKey("quest_" + Lantern), "quest achievement");
        Check(g.State.Skill(SkillIds.Questing).Xp >= q.TotalXp, "all of the quest's Questing XP");
        Check(Quests.DoneCount(content, g.State) == 1 && g.StartQuest(Lantern) != null, "can't be done twice");
    }

    static void QuestOfflineSaveChoice()
    {
        var q = content.Quest(Lantern);
        var g = QuestReady();
        g.StartQuest(Lantern);
        g.QuestTalk(Lantern);
        Check(g.StartQuestNode(Lantern) == null, "start wading");
        var r = OfflineProgress.Apply(g, 12 * 3600);
        Check(Quests.Current(g.State, q).Id == "read_glyphs" && g.IsIdle, "the node step finishes offline and stops");
        Check(r.StopReason != null && r.StopReason.Contains("Wade the Hollow Reeds"), "the welcome-back report says so: " + r.StopReason);

        // Save mid-step: the step, its baseline and the quest node action come back.
        g.StartQuestNode(Lantern);
        g.Tick(60);
        long done = Quests.StepDone(g.State, q);
        g.SyncState();
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var g2 = new Game(content, back, new SystemRng(2));
        Check(Quests.Current(g2.State, q).Id == "read_glyphs" && Quests.StepDone(g2.State, q) == done && done > 0, "progress survives a save");
        Check(g2.CurrentAction is SkillAction && ((SkillAction)g2.CurrentAction).Node.Id == "quest_read_glyphs", "the quest node action resumes");

        // A save on a later step whose quest node is gone (step finished) loads idle.
        var st = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        st.Quests[Lantern].Step = 3;
        Check(new Game(content, st).IsIdle, "a quest node off its step doesn't resume");

        // Keep the lantern: the item, not the speed; the done date and choice save.
        var k = QuestReady();
        k.StartQuest(Lantern);
        while (!Quests.IsDone(k.State, Lantern))
        {
            var step = Quests.Current(k.State, q);
            if (step.Kind == QuestStepKind.Choice) k.QuestChoose(Lantern, "keep");
            else k.DevQuestStep(Lantern);
        }
        Check(k.State.Bank.Count("lamplighter_lantern") == 1 && Quests.SpeedBonus(content, k.State, "foraging") == 0, "keeping gives the lantern, no speed");
        Check(Completion.Sources(content, "lamplighter_lantern").Contains("Quest: " + q.Name), "the completion log knows where the lantern comes from");
        var kb = SaveSerializer.FromJson(SaveSerializer.ToJson(k.State));
        Check(Quests.IsDone(kb, Lantern) && kb.Quests[Lantern].Choice == "keep", "done and choice survive a save");
        Check(Quests.Lines(kb, q, q.Step("landing")).Exists(l => l.IfChoice == "keep"), "the keep lines show");
        // Old saves have no quests.
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(NewGame().State).Replace("\"quests\":{}", "\"x\":0"));
        Check(old.Quests.Count == 0, "saves without quests load");
    }

    static void ContentWiredIn()
    {
        var missing = new List<string>();
        foreach (var sk in content.SkillList)
            if (sk.Sound != null && !File.Exists("Assets/Resources/Audio/Sfx/" + sk.Sound + ".wav")) missing.Add("Sfx/" + sk.Sound + " (soundgen.py)");
        foreach (var a in content.AchievementList)
        {
            string icon = a.SkillId ?? a.IconId;
            if (icon == null || !File.Exists("Assets/Resources/Art/Skills/" + icon + ".png")) missing.Add("achievement icon for " + a.Id);
        }
        Check(missing.Count == 0, "missing files: " + string.Join(", ", missing.ToArray()));

        // Wiki: every definition has a page and can be found by name; items, nodes, monsters and pets have hover cards.
        var w = new Wiki(content);
        var g = NewGame();
        var defs = new List<KeyValuePair<WikiKind, KeyValuePair<string, string>>>();
        Action<WikiKind, string, string> add = (k, id, name) => defs.Add(new KeyValuePair<WikiKind, KeyValuePair<string, string>>(k, new KeyValuePair<string, string>(id, name)));
        foreach (var it in content.ItemList) add(WikiKind.Item, it.Id, it.Name);
        foreach (var sk in content.SkillList) { add(WikiKind.Skill, sk.Id, sk.Name); foreach (var n in sk.Nodes) add(WikiKind.Node, n.Id, n.Name); }
        foreach (var m in content.MonsterList) add(WikiKind.Monster, m.Id, m.Name);
        foreach (var p in content.PetList) add(WikiKind.Pet, p.Id, p.Name);
        foreach (var u in content.UpgradeList) add(WikiKind.Upgrade, u.Id, u.Name);
        // Topics: typing the term shows its topic page first, and the page lists that kind's skills.
        foreach (var t in new[] { "Combat", "Processing", "Gathering" })
        {
            var found = w.Search(t.ToLowerInvariant());
            Check(found.Count > 0 && found[0].Kind == WikiKind.Topic && found[0].Name == t, "wiki search '" + t + "' opens the topic first");
            if (found.Count == 0 || found[0].Kind != WikiKind.Topic) continue;
            var tp = w.Page(found[0], g);
            Check(!string.IsNullOrEmpty(tp.Summary) && tp.Sections.Count >= 2 && tp.Sections[1].Lines.Count > 0, "topic page " + t + " has a summary and skills");
            Check(found[0].SkillId != null, "topic " + t + " has an icon skill");
        }
        {
            var mt = First(w, "mastery");
            Check(mt != null && mt.Kind == WikiKind.Topic && mt.Id == Wiki.MasteryTopic, "wiki search 'mastery' opens the Mastery topic");
            if (mt != null)
            {
                var mg = NewGame();
                var mn = content.SkillList[0].Nodes[0];
                mg.AddMasteryXp(content.SkillList[0].Id, mn.Id, 1e6);
                var mp = w.Page(mt, mg);
                bool listed = false;
                foreach (var sec in mp.Sections) foreach (var l in sec.Lines) if (l.Link != null && l.Link.Id == mn.Id) listed = true;
                Check(!string.IsNullOrEmpty(mp.Summary) && listed, "Mastery topic lists your trained nodes");
            }
        }
        foreach (var d in defs)
        {
            var e = w.Find(d.Key, d.Value.Key);
            Check(e != null, "wiki entry for " + d.Key + " " + d.Value.Key);
            if (e == null) continue;
            bool found = false;
            foreach (var r in w.Search(d.Value.Value, 500)) if (r.Kind == d.Key && r.Id == d.Value.Key) found = true;
            Check(found, "wiki search finds " + d.Value.Value);
            if (d.Key == WikiKind.Skill || d.Key == WikiKind.Upgrade) continue; // no hover cards by design
            var tip = w.Tip(d.Key, d.Value.Key, g);
            Check(tip != null && (tip.Sections.Count > 0 || tip.Chips.Count > 0 || tip.Notice != null), "hover card for " + d.Key + " " + d.Value.Key);
        }

        // Completion log counts everything.
        var c = Completion.Of(content, g.State);
        Check(c.Items.Total == content.ItemList.Count && c.Pets.Total == content.PetList.Count && c.Monsters.Total == content.MonsterList.Count, "completion log totals");

        // Every node can be started and trained (inputs given), and every monster fought.
        foreach (var sk in content.SkillList)
            foreach (var n in sk.Nodes)
            {
                var ng = NewGame();
                ng.State.Skill(sk.Id).Xp = XpTable.XpForLevel(n.LevelRequired);
                if (n.RequiresQuest != null) ng.State.Quests[n.RequiresQuest] = new QuestProgress { Done = true };
                if (n.Rank > 0) ng.State.Ranks[sk.Id] = n.Rank; // the career step it needs (Ranks.cs)
                foreach (var i in n.Inputs) ng.DevGive(i.ItemId, i.Count * 1000);
                ng.DevGive("shrimp", 100);
                ng.SetFood("shrimp");
                string why;
                if (n.Plot) // plots grow on their own and are harvested (Game.Farm.cs)
                {
                    ng.Tick(n.ActionSeconds + 1);
                    Check(ng.Harvest(sk.Id, n.Id, out why), "harvest " + n.Id + ": " + why);
                    Check(ng.State.Stats.Get(Stat.NodeActions(n.Id)) > 0, n.Id + " completes actions");
                    continue;
                }
                Check(ng.StartSkill(sk.Id, n.Id, out why), "start " + n.Id + ": " + why);
                ng.Tick(n.ActionSeconds * 20);
                Check(ng.State.Stats.Get(Stat.NodeActions(n.Id)) + ng.State.Stats.Get(Stat.SkillFails(sk.Id)) > 0, n.Id + " completes actions");
            }
        foreach (var m in content.MonsterList)
        {
            var mg = NewGame();
            string why;
            Check(mg.StartCombat(m.Id, out why), "fight " + m.Id + ": " + why);
            mg.Tick(5);
        }

        // Every item survives a save.
        var sg = NewGame();
        foreach (var it in content.ItemList) sg.DevGive(it.Id, 7);
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(sg.State));
        foreach (var it in content.ItemList) Check(back.Bank.Count(it.Id) == sg.State.Bank.Count(it.Id), "save keeps " + it.Id);
    }

    /// <summary>A skill and item added with only an id and name: Validate lists everything still missing.</summary>
    const string ShippedFile = "Tools/CoreTests/shipped_ids.txt";

    /// <summary>"kind id" for every id a save can store.</summary>
    static SortedSet<string> SaveableIds(GameContent c)
    {
        var ids = new SortedSet<string>(StringComparer.Ordinal);
        foreach (var x in c.ItemList) ids.Add("item " + x.Id);
        foreach (var x in c.SkillList) { ids.Add("skill " + x.Id); foreach (var n in x.Nodes) ids.Add("node " + n.Id); foreach (var n in x.QuestNodes) ids.Add("node " + n.Id); }
        foreach (var x in c.MonsterList) ids.Add("monster " + x.Id);
        foreach (var x in c.QuestBossList) ids.Add("monster " + x.Id);
        foreach (var x in c.QuestList)
        {
            ids.Add("quest " + x.Id);
            foreach (var st in x.Steps) foreach (var ch in st.Choices) ids.Add("choice " + x.Id + "/" + ch.Id);
        }
        foreach (var x in c.AreaList) ids.Add("area " + x.Id);
        foreach (var x in c.PetList) ids.Add("pet " + x.Id);
        foreach (var x in c.UpgradeList) ids.Add("upgrade " + x.Id);
        foreach (var x in c.AchievementList) ids.Add("achievement " + x.Id);
        foreach (var x in c.CosmeticList) ids.Add("cosmetic " + x.Id);
        foreach (var x in c.TalentList) ids.Add("talent " + x.Id);
        foreach (var x in c.SpellList) ids.Add("spell " + x.Id);
        return ids;
    }

    static void ShippedIds()
    {
        var now = SaveableIds(content);
        var shipped = new SortedSet<string>(StringComparer.Ordinal);
        if (File.Exists(ShippedFile))
            foreach (var line in File.ReadAllLines(ShippedFile))
                if (line.Trim().Length > 0 && !line.StartsWith("#")) shipped.Add(line.Trim());
        foreach (var id in shipped)
            Check(now.Contains(id), "shipped " + id + " is gone: saves store it. Put it back, or add a save migration that renames it and remove the line");
        var added = new List<string>();
        foreach (var id in now) if (!shipped.Contains(id)) added.Add(id);
        if (updateShipped && added.Count > 0)
        {
            shipped.UnionWith(added);
            var lines = new List<string> { "# Every id saves can store. Tools/CoreTests/run.sh fails if one disappears (CONTENT_RULES.md).",
                "# New content: run Tools/CoreTests/run.sh --update-shipped and commit this file." };
            lines.AddRange(shipped);
            File.WriteAllLines(ShippedFile, lines.ToArray());
            Console.WriteLine("Added " + added.Count + " ids to " + ShippedFile);
        }
        else Check(added.Count == 0, added.Count + " new ids not in " + ShippedFile + " (first: " + (added.Count > 0 ? added[0] : "") + "). Run Tools/CoreTests/run.sh --update-shipped and commit it");
    }

    static void ContentRulesCatchGaps()
    {
        var c = ContentDb.CreateDefault();
        var s = c.AddSkill(new SkillDef { Id = "beekeeping", Name = "Beekeeping", Kind = SkillKind.Gathering });
        s.AddNode(new NodeDef { Id = "hive_honey", Name = "Honey Hive", LevelRequired = 5, Xp = 0 });
        c.AddItem(new ItemDef { Id = "honeycomb", Name = "Honeycomb", Category = ItemCategory.Food });
        c.AddMonster(new MonsterDef { Id = "rat", Name = "Rat" });
        var errors = string.Join("\n", c.Validate().ToArray());
        foreach (var want in new[] {
            "beekeeping: skill needs Color", "beekeeping: skill needs About text", "beekeeping: skill needs a pet", "beekeeping: no level achievements",
            "beekeeping: skill needs a scene Verb", "beekeeping: skill needs a Sound", "beekeeping: skill needs shop upgrades",
            "beekeeping: no level 1 node", "hive_honey: Xp must be > 0", "hive_honey: node gives nothing",
            "honeycomb: needs a SellValue", "honeycomb: Food items need Heal", "honeycomb: nothing gives this item",
            "rat: monster drops nothing", "rat: no kill achievement" })
            Check(errors.Contains(want), "expected: " + want);
        c.AddItem(new ItemDef { Id = "honeycomb", Name = "Honeycomb 2", SellValue = 1 });
        Check(string.Join("\n", c.Validate().ToArray()).Contains("item id used twice: honeycomb"), "duplicate ids caught");

        var c2 = ContentDb.CreateDefault();
        s = c2.Skill("woodcutting");
        s.AddNode(new NodeDef { Id = "Tree-Big", Name = "Big", LevelRequired = 1, Xp = 1, ActionSeconds = 1 });
        c2.AddItem(new ItemDef { Id = "def_sword", Name = "Def Sword", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Weapon, Defence = 5, SkillId = SkillIds.Hitpoints } });
        c2.AddItem(new ItemDef { Id = "str_plate", Name = "Str Plate", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Body, Strength = 5, SkillId = SkillIds.Hitpoints } });
        c2.AddUpgrade(new UpgradeDef { Id = "loop_a", Name = "A", Description = "a", SkillId = "woodcutting", Requires = "loop_b", BaseCost = 1, MaxLevel = 1 });
        c2.AddUpgrade(new UpgradeDef { Id = "loop_b", Name = "B", Description = "b", SkillId = "woodcutting", Requires = "loop_a", BaseCost = 1, MaxLevel = 1 });
        var badMat = c2.AddUpgrade(new UpgradeDef { Id = "bad_mats", Name = "Bad", Description = "b", SkillId = "woodcutting", BaseCost = 1, MaxLevel = 1 });
        badMat.Materials.Add(new ItemStack("no_such_bar", 5));
        badMat.Materials.Add(new ItemStack("bar_iron", 0));
        c2.AddCosmetic(new CosmeticDef { Id = "glow_frame", Name = "", Slot = CosmeticSlot.Frame, Cost = 10 });
        c2.AddTalent(new TalentDef { Id = "cooking_fast", SkillId = "cooking", Name = "", Value = 0 });
        c2.AddTalent(new TalentDef { Id = "melee_twin", SkillId = SkillIds.Melee, Name = "Twin", Value = 0.01, Row = 0, Col = 0, Requires = "melee_nope" });
        errors = string.Join("\n", c2.Validate().ToArray());
        foreach (var want in new[] {
            "bad_mats: material no_such_bar must be a real item", "bad_mats: material bar_iron must be a real item",
            "Tree-Big: node id must be lower_snake_case", "def_sword: weapons need a combat style SkillId", "str_plate: armour's SkillId is the combat style", "str_plate: armour needs a defence bonus",
            "cooking_fast: talent needs a name", "cooking_fast: talents belong to a combat style", "cooking_fast: talent needs a Value",
            "melee_twin: requires unknown talent melee_nope", "melee_twin: shares its tree box",
            "loop_a: Requires chain loops", "glow_frame: cosmetic needs a name", "glow_frame: Frame ids start with frame_" })
            Check(errors.Contains(want), "expected: " + want);
    }

    static void ItemGainedEvent()
    {
        var g = NewGame();
        var got = new Dictionary<string, long>();
        g.ItemGained += (id, n) => { long c; got.TryGetValue(id, out c); got[id] = c + n; };
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "start: " + why);
        g.Tick(30);
        g.StopAction();
        long logs = g.State.Bank.Count("log_normal");
        Check(logs > 0 && got.ContainsKey("log_normal") && got["log_normal"] == logs, "every log reported: " + logs);
        long coins = g.SellItem("log_normal", 1);
        Check(coins > 0 && got.ContainsKey(ItemIds.Coins) && got[ItemIds.Coins] == coins, "sale coins reported");

        got.Clear();
        g.State.Bank.Add("bronze_sword", 2);
        Check(g.Equip("bronze_sword", out why) && g.Equip("bronze_sword", out why) && g.Unequip(EquipSlot.Weapon), "equip moves");
        Check(got.Count == 0, "equip moves aren't gains");
    }

    static void GearPockets()
    {
        var c = ContentDb.CreateDefault();
        c.AddItem(new ItemDef { Id = "lucky_pebble", Name = "Lucky Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 2 } });
        c.AddItem(new ItemDef { Id = "big_pebble", Name = "Big Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 5 } });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(1));
        string why;
        g.State.Bank.Add("lucky_pebble", 2);
        Check(g.Equip("lucky_pebble", out why) && g.Equip("lucky_pebble", out why), "two pebbles: " + why);
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "lucky_pebble" && Gear.Worn(g.State, EquipSlot.Pocket2) == "lucky_pebble", "one in each pocket");
        Check(Gear.Totals(c, g.State).Accuracy == 4, "both pockets count");
        Check(!g.Equip("big_pebble", EquipSlot.Weapon, out why) && why == "Not in your bank", "bank checked first");
        g.State.Bank.Add("big_pebble", 1);
        Check(!g.Equip("big_pebble", EquipSlot.Weapon, out why) && why.StartsWith("Doesn't go"), "pockets only: " + why);
        Check(g.Equip("big_pebble", EquipSlot.Pocket2, out why) && g.State.Bank.Count("lucky_pebble") == 1, "chosen pocket swaps");
        Check(Gear.SlotName(EquipSlot.Pocket2) == "Pocket", "both called Pocket");
        g.Unequip(EquipSlot.Pocket);
        g.Unequip(EquipSlot.Pocket2);
        g.State.Bank.Add("big_pebble", 1);
        Check(g.EquipBest() == 2 && Gear.Worn(g.State, EquipSlot.Pocket) == "big_pebble" && Gear.Worn(g.State, EquipSlot.Pocket2) == "big_pebble", "equip best fills both");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Gear.Worn(back, EquipSlot.Pocket2) == "big_pebble", "second pocket saved");
        c.AddItem(new ItemDef { Id = "bad_pebble", Name = "Bad", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket2, Accuracy = 1 } });
        Check(string.Join("\n", c.Validate().ToArray()).Contains("bad_pebble: pocket items use"), "Pocket2 content caught");
    }

    static void GearEquip()
    {
        var g = NewGame();
        string why;
        Check(!g.Equip("bronze_sword", out why) && why == "Not in your bank", "can't wear what you don't have: " + why);
        Check(!g.Equip("log_normal", out why) && why == "Can't be worn", "logs can't be worn");
        g.State.Bank.Add("bronze_sword", 2);
        g.State.Bank.Add("iron_sword", 1);
        int changes = 0;
        g.EquipmentChanged += () => changes++;
        Check(g.Equip("bronze_sword", out why), "wear bronze sword: " + why);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword" && g.State.Bank.Count("bronze_sword") == 1, "sword leaves the bank");
        Check(!g.Equip("iron_sword", out why) && why == "Requires Melee level 10", "iron needs Melee 10: " + why);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(10);
        Check(g.Equip("iron_sword", out why), "wear iron sword");
        Check(g.State.Bank.Count("bronze_sword") == 2 && !g.State.Bank.Has("iron_sword"), "swap puts the old one back");
        Check(g.Unequip(EquipSlot.Weapon) && g.State.Bank.Count("iron_sword") == 1 && Gear.Worn(g.State, EquipSlot.Weapon) == null, "unequip");
        Check(!g.Unequip(EquipSlot.Weapon), "empty slot");
        Check(changes == 3, "event per change: " + changes);
        // Worn gear can't be sold; equipping doesn't count as obtaining.
        g.Equip("iron_sword");
        Check(g.SellItem("iron_sword", 1) == 0, "worn gear isn't for sale");
        Check(g.State.Stats.Get(Stat.ItemGained("iron_sword")) == 0, "no obtained stat from equipping");

        // Equip best: highest score you can wear, per slot.
        var b = NewGame();
        foreach (var id in new[] { "bronze_helmet", "iron_helmet", "steel_helmet", "bronze_platebody", "bronze_shield", "steel_sword" }) b.State.Bank.Add(id, 1);
        b.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(12);
        Check(b.EquipBest() == 3, "head, body, shield changed");
        Check(Gear.Worn(b.State, EquipSlot.Head) == "iron_helmet", "best helmet you can wear: " + Gear.Worn(b.State, EquipSlot.Head));
        Check(Gear.Worn(b.State, EquipSlot.Weapon) == null, "steel sword needs Melee 20");
        Check(b.EquipBest() == 0, "nothing better left");
        var t = Gear.Totals(content, b.State);
        Check(t.Defence == content.Item("iron_helmet").Equip.Defence + content.Item("bronze_platebody").Equip.Defence + content.Item("bronze_shield").Equip.Defence
            && t.Accuracy == content.Item("iron_helmet").Equip.Accuracy + content.Item("bronze_platebody").Equip.Accuracy, "totals add up (plate is Melee armour, and you punch with Melee)");
    }

    static void GearSetsPerSkill()
    {
        var g = NewGame();
        string why;
        Check(g.WornGearSet == GearSets.Combat, "idle new game wears the combat set: " + g.WornGearSet);
        g.State.Bank.Add("bronze_sword", 1);
        g.State.Bank.Add("bronze_helmet", 2);
        g.State.Bank.Add("totem_normal", 2);
        g.State.Bank.Add("shrimp", 100);
        g.Equip("bronze_sword");
        g.Equip("bronze_helmet");
        g.Equip("totem_normal");
        // First time in a skill: its set starts empty (pockets stay).
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == null
            && g.State.Bank.Count("bronze_sword") == 0, "new skill set starts empty");
        Check(g.GearSet(GearSets.Combat).Presets[0][EquipSlot.Weapon] == "bronze_sword" && g.HeldCount("bronze_sword") == 1, "the combat loadout holds the sword, out of the bank");
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "totem_normal", "pockets kept");
        g.Equip("bronze_helmet");
        // Combat brings its own loadout back, sword included.
        int sw = 0; g.GearSetWorn += (k, m) => sw++;
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        Check(g.WornGearSet == GearSets.Combat && Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword" && g.State.Bank.Count("bronze_sword") == 0, "combat set on");
        Check(sw == 1, "one switch event");
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "totem_normal", "pockets stay whatever the set");
        // Back to woodcutting: no sword. Same skill again: nothing moves.
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == "bronze_helmet", "woodcutting set on");
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(sw == 2, "no switch within a skill: " + sw);
        // Thieving gets its own (empty); combat still has the sword.
        g.StartSkill("thieving", content.Skill("thieving").Nodes[0].Id, out why);
        Check(g.WornGearSet == "thieving" && Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == null, "thieving set: " + why);
        // A held piece isn't in the bank, so it can't be sold. One no longer in the game is dropped and reported.
        Check(g.SellItem("bronze_sword", 1) == 0 && g.HeldCount("bronze_sword") == 1, "a held sword can't be sold");
        g.GearSet(GearSets.Combat).Presets[0][EquipSlot.Ring] = "no_such_ring";
        List<string> missing = null;
        g.GearSetWorn += (k, m) => missing = m;
        g.StartCombat("chicken", out why);
        Check(missing != null && missing.Contains("no_such_ring") && Gear.Worn(g.State, EquipSlot.Ring) == null, "gone item reported");
        Check(!g.GearSet(GearSets.Combat).Presets[0].ContainsKey(EquipSlot.Ring) && Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword", "and dropped from the loadout");
        // Offline: the queue/time path is the same code, and items are never duplicated.
        long helmets = g.State.Bank.Count("bronze_helmet") + g.HeldCount("bronze_helmet");
        foreach (var kv in g.State.Equipment) if (kv.Value == "bronze_helmet") helmets++;
        Check(helmets == 2, "two helmets in all: " + helmets);
    }

    static void GearSetsLoadouts()
    {
        var g = NewGame();
        string why;
        g.State.Bank.Add("bronze_sword", 1);
        g.State.Bank.Add("bronze_shield", 1);
        g.Equip("bronze_sword");
        // Loadout 2 of combat: empty to start; switching to it while combat is worn changes gear now.
        var missing = g.SetActiveLoadout(GearSets.Combat, 1);
        Check(missing.Count == 0 && Gear.Worn(g.State, EquipSlot.Weapon) == null && g.State.Bank.Count("bronze_sword") == 0, "loadout 2 empty");
        Check(g.GearSet(GearSets.Combat).Presets[0][EquipSlot.Weapon] == "bronze_sword", "loadout 1 holds the sword");
        g.Equip("bronze_shield");
        g.SetActiveLoadout(GearSets.Combat, 0);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword" && Gear.Worn(g.State, EquipSlot.Shield) == null, "loadout 1 back");
        Check(g.GearSet(GearSets.Combat).Presets[1][EquipSlot.Shield] == "bronze_shield", "loadout 2 kept the shield");
        // Into a loadout you don't wear: from the bank, which it leaves; worn gear doesn't move.
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Weapon, "bronze_sword", out why) && why == "Not in your bank", "a worn sword must come off first: " + why);
        g.State.Bank.Add("bronze_sword", 1);
        Check(g.SetLoadoutItem("woodcutting", 2, EquipSlot.Weapon, "bronze_sword", out why) && g.State.Bank.Count("bronze_sword") == 0, "held, out of the bank: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Head, "iron_helmet", out why) && why != null, "can't note what you lack: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Head, "bronze_sword", out why) && why.StartsWith("Doesn't go"), "slot must fit: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Pocket, "bronze_sword", out why), "pockets aren't in loadouts");
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword", "the worn sword stays on");
        // The bank's Equip into a chosen set and loadout.
        g.State.Bank.Add("bronze_helmet", 1);
        Check(g.EquipTo("mining", 1, "bronze_helmet", out why) && g.GearSet("mining").Presets[1][EquipSlot.Head] == "bronze_helmet", "bank saves to another set: " + why);
        Check(g.State.Bank.Count("bronze_helmet") == 0 && Gear.Worn(g.State, EquipSlot.Head) == null, "held, not worn");
        Check(!g.EquipTo("mining", 1, "bronze_helmet", out why) && why == "Already in this loadout", "no double save: " + why);
        Check(g.SetLoadoutItem("mining", 1, EquipSlot.Head, null, out why) && g.State.Bank.Count("bronze_helmet") == 1
            && !g.GearSet("mining").Presets[1].ContainsKey(EquipSlot.Head), "remove sends it back to the bank");
        g.EquipTo("mining", 1, "bronze_helmet", out why);
        g.State.Bank.Add("bone_helmet", 1);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        Check(g.EquipTo("mining", 1, "bone_helmet", out why) && g.State.Bank.Count("bronze_helmet") == 1 && g.State.Bank.Count("bone_helmet") == 0,
            "a swap sends the old one back: " + why);
        g.SetLoadoutItem("mining", 1, EquipSlot.Head, null, out why);
        g.State.Bank.TryRemove("bone_helmet", 1);
        Check(g.EquipTo(g.WornGearSet, g.GearSet(g.WornGearSet).Active, "bronze_helmet", out why) && Gear.Worn(g.State, EquipSlot.Head) == "bronze_helmet", "worn loadout wears it: " + why);
        g.SetActiveLoadout("woodcutting", 2);
        Check(g.WornGearSet == GearSets.Combat, "picking another set's loadout doesn't put it on");
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Weapon) == "bronze_sword", "woodcutting wears loadout 3");
        // Save round trip.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.GearSetWorn == "woodcutting" && back.GearSets["woodcutting"].Active == 2
            && back.GearSets[GearSets.Combat].Presets[1][EquipSlot.Shield] == "bronze_shield", "sets saved");
        var again = new Game(content, back, new SystemRng(1));
        again.StartCombat("chicken", out why);
        Check(Gear.Worn(again.State, EquipSlot.Weapon) == "bronze_sword", "loaded combat set works: " + why);
        // While chopping: preview the combat set (UI odds), equip best into it, switch style into it; nothing worn moves.
        var w = NewGame();
        w.State.Bank.Add("bronze_sword", 1);
        w.State.Bank.Add("bronze_helmet", 1);
        w.State.Bank.Add("crude_bow", 1);
        w.StartSkill("woodcutting", "tree_normal", out why);
        Check(w.EquipBest(GearSets.Combat) == 2 && Gear.Worn(w.State, EquipSlot.Weapon) == null && w.State.Bank.Count("bronze_sword") == 0, "equip best puts into combat, wears nothing");
        int maxHit = 0;
        w.PreviewGearSet(GearSets.Combat, () => maxHit = CombatFormulas.PlayerMaxHit(content, w.State));
        Check(maxHit > CombatFormulas.PlayerMaxHit(content, w.State) && Gear.Worn(w.State, EquipSlot.Weapon) == null, "preview shows the sword, then puts it back");
        Check(w.UseStyle(SkillIds.Ranged) == null && w.GearSet(GearSets.Combat).Presets[0][EquipSlot.Weapon] == "crude_bow" && w.State.Bank.Count("crude_bow") == 0
            && w.State.Bank.Count("bronze_sword") == 1, "style picks into the combat loadout, the sword back to the bank");
        // A save from before gear sets: what's worn becomes the current set.
        var old = GameState.CreateNew("p2", "Old", T0);
        old.Equipment[EquipSlot.Weapon] = "bronze_sword";
        var og = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(old).Replace("\"gearSets\"", "\"gearSetsGone\"")), new SystemRng(1));
        Check(og.WornGearSet == GearSets.Combat && og.GearSet(GearSets.Combat).Presets[0][EquipSlot.Weapon] == "bronze_sword", "old save adopts worn gear");
        // v11 save: other loadouts only noted their items. They take them out of the bank; a missing one is dropped.
        var v11 = NewGame();
        v11.State.Bank.Add("bronze_sword", 1);
        v11.State.Bank.Add("bronze_helmet", 1);
        v11.Equip("bronze_helmet");
        v11.State.Bank.Add("bronze_helmet", 1);
        v11.GearSet("mining").Presets[0][EquipSlot.Weapon] = "bronze_sword";
        v11.GearSet("mining").Presets[0][EquipSlot.Head] = "bronze_helmet";
        v11.GearSet("fishing").Presets[2][EquipSlot.Weapon] = "bronze_sword"; // one sword, noted twice
        string j11 = SaveSerializer.ToJson(v11.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 11");
        var m = new Game(content, SaveSerializer.FromJson(j11), new SystemRng(1));
        Check(m.State.Bank.Count("bronze_sword") == 0 && m.HeldCount("bronze_sword") == 1, "noted sword held once: " + m.HeldCount("bronze_sword"));
        Check(m.State.Bank.Count("bronze_helmet") == 0 && Gear.Worn(m.State, EquipSlot.Head) == "bronze_helmet" && m.HeldCount("bronze_helmet") == 1, "worn loadout untouched, spare helmet held");
        Check(m.GearSet("mining").Presets[0].Count + m.GearSet("fishing").Presets[2].Count == 2, "the second note of the sword dropped");
    }

    static void SkillingOutfits()
    {
        var g = NewGame();
        string why;
        const string O = "outfit_woodcutting";
        Check(Outfits.For(content, "woodcutting").Id == O, "one per skill");
        foreach (var sk in content.SkillList)
            Check((sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing) == (Outfits.For(content, sk.Id) != null), "outfit for every trade: " + sk.Id);
        // Shop
        Check(!g.BuyOutfit(O, out why) && why.StartsWith("Need"), "costs coins: " + why);
        long cost = content.Item(O).Outfit.Cost;
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(g.BuyOutfit(O, out why) && g.State.Bank.Count(O) == 1 && g.State.Coins == 0, "bought into the bank");
        Check(Completion.HasItem(g.State, O), "counts as obtained");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyOutfit(O, out why) && why == "You already have one" && g.State.Coins == cost, "only one: " + why);
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        // Buying only fills the bank: no loadout is touched, nothing is put on
        Check(!g.State.GearSets.ContainsKey("woodcutting"), "buying doesn't make or fill the woodcutting set");
        Check(Gear.Worn(g.State, EquipSlot.Body) == null, "buying doesn't put it on");
        // Only in its own skill's gear set
        Check(g.CanEquip(O, EquipSlot.Body) != null, "can't wear it in another set");
        Check(g.CanSetLoadoutItem("fishing", O, EquipSlot.Body) != null, "can't save it in another skill's set");
        Check(!g.SetLoadoutItem(GearSets.Combat, 1, EquipSlot.Body, O, out why) && why.StartsWith("Only for"), "nor combat: " + why);
        Check(g.Equip(O, out why) && g.GearSet("woodcutting").Presets[0][EquipSlot.Legs] == O && Gear.Worn(g.State, EquipSlot.Body) == null,
            "equip from the bank saves it in its own set: " + why);
        g.StartSkill("woodcutting", "tree_normal", out why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "goes on when training: " + sl);
        // One item in three slots
        g.Unequip(EquipSlot.Body);
        g.State.Bank.Add("bronze_helmet", 1);
        g.Equip("bronze_helmet");
        Check(g.Equip(O, out why), "wear: " + why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "fills " + sl);
        Check(g.State.Bank.Count(O) == 0 && g.State.Bank.Count("bronze_helmet") == 1, "helmet came off, outfit out of the bank");
        Check(Gear.Totals(content, g.State).Defence == 0, "no combat stats");
        Check(g.Unequip(EquipSlot.Legs) && g.State.Bank.Count(O) == 1, "taking off the legs returns the outfit");
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == null, "all three slots empty: " + sl);
        g.Equip(O, EquipSlot.Head, out why);
        Check(Gear.Worn(g.State, EquipSlot.Legs) == O, "equipping in the head slot fills all three");
        g.Equip("bronze_helmet");
        Check(Gear.Worn(g.State, EquipSlot.Body) == null && g.State.Bank.Count(O) == 1, "a helmet over it sends the whole outfit back");
        g.Unequip(EquipSlot.Head);
        // A save with an outfit in another skill's set: it's moved to its own on load
        var bad = NewGame();
        bad.WearGearSet("fishing", 0);
        bad.GearSet("fishing").Presets[1][EquipSlot.Body] = "outfit_mining";
        var fixedUp = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(bad.State)), new SystemRng(1));
        Check(!fixedUp.GearSet("fishing").Presets[1].ContainsValue("outfit_mining"), "dropped from the fishing set");
        Check(!fixedUp.State.GearSets.ContainsKey("mining") && fixedUp.State.Bank.Count("outfit_mining") == 1, "left in the bank, not forced into the mining set");
        // Taking it out of its set sticks after a reload
        var off = NewGame();
        off.State.Bank.Add("outfit_mining", 1);
        off.StartSkill("mining", "rock_copper", out why);
        Check(off.Equip("outfit_mining") && Gear.Worn(off.State, EquipSlot.Body) == "outfit_mining", "worn for mining");
        off.Unequip(EquipSlot.Body);
        var offBack = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(1));
        Check(Gear.Worn(offBack.State, EquipSlot.Body) == null && !offBack.GearSet("mining").Presets[0].ContainsValue("outfit_mining"), "a removed outfit stays off after loading");
        // XP bonus, only in its skill
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Equip(O);
        Check(g.BestFor(EquipSlot.Body) == null, "equip best leaves an outfit on");
        double before = g.State.Skill("woodcutting").Xp;
        g.AddXp("woodcutting", 100);
        double gained = g.State.Skill("woodcutting").Xp - before;
        Check(gained > 0 && Math.Abs(g.State.Stats.Get(Stat.OutfitXp) - gained * 0.05 / 1.05) < 1e-6, "+5% woodcutting XP: " + gained);
        double mb = g.State.Skill("mining").Xp;
        g.AddXp("mining", 100);
        Check(Math.Abs(g.State.Skill("mining").Xp - mb - 100 * g.PetXpMultiplier("mining")) < 1e-6, "no bonus elsewhere");
        // Gear sets: the outfit stays in the woodcutting set
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Head) == O, "in the woodcutting set");
        g.StartCombat("chicken", out why);
        Check(Gear.Worn(g.State, EquipSlot.Body) == null && g.State.Bank.Count(O) == 0 && g.HeldCount(O) == 1, "combat set takes it off, woodcutting holds it");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyOutfit(O, out why) && why == "You already have one", "a held outfit counts as owned");
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        g.StartSkill("woodcutting", "tree_normal", out why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "back on for woodcutting: " + sl);
        Check(g.State.Bank.Count(O) == 0, "only one outfit used");
        // Saving it into a loadout you don't wear, and clearing one slot clears all
        g.State.Bank.Add("outfit_mining", 1);
        Check(g.SetLoadoutItem("mining", 0, EquipSlot.Legs, "outfit_mining", out why), "note in mining: " + why);
        foreach (var sl in Outfits.Slots) Check(g.GearSet("mining").Presets[0][sl] == "outfit_mining", "noted in " + sl);
        g.SetLoadoutItem("mining", 0, EquipSlot.Head, null, out why);
        Check(g.GearSet("mining").Presets[0].Count == 0, "cleared whole");
        // Save round trip keeps it in three slots
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(back.State, sl) == O, "saved in " + sl);
        Check(back.Unequip(EquipSlot.Body) && back.State.Bank.Count(O) == 1, "loaded outfit comes off whole");
    }

    /// <summary>A game at level 99 in a skill, wearing that skill's gloves (bought, then trained), with this rng.</summary>
    static Game GlovedGame(string skill, string node, IRng rng)
    {
        var g = new Game(content, GameState.CreateNew("p1", "Test", T0), rng);
        g.DevOpenAllAreas();
        AllMasters(g);
        g.State.Skill(skill).Xp = XpTable.XpForLevel(99);
        var gl = Gloves.For(content, skill);
        g.State.Bank.Add(ItemIds.Coins, gl.Glove.Cost);
        string why;
        Check(g.BuyGloves(gl.Id, out why), "buy " + gl.Id + ": " + why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == null && !g.State.GearSets.ContainsKey(skill), "bought into the bank only: " + gl.Id);
        Check(g.Equip(gl.Id, out why), "equip " + gl.Id + " into its set: " + why);
        foreach (var i in g.Inputs(content.Node(skill, node))) g.State.Bank.Add(i.ItemId, i.Count * 5);
        Check(g.StartSkill(skill, node, out why), "train " + skill + ": " + why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == gl.Id, gl.Id + " go on when training");
        return g;
    }

    static void SkillGlovesRules()
    {
        string why;
        // One pair per trade, each with its own perk
        var perks = new HashSet<GlovePerk>();
        foreach (var sk in content.SkillList)
        {
            var it = Gloves.For(content, sk.Id);
            bool trade = sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing;
            Check(trade == (it != null), "gloves for every trade: " + sk.Id);
            if (it == null) continue;
            Check(perks.Add(it.Glove.Perk), "own perk: " + it.Id);
            Check(it.Equip.Slot == EquipSlot.Gloves && Gear.Score(it.Equip) == 0, "gloves slot, no combat stats: " + it.Id);
            Check(!string.IsNullOrEmpty(Gloves.Describe(it.Glove)), "described: " + it.Id);
        }
        Check(perks.Count == Enum.GetValues(typeof(GlovePerk)).Length, "every perk used");

        // Shop: locked until level 99, then costs coins
        var g = NewGame();
        const string G = "gloves_smithing";
        long cost = content.Item(G).Glove.Cost;
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyGloves(G, out why) && why.StartsWith("Reach level 99"), "locked below 99: " + why);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(98);
        Check(g.CanBuyGloves(G) != null, "still locked at 98");
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(99);
        g.State.Bank.TryRemove(ItemIds.Coins, 1);
        Check(!g.BuyGloves(G, out why) && why.StartsWith("Need"), "costs coins: " + why);
        g.State.Bank.Add(ItemIds.Coins, 1);
        Check(g.BuyGloves(G, out why) && g.State.Bank.Count(G) == 1 && g.State.Coins == 0, "bought into the bank: " + why);
        Check(Completion.HasItem(g.State, G), "counts as obtained");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(g.CanBuyGloves(G) == "You already have a pair", "only one pair");
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        Check(!g.State.GearSets.ContainsKey("smithing") && Gear.Worn(g.State, EquipSlot.Gloves) == null, "buying doesn't touch any loadout");
        Check(g.Equip(G, out why) && g.GearSet("smithing").Presets[0][EquipSlot.Gloves] == G, "equip saves them in the smithing set: " + why);
        Check(g.CanSetLoadoutItem(GearSets.Combat, G, EquipSlot.Gloves).StartsWith("Only for"), "not in the combat set");
        Check(g.State.Bank.Count(G) == 0 && g.HeldCount(G) == 1 && g.CanBuyGloves(G) == "You already have a pair", "held by smithing, still owned");
        Check(g.CanSetLoadoutItem("mining", G, EquipSlot.Gloves) != null, "nor another skill's");
        var smelt = content.Node("smithing", "smelt_bronze");
        double keep = g.KeepChance(smelt);
        g.State.Bank.Add("ore_copper", 10); g.State.Bank.Add("ore_tin", 10);
        Check(g.StartSkill("smithing", "smelt_bronze", out why) && Gear.Worn(g.State, EquipSlot.Gloves) == G, "on while smithing: " + why);
        Check(Math.Abs(g.KeepChance(smelt) - keep - 0.15) < 1e-9, "Keep: +15% to keep materials");
        Check(g.BestFor(EquipSlot.Gloves) == null, "equip best leaves skill gloves on");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(Gear.Worn(back.State, EquipSlot.Gloves) == G, "saved");
        g.StartCombat("chicken", out why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == null && g.State.Bank.Count(G) == 0 && g.HeldCount(G) == 1, "combat set takes them off, smithing holds them");
        // A save with gloves in another skill's set: moved to their own on load
        var bad = NewGame();
        bad.GearSet("fishing").Presets[1][EquipSlot.Gloves] = "gloves_mining";
        var fixedUp = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(bad.State)), new SystemRng(1));
        Check(!fixedUp.GearSet("fishing").Presets[1].ContainsValue("gloves_mining") && fixedUp.State.Bank.Count("gloves_mining") == 1, "dropped from the fishing set, still in the bank");

        // Perks, one by one (FixedRng: every roll returns Value)
        var w = GlovedGame("woodcutting", "tree_normal", new FixedRng { Value = 0.04 }); // under the 5% nest, over the tree's own
        w.Tick(w.ActionSeconds(content.Node("woodcutting", "tree_normal")) + 0.01);
        Check(w.State.Bank.Count("bird_nest") == 1, "Nest: a bird nest with the log");
        var m = GlovedGame("mining", "rock_copper", new FixedRng { Value = 0.02 });
        m.Tick(m.ActionSeconds(content.Node("mining", "rock_copper")) + 0.01);
        Check(m.State.Bank.Count("sapphire") == 1, "Gem: a sapphire with the ore");
        var f = GlovedGame("fishing", "spot_shrimp", new FixedRng { Value = 0.1 });
        f.Tick(f.ActionSeconds(content.Node("fishing", "spot_shrimp")) + 0.01);
        Check(f.State.Bank.Count("shrimp") > 0 && f.State.Bank.Count("raw_shrimp") == 0, "Cooked: the catch comes out cooked");
        var fr = GlovedGame("foraging", "flax_patch", new FixedRng { Value = 0 }); // junk would always hit
        fr.Tick(fr.ActionSeconds(content.Node("foraging", "flax_patch")) * 3 + 0.01);
        Check(fr.State.Stats.Get(Stat.SkillJunk("foraging")) == 0 && fr.State.Bank.Count("flax") > 0, "NoJunk: no junk");
        var th = GlovedGame("thieving", "npc_farmer", new SystemRng(1));
        var farmer = content.Node("thieving", "npc_farmer");
        double plain = TheftDef.Chance(farmer, 99, 1);
        Check(Math.Abs(((SkillAction)th.CurrentAction).SuccessChance - (1 - (1 - plain) * 0.5)) < 1e-9, "Slippery: caught half as often");
        var sail = content.Skill("sailing").Nodes[0];
        var plainSail = NewGame(); plainSail.State.Skill("sailing").Xp = XpTable.XpForLevel(99);
        var sa = GlovedGame("sailing", sail.Id, new SystemRng(1));
        Check(Math.Abs(plainSail.ActionSeconds(sail) / sa.ActionSeconds(sail) - 1.15) < 1e-9, "Swift: 15% faster");
        var cook = content.Node("cooking", "cook_shrimp");
        var plainCook = NewGame();
        var ck = GlovedGame("cooking", "cook_shrimp", new SystemRng(1));
        Check(Math.Abs(ck.DoubleChance(cook) - plainCook.DoubleChance(cook) - 0.15) < 1e-9, "Double: +15% double output");
        Check(Math.Abs(plainCook.ActionSeconds(cook) - ck.ActionSeconds(cook)) < 1e-9 && plainSail.KeepChance(cook) == ck.KeepChance(cook), "no other skill's perk");
        // Crafting: double mastery XP; Fletching: clicks push twice as far
        var craftNode = content.Skill("crafting").Nodes[0];
        var cr = GlovedGame("crafting", craftNode.Id, new FixedRng { Value = 0.99 });
        cr.Tick(cr.ActionSeconds(craftNode) + 0.01);
        Check(Math.Abs(cr.State.Skill("crafting").GetMasteryXp(craftNode.Id) - craftNode.MasteryXpPerAction * 2) < 1e-9, "Mastery: double mastery XP");
        var fl = GlovedGame("fletching", "fletch_crude_bow", new SystemRng(1));
        fl.ActiveClick();
        Check(Math.Abs(fl.CurrentAction.Progress01 - GameRules.ActiveClickFraction * 2) < 1e-9, "Nimble: a click pushes twice as far");
        // Inscription: coins worth a quarter of what you made
        NodeDef ins = null;
        foreach (var n in content.Skill("inscription").Nodes) if (ins == null || n.LevelRequired < ins.LevelRequired) ins = n;
        var sc = GlovedGame("inscription", ins.Id, new FixedRng { Value = 0.99 });
        long paid = 0; // from the action itself (achievement rewards also pay coins)
        sc.ActionCompleted += info => { foreach (var st in info.Gained) if (st.ItemId == ItemIds.Coins) paid += st.Count; };
        sc.Tick(sc.ActionSeconds(ins) + 0.01);
        var made = content.Item(ins.Outputs[0].ItemId);
        long expect = (long)Math.Round(made.SellValue * sc.State.Bank.Count(made.Id) * 0.25);
        Check(expect > 0 && paid == expect, "Stipend: " + paid + " coins, expected " + expect);
    }

    static void GearCombat()
    {
        var bare = NewGame();
        var geared = NewGame();
        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints })
        {
            bare.State.Skill(sk).Xp = XpTable.XpForLevel(25);
            geared.State.Skill(sk).Xp = XpTable.XpForLevel(25);
        }
        foreach (var p in new[] { "sword", "helmet", "shield", "platelegs", "platebody" }) { geared.State.Bank.Add("steel_" + p, 1); }
        Check(geared.EquipBest() == 5, "full steel worn");
        var sk2 = content.Monster("skeleton");
        Check(CombatFormulas.PlayerMaxHit(content, geared.State) == CombatFormulas.PlayerMaxHit(content, bare.State) + content.Item("steel_sword").Equip.Strength
            + content.Item("steel_helmet").Equip.Strength + content.Item("steel_platelegs").Equip.Strength + content.Item("steel_platebody").Equip.Strength, "sword and plate add max hit");
        Check(CombatFormulas.PlayerHitChance(content, geared.State, sk2) > CombatFormulas.PlayerHitChance(content, bare.State, sk2), "accuracy helps");
        Check(CombatFormulas.MonsterHitChance(content, geared.State, sk2) < CombatFormulas.MonsterHitChance(content, bare.State, sk2) * 0.7, "armour helps a lot");
        Check(CombatFormulas.SecondsPerKill(content, geared.State, sk2) < CombatFormulas.SecondsPerKill(content, bare.State, sk2), "faster kills");
        // Played out: the same 30 minutes with the same rolls kill more with gear.
        string why;
        foreach (var g in new[] { bare, geared }) { g.State.Bank.Add("shrimp", 5000); g.SetFood("shrimp"); g.StartCombat("skeleton", out why); g.Tick(1800); }
        double kb = bare.State.Stats.Get(Stat.Kills("skeleton")), kg = geared.State.Stats.Get(Stat.Kills("skeleton"));
        Check(kg > kb * 1.3, "gear kills more: " + kg + " vs " + kb);
        Check(geared.State.Stats.Get(Stat.FoodEaten) < bare.State.Stats.Get(Stat.FoodEaten), "and eats less");
    }

    static void GearContent()
    {
        // Every metal makes every piece, from its own bars, and the piece is better than the metal before it.
        foreach (var piece in new[] { "sword", "helmet", "shield", "platelegs", "platebody" })
        {
            int prev = 0;
            foreach (var metal in Metals)
            {
                var it = content.Item(metal + "_" + piece);
                var n = content.Node("smithing", "smith_" + metal + "_" + piece);
                Check(it != null && it.Equip != null && n != null && n.Inputs[0].ItemId == "bar_" + metal && n.Outputs[0].ItemId == it.Id, metal + " " + piece + " is smithed from its bars");
                if (it == null || it.Equip == null) continue;
                Check(Gear.Score(it.Equip) > prev, it.Id + " beats the tier before");
                prev = Gear.Score(it.Equip);
                Check(it.SellValue > n.Inputs[0].Count * content.Item(n.Inputs[0].ItemId).SellValue, it.Id + " sells for more than its bars");
            }
        }
        // Monster-only gear: dropped, not smithed, and each higher monster is tougher than the one before.
        foreach (var id in new[] { "bone_helmet", "troll_club", "wyvern_shield" })
        {
            var src = Completion.Sources(content, id);
            Check(src.Count > 0, id + " has a source");
            foreach (var sk in content.SkillList) foreach (var n in sk.Nodes) foreach (var o in n.Outputs) Check(o.ItemId != id, id + " is monster-only");
        }
        MonsterDef last = null;
        foreach (var m in content.MonsterList)
        {
            if (last != null) Check(m.Hitpoints > last.Hitpoints && m.AttackLevel >= last.AttackLevel, m.Id + " is tougher than " + last.Id);
            last = m;
        }
        // Worn gear survives a save; bad slots and unknown items are dropped harmlessly.
        var g = NewGame();
        g.State.Bank.Add("bronze_shield", 1);
        g.Equip("bronze_shield");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Gear.Worn(back, EquipSlot.Shield) == "bronze_shield" && !back.Bank.Has("bronze_shield"), "worn gear saved");
        var json = SaveSerializer.ToJson(g.State).Replace("\"Shield\"", "\"Tail\"");
        Check(SaveSerializer.FromJson(json).Equipment.Count == 0, "unknown slot ignored");
        back.Equipment[EquipSlot.Head] = "no_such_item";
        Check(Gear.Totals(content, back).Defence == content.Item("bronze_shield").Equip.Defence, "unknown item adds nothing");
    }

    static readonly string[] Metals = { "bronze", "iron", "steel", "duskite", "starsteel" };

    static void MetalTiers()
    {
        // Each metal is a full tier: a bar from Smithing, gear, and a tool for every gather/process skill,
        // and each tier unlocks later and costs more than the one before.
        int prevSmelt = 0, prevWear = 0;
        long prevCost = 0;
        foreach (var metal in Metals)
        {
            var bar = content.Item("bar_" + metal);
            var smelt = content.Node("smithing", "smelt_" + metal);
            Check(bar != null && smelt != null && smelt.Outputs[0].ItemId == bar.Id, metal + " bar is smelted");
            if (smelt == null) continue;
            Check(smelt.LevelRequired >= prevSmelt, metal + " smelts after the metal before");
            prevSmelt = smelt.LevelRequired;
            int wear = content.Item(metal + "_sword").Equip.Level;
            Check(wear > prevWear || metal == "bronze", metal + " gear is worn later than the tier before");
            prevWear = wear;
            foreach (var sk in content.SkillList)
            {
                if (sk.Kind == SkillKind.Combat || sk.Kind == SkillKind.Quest) continue;
                var tool = content.Upgrade(sk.Id + "_tool_" + metal);
                Check(tool != null && tool.Material == metal, sk.Id + " has a " + metal + " tool");
                if (tool == null) continue;
                if (sk.Id == "woodcutting") { Check(tool.BaseCost > prevCost, metal + " tool costs more"); prevCost = tool.BaseCost; }
            }
        }
        // The new ores come from Mining, from level 1 up the chain works: mine, smelt, smith, wear.
        var g = NewGame();
        g.State.Skill("mining").Xp = XpTable.XpForLevel(70);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(80);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
        string why;
        Check(g.StartSkill("mining", "rock_starsteel", out why), "mine starsteel: " + why);
        g.Tick(70);
        long ore = g.State.Bank.Count("ore_starsteel");
        Check(ore >= 10, "starsteel ore mined: " + ore);
        g.State.Bank.Add("coal", ore * 3);
        Check(g.StartSkill("smithing", "smelt_starsteel", out why), "smelt starsteel: " + why);
        g.Tick(3.5 * ore + 1);
        Check(g.State.Bank.Count("bar_starsteel") >= ore, "bars smelted: " + g.State.Bank.Count("bar_starsteel"));
        Check(g.StartSkill("smithing", "smith_starsteel_sword", out why), "smith a starsteel sword: " + why);
        g.Tick(3);
        Check(g.Equip("starsteel_sword", out why), "wear it: " + why);
        // Steel gear still loses to the new tiers: a duskite or starsteel set beats steel.
        Check(Gear.Score(content.Item("duskite_platebody").Equip) > Gear.Score(content.Item("steel_platebody").Equip), "duskite beats steel");
    }

    static readonly string[] Fish = { "shrimp", "perch", "trout", "mackerel", "salmon", "glimmerfin", "sturgeon", "moonray" };

    static void FoodLadder()
    {
        int prevHeal = 0, prevLevel = 0;
        foreach (var f in Fish)
        {
            var food = content.Item(f);
            var spot = content.Node("fishing", "spot_" + f);
            var cook = content.Node("cooking", "cook_" + f);
            Check(food != null && spot != null && cook != null, f + ": spot, recipe and food");
            if (food == null || spot == null || cook == null) continue;
            Check(spot.Outputs[0].ItemId == "raw_" + f && cook.Inputs[0].ItemId == "raw_" + f && cook.Outputs[0].ItemId == f, f + " chain: fish raw, cook it");
            Check(food.Heal > prevHeal && spot.LevelRequired > prevLevel - 1 && cook.LevelRequired == spot.LevelRequired, f + " heals more and unlocks later");
            prevHeal = food.Heal;
            prevLevel = spot.LevelRequired + 1;
        }
        // Fish it, cook it, eat it in a fight.
        var g = NewGame();
        g.State.Skill("fishing").Xp = XpTable.XpForLevel(80);
        g.State.Skill("cooking").Xp = XpTable.XpForLevel(80);
        string why;
        Check(g.StartSkill("fishing", "spot_moonray", out why), "fish moonray: " + why);
        g.Tick(80);
        Check(g.State.Bank.Count("raw_moonray") >= 10, "moonray caught");
        Check(g.StartSkill("cooking", "cook_moonray", out why), "cook it");
        g.Tick(400);
        Check(g.IsIdle && g.State.Bank.Count("moonray") >= 10, "cooked until out: " + g.State.Bank.Count("moonray"));
        Check(g.SetFood("moonray") && g.FoodChoices().Exists(it => it.Id == "moonray"), "moonray is combat food");
    }

    static void LateMonsters()
    {
        // At the monster's level with starsteel and the best fish, an hour of fighting has no deaths;
        // with no gear and no food you lose. Every late monster has a rare gear drop only it gives.
        foreach (var m in new[] { "stone_golem", "wraith", "frost_giant", "elder_drake" })
        {
            var md = content.Monster(m);
            Check(md != null, m + " exists");
            if (md == null) continue;
            int lvl = md.AttackLevel;
            Func<bool, Game> make = geared =>
            {
                var g = NewGame(11);
                foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) g.State.Skill(sk).Xp = XpTable.XpForLevel(lvl);
                if (geared)
                {
                    foreach (var p in new[] { "sword", "helmet", "shield", "platelegs", "platebody" }) g.State.Bank.Add("starsteel_" + p, 1);
                    g.EquipBest();
                    g.State.Bank.Add("moonray", 100000);
                    g.SetFood("moonray");
                }
                return g;
            };
            var good = make(true);
            string why;
            good.StartCombat(m, out why);
            good.Tick(3600);
            Check(good.State.Stats.Get(Stat.Deaths) == 0 && good.State.Stats.Get(Stat.Kills(m)) >= 15, m + ": geared and fed, no deaths: " + good.State.Stats.Get(Stat.Kills(m)) + " kills");
            var bad = make(false);
            bad.StartCombat(m, out why);
            bad.Tick(3600);
            Check(bad.State.Stats.Get(Stat.Deaths) > 0, m + ": no gear and no food loses");
            bool unique = false;
            foreach (var d in md.Drops)
            {
                var it = content.Item(d.ItemId);
                if (it != null && it.Equip != null && Rarity.Of(d) == DropRarity.VeryRare) unique = true;
            }
            Check(unique, m + " has a very rare gear drop");
        }
    }

    static void OvertimeRules()
    {
        Func<Game> make = () =>
        {
            var x = NewGame();
            x.State.Bank.Add(ItemIds.Coins, 10000000);
            x.State.Skill("woodcutting").Xp = XpTable.XpForLevel(60);
            return x;
        };
        var g = make();
        string why;
        Check(g.CanBuyOvertime("woodcutting") == "Hire a worker first" && !g.BuyOvertime("woodcutting", out why), "needs a hired worker");
        g.Buy("woodcutting_worker2", out why);
        long cost = g.OvertimeCost("woodcutting");
        Check(cost == 300, "a shift costs 3% of the workers' hire price: " + cost);
        long coins = g.State.Coins;
        Check(g.BuyOvertime("woodcutting", out why), "buy a shift: " + why);
        Check(g.State.Coins == coins - cost && g.State.Stats.Get(Stat.OvertimeCoins) == cost && g.State.Stats.Get(Stat.OvertimeShifts) == 1, "paid and counted");
        Check(g.State.OvertimeLeft("woodcutting") == 3600, "one hour booked");
        Check(Math.Abs(g.Boosts("woodcutting").SpeedMultiplier - 2.5) < 1e-9, "hired worker at 1.5x: 2 workers -> x2.5");
        Check(g.Boosts("mining").SpeedMultiplier == 1 && !g.Boosts("mining").Overtime, "other skills untouched");
        // Idle or training something else doesn't use it.
        g.Tick(500);
        g.StartSkill("mining", "rock_copper", out why);
        g.Tick(500);
        Check(g.State.OvertimeLeft("woodcutting") == 3600, "only runs down while woodcutting");
        // Cap.
        for (int i = 0; i < 7; i++) g.BuyOvertime("woodcutting", out why);
        Check(g.State.OvertimeLeft("woodcutting") == 8 * 3600 && g.CanBuyOvertime("woodcutting").StartsWith("Up to"), "8h cap: " + g.CanBuyOvertime("woodcutting"));
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.OvertimeLeft("woodcutting") == 8 * 3600 && back.OvertimeLeft("mining") == 0, "saved");

        // Runs out mid-tick at the exact moment: one big tick = many small ones.
        var big = make();
        var small = make();
        int ended = 0;
        big.OvertimeEnded += id => ended++;
        foreach (var x in new[] { big, small })
        {
            x.Buy("woodcutting_worker2", out why);
            x.BuyOvertime("woodcutting", out why);
            x.StartSkill("woodcutting", "tree_normal", out why);
        }
        big.Tick(5000);
        for (int i = 0; i < 10000; i++) small.Tick(0.5);
        double nb = big.State.Stats.Get(Stat.SkillActions("woodcutting")), ns = small.State.Stats.Get(Stat.SkillActions("woodcutting"));
        var plain = make();
        plain.Buy("woodcutting_worker2", out why);
        plain.StartSkill("woodcutting", "tree_normal", out why);
        plain.Tick(5000);
        double np = plain.State.Stats.Get(Stat.SkillActions("woodcutting"));
        Check(nb > np * 1.15 && nb < np * 1.25, "overtime for 3600 of 5000s gives ~+18% actions: " + nb + " vs " + np);
        Check(Math.Abs(nb - ns) <= 1, "small ticks match: " + ns);
        Check(big.State.OvertimeLeft("woodcutting") == 0 && !big.State.Overtime.ContainsKey("woodcutting") && ended == 1, "ran out once: " + ended);
        Check(Math.Abs(big.State.Stats.Get(Stat.SkillSeconds("woodcutting")) - 5000) < 1e-6, "seconds trained still exact");
    }

    static void ForemanRules()
    {
        Func<Game> make = () =>
        {
            var x = NewGame();
            x.State.Bank.Add(ItemIds.Coins, 10000000);
            x.State.Skill("woodcutting").Xp = XpTable.XpForLevel(60);
            x.State.Skill("mining").Xp = XpTable.XpForLevel(60);
            return x;
        };
        string why;

        // Shop: gathering skills only (not Thieving), after the second worker.
        foreach (var sk in content.SkillList)
        {
            bool sells = false;
            foreach (var u in content.UpgradesForSkill(sk.Id)) if (u.Kind == UpgradeKind.Foreman) sells = true;
            bool want = sk.Id == "woodcutting" || sk.Id == "mining" || sk.Id == "fishing" || sk.Id == "foraging" || sk.Id == "sailing";
            Check(sells == want, sk.Id + (want ? " sells a foreman" : " sells no foreman"));
        }
        var g = make();
        Check(!g.Buy("woodcutting_foreman", out why) && why == "Requires " + content.Upgrade("woodcutting_worker2").Name, "needs the 2nd worker: " + why);
        Check(!g.AssignForeman("woodcutting", "tree_normal", out why) && why == "Hire a foreman first", "can't assign before hiring");
        g.Buy("woodcutting_worker2", out why);
        Check(g.Buy("woodcutting_foreman", out why) && g.HasForeman("woodcutting"), "hired: " + why);
        Check(!g.ForemanWorking("woodcutting") && g.ForemanStatus("woodcutting") == "Waiting: pick a node", "waits for a node");
        Check(!g.AssignForeman("woodcutting", "tree_ironwood", out why) && why.StartsWith("Requires Woodcutting level"), "level gate: " + why);
        Check(!g.AssignForeman("woodcutting", "rock_copper", out why), "only the skill's own nodes");
        Check(g.AssignForeman("woodcutting", "tree_normal", out why) && g.ForemanWorking("woodcutting"), "assigned: " + why);
        Check(g.ForemanStatus("woodcutting") == "Gathering at Normal Tree", g.ForemanStatus("woodcutting"));
        Check(Math.Abs(g.ForemanSeconds(content.Skill("woodcutting").Node("tree_normal")) - 4 * g.ActionSeconds(content.Skill("woodcutting").Node("tree_normal"))) < 1e-9, "trip = 4x your time");

        // Idle: 25% of what you'd chop yourself, no XP or mastery.
        double xp = g.State.Skill("woodcutting").Xp;
        double trip = g.ForemanSeconds(content.Skill("woodcutting").Node("tree_normal"));
        g.Tick(trip / 2);
        Check(Math.Abs(g.ForemanProgress01("woodcutting") - 0.5) < 1e-9 && g.ForemanProgress01("mining") == 0, "trip progress for the scene");
        g.Tick(trip * 99.5 + 0.01);
        Check(g.State.Stats.Get(Stat.ForemanTrips("woodcutting")) == 100 && g.State.Stats.Get(Stat.ForemanTripsTotal) == 100, "100 trips: " + g.State.Stats.Get(Stat.ForemanTrips("woodcutting")));
        Check(g.State.Bank.Count("log_normal") >= 100, "100+ logs: " + g.State.Bank.Count("log_normal"));
        Check(g.State.Skill("woodcutting").Xp == xp && g.State.Skill("woodcutting").GetMasteryXp("tree_normal") == 0, "no XP or mastery");
        Check(g.State.Stats.Get(Stat.SkillActions("woodcutting")) == 0, "not counted as your actions");

        // Training another skill: still works. Training woodcutting: rests (and you get the usual rate).
        g.StartSkill("mining", "rock_copper", out why);
        double before = g.State.Stats.Get(Stat.ForemanTrips("woodcutting"));
        g.Tick(trip * 10);
        Check(g.State.Stats.Get(Stat.ForemanTrips("woodcutting")) - before == 10, "works while you mine");
        g.StartSkill("woodcutting", "tree_normal", out why);
        before = g.State.Stats.Get(Stat.ForemanTrips("woodcutting"));
        Check(!g.ForemanWorking("woodcutting") && g.ForemanStatus("woodcutting").StartsWith("Resting"), "rests while you chop");
        Check(g.ForemanProgress01("woodcutting") == 0, "no scene progress while resting");
        g.Tick(trip * 10);
        Check(g.State.Stats.Get(Stat.ForemanTrips("woodcutting")) == before, "no trips while you chop");
        g.StopAction();

        // A new node starts a fresh trip; null sends them home.
        g.State.Foremen["woodcutting"].Timer = 1;
        g.AssignForeman("woodcutting", "tree_normal", out why);
        Check(g.State.Foremen["woodcutting"].Timer == 1, "same node keeps the trip");
        g.AssignForeman("woodcutting", "tree_oak", out why);
        Check(g.State.Foremen["woodcutting"].NodeId == "tree_oak" && g.State.Foremen["woodcutting"].Timer == 0, "new node, fresh trip");

        // Save.
        g.State.Foremen["woodcutting"].Timer = 2.5;
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Foremen.Count == 1 && back.Foremen["woodcutting"].NodeId == "tree_oak" && back.Foremen["woodcutting"].Timer == 2.5, "saved");
        g.AssignForeman("woodcutting", null, out why);
        Check(!g.ForemanWorking("woodcutting") && g.State.Foremen.Count == 0, "sent home");

        // Overtime: speeds the foreman up and runs down at 25% while only they use it. One big tick = many small.
        var big = make();
        var small = make();
        int ended = 0;
        big.OvertimeEnded += id => ended++;
        foreach (var x in new[] { big, small })
        {
            x.Buy("woodcutting_worker2", out why);
            x.Buy("woodcutting_foreman", out why);
            x.BuyOvertime("woodcutting", out why);
            x.AssignForeman("woodcutting", "tree_normal", out why);
            x.StartSkill("mining", "rock_copper", out why);
        }
        big.Tick(20000);
        for (int i = 0; i < 40000; i++) small.Tick(0.5);
        double nb = big.State.Stats.Get(Stat.ForemanTrips("woodcutting")), ns = small.State.Stats.Get(Stat.ForemanTrips("woodcutting"));
        // 14400s at x2.5 and 5600s at x2: (14400*2.5 + 5600*2) / (3s / 0.25) = 3933 trips.
        Check(Math.Abs(nb - 3933) <= 1, "overtime trips: " + nb);
        Check(Math.Abs(nb - ns) <= 1, "small ticks match: " + ns);
        Check(big.State.Achievements.ContainsKey("foreman_1000") && small.State.Achievements.ContainsKey("foreman_1000"), "Hands-off: 1,000 trips");
        Check(!g.State.Achievements.ContainsKey("foreman_1000"), "not before 1,000 trips");
        Check(big.State.OvertimeLeft("woodcutting") == 0 && ended == 1, "4x the time to run out, once: " + ended);

        // Offline: runs while idle (nothing else to do), and the report counts the trips.
        var off = make();
        off.Buy("woodcutting_worker2", out why);
        off.Buy("woodcutting_foreman", out why);
        off.AssignForeman("woodcutting", "tree_normal", out why);
        Check(off.IsIdle && off.AnyForemanWorking, "idle with a foreman at work");
        var r = OfflineProgress.Apply(off, 3600);
        long trips;
        r.ForemanTrips.TryGetValue("woodcutting", out trips);
        Check(r.SecondsSimulated == 3600 && trips == 600 && r.Items["log_normal"] >= 600 && r.ActionDescription == null && r.HasAnything,
            "offline report: " + trips + " trips, " + r.SecondsSimulated + "s");
        Check(r.ForemanNodes["woodcutting"]["tree_normal"] == 600 && r.ForemanItems["woodcutting"]["log_normal"] == r.Items["log_normal"],
            "report says where the foreman worked and what they brought");
    }

    static void TotemTierRules()
    {
        var crafting = content.Skill("crafting");
        foreach (var wood in new[] { "normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood" })
            foreach (var kind in Totems.Kinds)
            {
                var first = content.Item(Totems.ItemId(kind, wood, 1)).Totem;
                Check(first.Tier == 1 && first.XpBonus <= 0.04 + 1e-9, wood + " tier I is small: " + first.XpBonus);
                int lastLvl = 0;
                for (int tier = 1; tier <= Totems.MaxTier; tier++)
                {
                    string id = Totems.ItemId(kind, wood, tier);
                    var it = content.Item(id);
                    Check(it != null && it.Totem != null && it.Totem.Kind == kind && it.Totem.Tier == tier, id + " exists");
                    Check(Math.Abs(it.Totem.XpBonus - first.XpBonus * tier) < 1e-9, id + " bonus = base x tier");
                    Check(it.Totem.Charges >= first.Charges, id + " charges never drop");
                    NodeDef node = null;
                    foreach (var n in crafting.Nodes) if (n.Id == "craft_" + id) node = n;
                    Check(node != null && node.Outputs[0].ItemId == id, id + " has a recipe");
                    Check(node.LevelRequired >= Totems.TierLevel(tier) && node.LevelRequired >= lastLvl, id + " level " + node.LevelRequired);
                    lastLvl = node.LevelRequired;
                    bool takesBelow = false;
                    foreach (var inp in node.Inputs) if (inp.ItemId == Totems.ItemId(kind, wood, tier - 1)) takesBelow = true;
                    Check(takesBelow == (tier > 1), id + " is carved from the tier below");
                }
            }
        Check(content.Item("totem_elderwood_5").Totem.XpBonus == 0.2, "top totem keeps +20%");
        Check(content.Item("totem_oak_3").Name == "Oak Totem III", "tier in the name");
        // A tier upgrade uses up the totem below.
        var g = NewGame();
        string why;
        g.State.Skill("crafting").Xp = XpTable.XpForLevel(40);
        g.State.Bank.Add("totem_normal", 1);
        g.State.Bank.Add("log_normal", 10);
        g.State.Bank.Add("feather", 5);
        Check(g.StartSkill("crafting", "craft_totem_normal_2", out why), "start upgrade: " + why);
        g.Tick(10);
        Check(g.State.Bank.Count("totem_normal_2") == 1 && g.State.Bank.Count("totem_normal") == 0, "upgraded: " + g.State.Bank.Count("totem_normal_2"));
    }

    static void TotemRules()
    {
        var g = NewGame();
        string why;
        const EquipSlot P1 = EquipSlot.Pocket, P2 = EquipSlot.Pocket2;
        Check(!g.Equip("totem_oak", P1, out why) && why == "Not in your bank", "need one: " + why);
        g.State.Bank.Add("totem_oak", 2);
        g.State.Bank.Add("totem_normal", 3);
        g.State.Bank.Add("bone_totem_normal", 1);
        Check(!g.Equip("totem_oak", EquipSlot.Head, out why) && why.StartsWith("Doesn't go"), "pockets only: " + why);
        int changes = 0;
        g.TotemsChanged += () => changes++;
        g.NormalizeBank();
        g.SetBankPlaceholder("totem_oak", true);
        // The whole stack goes in the chosen gear pocket; the bank keeps a placeholder (its placeholder is on).
        Check(g.Equip("totem_oak", P2, out why), "pocket oak totems: " + why);
        var p = Totems.Stack(g.State, P2);
        var def = content.Item("totem_oak").Totem;
        Check(Gear.Worn(g.State, P2) == "totem_oak" && p.Count == 2 && p.Charges == def.Charges && g.State.Bank.Count("totem_oak") == 0, "whole stack worn");
        Check(g.IsBankPlaceholder("totem_oak"), "placeholder left in the bank");
        Check(Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P2, "active from pocket 2");
        Check(Gear.Totals(content, g.State).Accuracy == 0, "a totem adds no combat stats");
        // Skilling XP gets the bonus; combat XP doesn't.
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(30); // 10 chops
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - 10 * 10 * (1 + def.XpBonus)) < 1e-6, "+7.5% woodcutting xp: " + g.State.Skill("woodcutting").Xp);
        Check(p.Charges == def.Charges - 10 && p.Count == 2, "a charge per action: " + p.Charges);
        Check(Math.Abs(g.State.Stats.Get(Stat.TotemXp) - 10 * 10 * def.XpBonus) < 1e-6, "totem xp counted");
        Check(g.State.Stats.Get(Stat.TotemsUsed) == 1, "one started");
        Check(Totems.Bonus(content, g.State, SkillIds.Melee) == 0, "skilling totem doesn't boost combat");
        // The same totem adds to its pocket, wherever no pocket is named.
        g.State.Bank.Add("totem_oak", 1);
        Check(g.Equip("totem_oak") && p.Count == 3 && p.Charges == def.Charges - 10, "same totem stacks");
        // Pocket 1 goes first; pocket 2 waits.
        Check(g.Equip("totem_normal", P1, out why) && Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P1, "pocket 1 first");
        Check(Totems.Bonus(content, g.State, "mining") == 0.01, "its bonus counts");
        // A different totem swaps the old stack out; the started one is used up.
        g.Tick(3); // one chop on the normal totem
        Check(g.Equip("bone_totem_normal", P1, out why) && g.State.Bank.Count("totem_normal") == 2 && Gear.Worn(g.State, P1) == "bone_totem_normal", "swap: 2 of 3 back");
        Check(Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P2 && Totems.ActiveSlot(content, g.State, TotemKind.Combat) == P1, "each kind finds its pocket");
        // Untouched stacks come back whole; Equip best leaves pocketed totems alone.
        g.Equip("totem_normal", P1, out why);
        Check(g.State.Bank.Count("bone_totem_normal") == 1 && g.BestFor(P1) == null, "bone back; best leaves totems");
        Check(g.Unequip(P1) && Gear.Worn(g.State, P1) == null && !g.State.TotemStacks.ContainsKey(P1) && g.State.Bank.Count("totem_normal") == 2, "unused stack back whole");
        Check(!g.Unequip(P1), "empty pocket: nothing");
        // A stack runs through, one totem after another, then the pocket frees up.
        changes = 0;
        g.Tick(3 * (def.Charges - 10 + 2 * def.Charges) + 2);
        Check(Gear.Worn(g.State, P2) == null && Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == null, "stack runs out");
        Check(changes == 3, "event per totem finished: " + changes);
        Check(g.State.Stats.Get(Stat.TotemsUsed) == 4, "every started totem counted: " + g.State.Stats.Get(Stat.TotemsUsed));
        // Pocket gear and a totem share the pockets: one swaps the other out.
        var c2 = ContentDb.CreateDefault();
        c2.AddItem(new ItemDef { Id = "lucky_pebble", Name = "Lucky Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 2 } });
        var pg = new Game(c2, GameState.CreateNew("p", "T", T0), new SystemRng(1));
        pg.State.Bank.Add("lucky_pebble", 1);
        pg.State.Bank.Add("totem_normal", 2);
        pg.Equip("lucky_pebble");
        Check(pg.Equip("totem_normal") && Gear.Worn(pg.State, P2) == "totem_normal", "totem takes the free pocket");
        pg.Unequip(P1);
        Check(pg.Equip("lucky_pebble", P2, out why) && pg.State.Bank.Count("totem_normal") == 2 && !pg.State.TotemStacks.ContainsKey(P2), "gear swaps a totem stack out whole: " + why);
        // The bank's pocket slots: a totem moves between pockets with its started one, swapping places with what's there.
        var m = NewGame();
        m.State.Bank.Add("totem_normal", 3);
        m.State.Bank.Add("bone_totem_normal", 2);
        Check(m.PocketTotem("totem_normal", P1, out why) && Totems.Stack(m.State, P1).Count == 3, "pocket into an empty slot: " + why);
        Check(m.CanPocketTotem("totem_normal", P1) != null, "already there, none in the bank");
        Totems.Stack(m.State, P1).Charges = 7;
        m.PocketTotem("bone_totem_normal", P2, out why);
        m.State.Bank.Add("totem_normal", 1);
        Check(m.PocketTotem("totem_normal", P2, out why), "move to the other pocket: " + why);
        Check(Gear.Worn(m.State, P2) == "totem_normal" && Totems.Stack(m.State, P2).Count == 4 && Totems.Stack(m.State, P2).Charges == 7, "moved whole, bank copies added");
        Check(Gear.Worn(m.State, P1) == "bone_totem_normal" && Totems.Stack(m.State, P1).Count == 2 && m.State.Bank.Count("bone_totem_normal") == 0, "the other stack swapped in");
        Check(m.PocketTotem("totem_normal", P1, out why) && Gear.Worn(m.State, P2) == "bone_totem_normal", "and back");
        m.Unequip(P2);
        Check(m.PocketTotem("totem_normal", P2, out why) && Gear.Worn(m.State, P1) == null && !m.State.TotemStacks.ContainsKey(P1), "move into an empty pocket leaves the old one empty");
        Check(m.CanPocketTotem("totem_normal", EquipSlot.Head) != null && m.CanPocketTotem("bronze_sword", P1) != null, "pockets and totems only");
        // Combat totem: spent per kill, boosts combat XP only.
        Check(g.Equip("bone_totem_normal", P1, out why), "pocket bone totem: " + why);
        Check(Totems.Bonus(content, g.State, SkillIds.Hitpoints) == 0.01 && Totems.Bonus(content, g.State, "mining") == 0, "bone totem boosts combat");
        g.StartCombat("chicken", out why);
        g.Tick(300);
        double kills = g.State.Stats.Get(Stat.Kills("chicken"));
        Check(kills > 0 && Totems.Stack(g.State, P1).Charges == 100 - kills, "a charge per kill");
        // Saved; a totem worn without a stack is fixed up as a stack of one.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var bt = Totems.Stack(back, P1);
        Check(Gear.Worn(back, P1) == "bone_totem_normal" && bt != null && bt.Count == 1 && bt.Charges == 100 - kills && Gear.Worn(back, P2) == null, "pockets saved");
        back.TotemStacks.Clear();
        back.TotemStacks[EquipSlot.Head] = new TotemStack { Count = 3, Charges = 5 };
        new Game(content, back);
        Check(Totems.Stack(back, P1).Count == 1 && Totems.Stack(back, P1).Charges == 100 && back.TotemStacks.Count == 1, "load fix-up");
        // Failed thefts don't use charges.
        var t = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.99 });
        t.State.Bank.Add("totem_normal", 1);
        t.Equip("totem_normal");
        t.State.Bank.Add("shrimp", 1000);
        t.SetFood("shrimp");
        t.StartSkill("thieving", "npc_farmer", out why);
        t.Tick(20);
        Check(t.State.Stats.Get(Stat.SkillFails("thieving")) > 0 && Totems.Stack(t.State, P1).Charges == 100, "fails don't spend charges");
        // Placeholders off: the slot goes.
        var np = NewGame();
        np.State.Bank.Add("totem_normal", 1);
        np.NormalizeBank();
        np.Equip("totem_normal");
        Check(!np.BankAllSlots().Contains("totem_normal"), "no placeholder when they're off");
        // Infinite dev resources don't dupe: the move is real.
        var inf = NewGame();
        inf.State.Bank.Infinite = true;
        Check(!inf.Equip("totem_normal"), "infinite: can't pocket what you don't have");
        // Offline (one big tick) spends the same as many small ones, across totems in the stack.
        var big = NewGame(); var small = NewGame();
        foreach (var x in new[] { big, small }) { x.State.Bank.Add("totem_willow", 2); x.Equip("totem_willow"); x.StartSkill("mining", "rock_copper", out why); }
        big.Tick(600); // 200 actions: the first willow totem (150) and 50 of the second
        for (int i = 0; i < 600; i++) small.Tick(1);
        Check(Totems.Stack(big.State, P1).Count == 1 && Totems.Stack(big.State, P1).Charges == Totems.Stack(small.State, P1).Charges
              && Math.Abs(big.State.Skill("mining").Xp - small.State.Skill("mining").Xp) < 1e-6, "offline path matches");
    }

    static void PocketMigration()
    {
        // v9 saves had one active totem per kind: they're worn in the free gear pockets, a stack of one.
        var d = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)));
        d["version"] = 9L;
        d.Remove("totemStacks");
        d["equipment"] = new Dictionary<string, object> { { "Pocket", "bronze_sword" } };
        d["totems"] = new Dictionary<string, object> {
            { "Skilling", new Dictionary<string, object> { { "item", "totem_oak" }, { "charges", 7L } } },
            { "Combat", new Dictionary<string, object> { { "item", "bone_totem_oak" }, { "charges", 40L } } } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Equipment[EquipSlot.Pocket2] == "totem_oak" && s.TotemStacks[EquipSlot.Pocket2].Count == 1 && s.TotemStacks[EquipSlot.Pocket2].Charges == 7, "skilling totem in the free pocket");
        Check(s.Bank.Count("bone_totem_oak") == 1 && !s.TotemStacks.ContainsKey(EquipSlot.Pocket), "no pocket left: back to the bank");
    }

    static void CraftingUses()
    {
        // Every item that was sell-only before Crafting is now used by a recipe.
        foreach (var id in new[] { "log_normal", "log_oak", "log_willow", "log_maple", "log_yew", "log_ironwood", "log_elderwood", "feather", "bones", "bird_nest", "sapphire", "gold_ring" })
            Check(content.IsMaterial(id), id + " has a use");
        // Each log makes both totems; better logs make better totems.
        double prev = 0;
        foreach (var w in new[] { "normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood" })
        {
            var f = content.Item("totem_" + w); var b = content.Item("bone_totem_" + w);
            Check(f != null && f.Totem.Kind == TotemKind.Skilling && b != null && b.Totem.Kind == TotemKind.Combat, w + " totems");
            if (f == null) continue;
            Check(f.Totem.XpBonus > prev && f.Totem.XpBonus * f.Totem.Charges > 0, w + " beats the log before");
            prev = f.Totem.XpBonus;
        }
        // Searching nests from the bank (no skill or level) gives feathers and sometimes gems (lucky rng: every chance hits).
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); AllMasters(g);
        g.State.Bank.Add("bird_nest", 3);
        Check(content.Item("bird_nest").Contents != null && g.CanSearchItem("bird_nest") == null, "nests are searched from the bank at level 1");
        foreach (var sk in content.SkillList) foreach (var n in sk.Nodes) Check(n.Inputs.TrueForAll(i => i.ItemId != "bird_nest"), "no skill node uses nests: " + n.Id);
        var got = new List<ItemStack>();
        Check(g.SearchItem("bird_nest", 2, got) == 2 && g.State.Bank.Count("bird_nest") == 1, "two searched, one left");
        Check(g.State.Bank.Count("feather") >= 10 && g.State.Bank.Count("sapphire") == 2 && g.State.Bank.Count("gold_ring") == 2, "feathers and gems");
        Check(got.Count == 3 && got.Find(x => x.ItemId == "sapphire").Count == 2, "what came out, one entry per item");
        Check(g.State.Stats.Get(Stat.ItemSearched("bird_nest")) == 2 && g.State.Skill("crafting").Xp == 0, "counted, no XP");
        Check(g.SearchItem("bird_nest", 99) == 1 && g.SearchItem("bird_nest", 1) == 0 && g.CanSearchItem("bird_nest") != null, "stops when out");
        Check(g.SearchItem("feather", 1) == 0, "only searchable items");
        Check(Completion.Sources(content, "sapphire").Contains("Searching: Bird Nest"), "completion log names the nest");
        string why;
        // Jewellery: crafted, then worn in its own slots alongside a full set.
        var j = NewGame();
        j.State.Skill("crafting").Xp = XpTable.XpForLevel(40);
        j.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        j.State.Bank.Add("bar_iron", 2); j.State.Bank.Add("amethyst", 2); j.State.Bank.Add("sapphire", 2); j.State.Bank.Add("gold_ring", 1);
        Check(j.StartSkill("crafting", "craft_iron_amulet", out why), "craft amulet: " + why);
        j.Tick(4.5);
        Check(j.StartSkill("crafting", "craft_sapphire_ring", out why), "craft ring: " + why);
        j.Tick(5.5);
        j.State.Bank.Add("iron_sword", 1);
        Check(j.EquipBest() == 3, "sword, amulet and ring worn");
        Check(Gear.Worn(j.State, EquipSlot.Amulet) == "iron_amulet" && Gear.Worn(j.State, EquipSlot.Ring) == "sapphire_ring", "own slots");
        var t = Gear.Totals(content, j.State);
        Check(t.Defence == 8 && t.Strength == content.Item("iron_sword").Equip.Strength + 2 + 2, "ring and amulet bonuses add up: " + t.Strength);
    }

    static void GemRules()
    {
        foreach (var g in ContentDb.Gems)
        {
            var gem = content.Item(g.Id);
            Check(gem != null && gem.Category == ItemCategory.Misc && gem.SellValue == g.Value, g.Id + ": a gem item");
            var rock = content.Node("mining", g.Rock);
            Check(rock != null && rock.Outputs.Count == 1 && rock.Outputs[0].ItemId == g.Id && rock.Outputs[0].Chance < 1, g.Id + ": its own rock, now and then");
            var ring = content.Item(g.Id + "_ring");
            Check(ring != null && ring.Equip != null && ring.Equip.Slot == EquipSlot.Ring, g.Id + ": a ring");
            Check(content.Node("crafting", "craft_" + g.Id + "_ring") != null, g.Id + ": Crafting sets the ring");
            // A rock earns about what ore of its level does: no gem rock beats every other rock below its level.
            double gp = 3600 / rock.ActionSeconds * g.Chance * g.Value;
            Check(gp < 25000, g.Id + ": rock earns " + (int)gp + " gp/h");
        }
        for (int i = 1; i < ContentDb.Gems.Length; i++)
            Check(ContentDb.Gems[i].Lvl > ContentDb.Gems[i - 1].Lvl && ContentDb.Gems[i].Value > ContentDb.Gems[i - 1].Value, "gems in order: " + ContentDb.Gems[i].Id);
        // Amulets are set with the gem of their tier.
        Check(content.Node("crafting", "craft_bronze_amulet").Inputs.Exists(x => x.ItemId == "amethyst"), "bronze amulet takes amethyst");
        Check(content.Node("crafting", "craft_starsteel_amulet").Inputs.Exists(x => x.ItemId == "ruby"), "starsteel amulet takes ruby");
    }

    static void FletchingProfit()
    {
        foreach (var n in content.Skill("fletching").Nodes)
        {
            long inputs = 0;
            foreach (var i in n.Inputs) inputs += i.Count * content.Item(i.ItemId).SellValue;
            long output = n.Outputs[0].Min * content.Item(n.Outputs[0].ItemId).SellValue;
            Check(output > inputs, n.Id + ": sells for more than it takes (" + output + " vs " + inputs + ")");
        }
    }

    static void XpRateToLevel()
    {
        var g = NewGame();
        string why;
        Check(g.XpRates.PerHour("woodcutting") == 0 && g.XpRates.SecondsToLevel(g.State.Skill("woodcutting")) < 0, "no rate before any XP");
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        for (int i = 0; i < 1200; i++) g.Tick(0.1);
        double perAction = content.Node("woodcutting", "tree_normal").Xp, secs = g.ActionSeconds(content.Node("woodcutting", "tree_normal"));
        double expect = perAction * 3600 / secs, rate = g.XpRates.PerHour("woodcutting");
        Check(Math.Abs(rate - expect) < expect * 0.02, "steady chopping reads its rate: " + rate + " vs " + expect);
        var ss = g.State.Skill("woodcutting");
        double eta = g.XpRates.SecondsToLevel(ss);
        double want = (XpTable.XpForLevel(ss.Level + 1) - ss.Xp) * 3600 / rate;
        Check(Math.Abs(eta - want) < 1e-6 && eta > 0, "time to next level from the rate: " + eta);
        g.StopAction();
        g.Tick(XpRate.Window + 1);
        Check(g.XpRates.PerHour("woodcutting") == 0, "stopping: the rate fades out");
    }

    static void InscriptionBark()
    {
        // Bark tiers: Birch and Silverbark trees give only their bark; every log tree sometimes drops Basic Bark,
        // which Crafting turns into Inscription Bark. Only those three go into Inscription.
        var birch = content.Node("woodcutting", "tree_birch"); var silver = content.Node("woodcutting", "tree_silverbark");
        Check(birch.Outputs.Count == 1 && birch.Outputs[0].ItemId == "bark_birch" && birch.Outputs[0].Chance >= 1, "birch tree gives only birch bark");
        Check(silver.Outputs.Count == 1 && silver.Outputs[0].ItemId == "bark_silver" && silver.LevelRequired > birch.LevelRequired, "silverbark tree is the high bark tree");
        foreach (var n in content.Skill("woodcutting").Nodes)
        {
            if (!n.Outputs[0].ItemId.StartsWith("log_")) continue;
            bool basic = false;
            foreach (var o in n.Outputs) if (o.ItemId == "bark_basic" && o.Chance == ContentDb.BasicBarkChance) basic = true;
            Check(basic, n.Id + " drops basic bark at the same chance as every tree");
        }
        var craft = content.Node("crafting", "craft_bark_inscription");
        Check(craft != null && craft.Inputs[0].ItemId == "bark_basic" && craft.Outputs[0].ItemId == "bark_inscription" && craft.Xp > 0, "Crafting turns basic bark into inscription bark");
        Check(ContentDb.Barks.Length == 2 && ContentDb.Barks[0].ItemId == "bark_birch" && ContentDb.Barks[1].ItemId == "bark_inscription",
            "basic glyphs take birch or inscription bark");
        int prevYield = 0;
        foreach (var b in ContentDb.Barks)
        {
            Check(content.IsMaterial(b.ItemId) && b.Yield > prevYield, b.ItemId + " is a material and beats the bark before");
            prevYield = b.Yield;
        }
        Check(content.IsMaterial("bark_silver") && silver.LevelRequired == 35, "silverbark tree at Woodcutting 35");

        // Tiers: basic glyphs from bark; every other glyph binds two lower glyphs with 1 Silverbark, 2 of each for 2.
        var basics = new HashSet<string> { "glyph_air", "glyph_water", "glyph_earth", "glyph_fire" };
        var combos = new HashSet<string> { "glyph_dust", "glyph_mud", "glyph_storm", "glyph_smoke", "glyph_steam", "glyph_magma" };
        var made = new HashSet<string>();
        foreach (var n in content.Skill("inscription").Nodes)
        {
            string outId = n.Outputs[0].ItemId;
            if (n.Group == "Staves") continue; // staves: StyleWeapons
            if (basics.Contains(outId))
                Check(n.Materials.Count == ContentDb.Barks.Length && n.Inputs.Count == 1 && n.Inputs[0].ItemId == "bark_birch", n.Id + " takes any bark");
            else
            {
                var lower = combos.Contains(outId) ? basics : combos;
                Check(n.Materials.Count == 0 && n.Inputs.Count == 3 && n.Inputs[0].ItemId == "bark_silver" && n.Outputs[0].Min == 2
                    && lower.Contains(n.Inputs[1].ItemId) && lower.Contains(n.Inputs[2].ItemId) && n.Inputs[1].ItemId != n.Inputs[2].ItemId
                    && made.Contains(n.Inputs[1].ItemId) && made.Contains(n.Inputs[2].ItemId), n.Id + " binds two lower glyphs, unlocked before it");
            }
            made.Add(outId);
        }
        Check(made.Count == 12 && made.IsSupersetOf(combos) && made.Contains("glyph_void") && made.Contains("glyph_soul"), "4 basic, 6 combination, 2 top glyphs");

        // Inscription bark makes 2 Fire Glyphs per action, birch 1; the pick is saved.
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.99 }); AllMasters(g); // no doubles or keeps
        g.State.Skill("inscription").Xp = XpTable.XpForLevel(50);
        g.State.Bank.Add("bark_birch", 1);
        g.State.Bank.Add("bark_inscription", 2);
        var fire = content.Node("inscription", "inscribe_fire");
        string why;
        Check(g.Material(fire).ItemId == "bark_birch" && g.Yield(fire) == 1, "first bark by default");
        Check(!g.SetMaterial("inscription", "inscribe_fire", "bark_basic") && !g.SetMaterial("inscription", "inscribe_fire", "bark_silver")
            && !g.SetMaterial("inscription", "inscribe_steam", "bark_birch"), "only real options (basic bark is crafted first; combinations take silverbark)");
        Check(g.SetMaterial("inscription", "inscribe_fire", "bark_inscription") && g.Yield(fire) == 2, "pick inscription bark");
        Check(g.StartSkill("inscription", "inscribe_fire", out why), "start: " + why);
        g.Tick(fire.ActionSeconds * 2 + 0.01);
        Check(g.State.Bank.Count("glyph_fire") == 4 && g.State.Bank.Count("bark_inscription") == 0 && g.State.Bank.Count("bark_birch") == 1, "2 glyphs per inscription bark");
        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        string pick;
        Check(saved.NodeMaterials.TryGetValue("inscribe_fire", out pick) && pick == "bark_inscription", "the pick is saved");
        g.Tick(fire.ActionSeconds + 0.01);
        Check(g.IsIdle, "stops when the picked bark runs out (birch is left)");
        var t = new DailyTask { Kind = DailyKind.Make, SkillId = "inscription", TargetId = "glyph_fire", Amount = 100 };
        Check(Dailies.MissingMaterials(g, t) == "Inscription Bark", "daily hint names the picked bark: " + Dailies.MissingMaterials(g, t));
        Check(g.SetMaterial("inscription", "inscribe_fire", "bark_birch") && !g.State.NodeMaterials.ContainsKey("inscribe_fire"), "the default needs no save entry");

        // Steam: 1 silverbark + 2 water + 2 fire make 2 steam.
        g.State.Bank.Add("bark_silver", 1); g.State.Bank.Add("glyph_water", 2);
        Check(g.StartSkill("inscription", "inscribe_steam", out why), "bind steam: " + why);
        var steam = content.Node("inscription", "inscribe_steam");
        g.Tick(steam.ActionSeconds + 0.01);
        Check(g.State.Bank.Count("glyph_steam") == 2 && g.State.Bank.Count("glyph_fire") == 2 && g.State.Bank.Count("glyph_water") == 0
            && g.State.Bank.Count("bark_silver") == 0 && g.IsIdle, "2 steam from silverbark, water and fire");

        // v7 saves: Frost glyphs, the Frost recipe and Frost Blast move to Storm.
        var v7 = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)));
        v7["version"] = 7L;
        v7["bank"] = new List<object> { new Dictionary<string, object> { { "id", "glyph_frost" }, { "n", 3L } }, new Dictionary<string, object> { { "id", "glyph_storm" }, { "n", 2L } } };
        v7["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "inscription" }, { "node", "inscribe_frost" } };
        v7["skills"] = new Dictionary<string, object> { { "inscription", new Dictionary<string, object> { { "xp", 100.0 },
            { "mastery", new Dictionary<string, object> { { "inscribe_frost", 50.0 }, { "inscribe_storm", 25.0 } } } } } };
        v7["stats"] = new Dictionary<string, object> { { Stat.ItemGained("glyph_frost"), 3.0 }, { Stat.NodeActions("inscribe_frost"), 4.0 } };
        ((Dictionary<string, object>)v7["combat"])["spell"] = "frost_blast";
        var v8 = SaveSerializer.FromJson(Json.Write(v7));
        Check(v8.Bank.Count("glyph_storm") == 5 && v8.Bank.Count("glyph_frost") == 0, "frost glyphs became storm");
        Check(v8.CurrentAction == null && v8.Skill("inscription").MasteryXp["inscribe_storm"] == 75, "frost action dropped, mastery added to storm");
        Check(v8.Stats.Get(Stat.ItemGained("glyph_storm")) == 3 && v8.Stats.Get(Stat.NodeActions("inscribe_storm")) == 4, "frost stats moved");
        Check(v8.SpellId == "storm_blast", "Frost Blast became Storm Blast");

        // v6 saves: Oak/Yew Bark become Inscription Bark, Elder Bark Silverbark (bank, picks, stats).
        var old = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)));
        old["version"] = 6L;
        old["bank"] = new List<object> {
            new Dictionary<string, object> { { "id", "bark_oak" }, { "n", 3L } }, new Dictionary<string, object> { { "id", "bark_yew" }, { "n", 2L } },
            new Dictionary<string, object> { { "id", "bark_elder" }, { "n", 5L } } };
        old["materials"] = new Dictionary<string, object> { { "inscribe_air", "bark_elder" } };
        old["stats"] = new Dictionary<string, object> { { Stat.ItemGained("bark_oak"), 3.0 }, { Stat.ItemGained("bark_yew"), 4.0 } };
        var up = SaveSerializer.FromJson(Json.Write(old));
        Check(up.Bank.Count("bark_inscription") == 5 && up.Bank.Count("bark_silver") == 5 && up.Bank.Count("bark_oak") == 0, "old bark converted");
        Check(up.NodeMaterials["inscribe_air"] == "bark_silver", "old pick converted");
        Check(up.Stats.Get(Stat.ItemGained("bark_inscription")) == 7, "old stats added up");
    }

    static void CombatStances()
    {
        var g = NewGame(5);
        var st = g.State;
        st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        double baseSpeed = CombatFormulas.AttackSeconds(content, st);
        int baseHit = CombatFormulas.PlayerMaxHit(content, st);
        var m = content.Monster("goblin");
        double baseTaken = CombatFormulas.MonsterHitChance(content, st, m);

        Check(g.SetStance(SkillIds.Melee, "quick") != null, "a ranged stance can't go on melee");
        Check(g.SetStance(SkillIds.Melee, "fast") == null, "pick faster");
        Check(CombatFormulas.AttackSeconds(content, st) < baseSpeed && CombatFormulas.PlayerMaxHit(content, st) < baseHit, "faster: quicker, weaker");
        g.SetStance(SkillIds.Melee, "strong");
        Check(CombatFormulas.AttackSeconds(content, st) > baseSpeed && CombatFormulas.PlayerMaxHit(content, st) > baseHit, "stronger: slower, harder");
        g.SetStance(SkillIds.Melee, "cautious");
        Check(CombatFormulas.MonsterHitChance(content, st, m) < baseTaken, "cautious raises defence");
        int counters = 0, plain = 0, enemy = 0;
        g.CombatHit += h => { if (!h.ByPlayer) enemy++; else if (h.Counter) counters++; else plain++; };
        string why;
        Check(g.StartCombat("goblin", out why), "fight: " + why);
        st.PlayerHp = 1e9; // don't get knocked out mid-test
        g.Tick(60);
        Check(counters > 0 && plain == 0, "cautious only attacks after the enemy: " + counters + " counters, " + plain + " plain");
        Check(counters <= enemy && counters >= enemy - 1, "one counter per enemy attack: " + counters + " / " + enemy);
        Check(st.Stats.Get(Stat.Counters) == counters, "counters counted");
        Check(Math.Abs(CombatFormulas.AttackSecondsVs(content, st, m) - m.AttackSeconds) < 1e-9, "cautious attacks at the enemy's speed");
        g.StopAction();
        st.Bank.Clear(); // the goblin's loot may hold weapons
        g.SetStance(SkillIds.Melee, null);
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - baseSpeed) < 1e-9 && !Stances.Counter(content, st), "clearing goes back to plain attacks");

        // Picking a style wears its best weapon; ranged stances only apply with a bow.
        g.SetStance(SkillIds.Ranged, "sniper");
        Check(Math.Abs(CombatFormulas.MonsterAttackSeconds(content, st, m) - m.AttackSeconds) < 1e-9, "a ranged stance doesn't apply to melee");
        Check(g.UseStyle(SkillIds.Ranged) != null, "no bow, no ranged");
        st.Bank.Add("bow_normal", 1);
        Check(g.UseStyle(SkillIds.Ranged) == null && CombatStyle.Of(content, st) == SkillIds.Ranged, "picking ranged wears the bow");
        Check(CombatFormulas.MonsterAttackSeconds(content, st, m) > m.AttackSeconds, "sniper slows enemies");
        Check(g.UseStyle(SkillIds.Melee) == null && CombatStyle.Of(content, st) == SkillIds.Melee && st.Bank.Count("bow_normal") == 1, "melee with no sword: fists");

        // Saved.
        var loaded = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Stances.Picked(loaded, SkillIds.Ranged) == Stances.Get("sniper") && Stances.Picked(loaded, SkillIds.Melee) == null, "stances round-trip");
    }

    static void CombatStyles()
    {
        var g = NewGame(3);
        string why;
        Check(CombatStyle.Of(content, g.State) == SkillIds.Melee, "bare hands are melee");
        foreach (var id in new[] { "bow_normal", "staff_normal", "bronze_sword" }) g.State.Bank.Add(id, 1);
        g.State.Bank.Add("arrow_wooden", 1000); g.State.Bank.Add("glyph_air", 1000); // Ranged and Magic need ammo
        Check(g.Equip("bow_normal", out why), "wear a bow at Ranged 1: " + why);
        Check(CombatStyle.Of(content, g.State) == SkillIds.Ranged, "a bow is ranged");
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, g.State) - GameRules.RangedAttackSeconds) < 1e-9, "ranged attack speed");
        int swings = 0;
        g.CombatHit += h => { if (h.ByPlayer) { swings++; Check(h.StyleId == CombatStyle.Of(content, g.State), "hit names its style"); } };
        g.StartCombat("chicken", out why);
        g.Tick(300);
        var st = g.State;
        Check(st.Skill(SkillIds.Ranged).Xp > 0 && st.Skill(SkillIds.Hitpoints).Xp > 0, "ranged and hitpoints train");
        Check(st.Skill(SkillIds.Melee).Xp == 0 && st.Skill(SkillIds.Magic).Xp == 0, "the other styles don't");
        Check(st.Stats.Get(Stat.SkillActions(SkillIds.Ranged)) == swings && st.Stats.Get(Stat.SkillActions(SkillIds.Melee)) == 0, "attacks counted for the style");
        Check(Math.Abs(st.Stats.Get(Stat.SkillSeconds(SkillIds.Ranged)) - swings * GameRules.RangedAttackSeconds) < 1e-6, "time trained uses the style's speed");
        // Swap to a staff mid-fight: the fight goes on in Magic.
        double ranged = st.Skill(SkillIds.Ranged).Xp;
        Check(g.Equip("staff_normal"), "wear a staff");
        g.Tick(300);
        Check(st.Skill(SkillIds.Magic).Xp > 0 && st.Skill(SkillIds.Ranged).Xp == ranged && !g.IsIdle, "now magic trains");
        var ca = (CombatAction)g.CurrentAction;
        Check(Math.Abs(ca.AttackSeconds - GameRules.MagicAttackSeconds) < 1e-9 && ca.PlayerSwing01 >= 0 && ca.PlayerSwing01 <= 1, "magic attack speed");
        // A quicker weapon doesn't wait out the slow one's swing.
        g.Equip("bow_normal");
        g.Tick(0.01);
        Check(ca.PlayerSwing01 >= 0 && ca.PlayerSwing01 <= 1, "swing bar stays in range after a swap");
        // Equip best never switches style; with no weapon it picks one.
        Check(g.EquipBest() == 0 && Gear.Worn(st, EquipSlot.Weapon) == "bow_normal", "equip best keeps the bow");
        g.Unequip(EquipSlot.Weapon);
        Check(g.EquipBest() == 1 && Gear.Worn(st, EquipSlot.Weapon) != null, "equip best arms empty hands");
        // Offline uses the same path.
        var off = NewGame(3);
        off.State.Bank.Add("staff_normal", 1);
        off.State.Bank.Add("glyph_air", 1000);
        off.Equip("staff_normal");
        off.StartCombat("chicken", out why);
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(4));
        OfflineProgress.Apply(loaded, 1800);
        Check(loaded.State.Skill(SkillIds.Magic).Xp > 0 && loaded.State.Skill(SkillIds.Melee).Xp == 0, "magic trains offline");

        // Weapons and style armour need their own style.
        var a = NewGame();
        a.State.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(20);
        foreach (var id in new[] { "steel_helmet", "steel_sword", "bow_willow", "staff_willow", "duskite_helmet" }) a.State.Bank.Add(id, 1);
        Check(CombatStyle.BestLevel(a.State) == 20 && CombatStyle.Level(a.State) == 8, "best style 20, combat level 8: " + CombatStyle.Level(a.State));
        Check(!a.Equip("steel_helmet", out why) && why == "Requires Melee level 20", "plate needs Melee: " + why);
        Check(!a.Equip("steel_sword", out why) && why == "Requires Melee level 20", "sword still needs Melee: " + why);
        Check(!a.Equip("staff_willow", out why) && why == "Requires Magic level 20", "staff needs Magic: " + why);
        Check(!a.Equip("duskite_helmet", out why) && why == "Requires Melee level 40", "plate names Melee: " + why);
        Check(a.Equip("bow_willow", out why), "bow with Ranged 20");
        // Monsters roll against your combat level, whatever you hold.
        var m = content.Monster("skeleton");
        double taken = CombatFormulas.MonsterHitChance(content, a.State, m);
        a.Unequip(EquipSlot.Weapon);
        Check(Math.Abs(CombatFormulas.MonsterHitChance(content, a.State, m) - taken) < 1e-12, "evasion doesn't depend on the weapon");

        // The three styles deal about the same per second with the level 60 weapon of each.
        double melee = 0;
        foreach (var w in new[] { "starsteel_sword", "bow_yew", "staff_yew" })
        {
            var d = NewGame();
            foreach (var id in CombatStyle.Skills) d.State.Skill(id).Xp = XpTable.XpForLevel(60);
            d.State.Bank.Add(w, 1);
            Check(d.Equip(w, out why), "wear " + w + ": " + why);
            double dps = CombatFormulas.AverageHit(content, d.State) / CombatFormulas.AttackSeconds(content, d.State);
            if (melee == 0) melee = dps;
            Check(Math.Abs(dps / melee - 1) < 0.15, w + " damage per second near melee's: " + dps + " vs " + melee);
        }
        // Ranged is the accurate one, magic the hard hitter.
        Check(content.Item("bow_yew").Equip.Accuracy > content.Item("starsteel_sword").Equip.Accuracy
            && content.Item("staff_yew").Equip.Strength > content.Item("starsteel_sword").Equip.Strength, "bows are accurate, staves hit hard");
    }

    static void GlyphSpells()
    {
        Check(content.SpellList.Count == 12 && content.SpellList[0].Id == "air_bolt" && content.SpellList[0].Level == 1, "12 spells from Air Bolt");
        foreach (var it in content.ItemList) if (it.Id.StartsWith("glyph_")) Check(content.IsMaterial(it.Id), it.Id + " is used by a spell");

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 }); // every attack hits for max
        g.DevOpenAllAreas();
        var st = g.State;
        var chicken = content.Monster("chicken");
        Check(g.SetSpell("water_bolt") != null && g.SetSpell("nope") != null, "can't pick a spell above your level");
        Check(g.SetSpell("air_bolt") == null && st.SpellId == "air_bolt", "pick Air Bolt");
        st.Bank.Add("glyph_air", 2);
        // No staff: not the Magic style, so the spell does nothing.
        Check(Spells.Casting(content, st) == null, "no staff, no spell");

        st.Bank.Add("staff_normal", 1);
        Check(g.Equip("staff_normal") && CombatStyle.Of(content, st) == SkillIds.Magic, "a staff makes you a mage");
        Check(Spells.Casting(content, st) != null, "staff + glyphs: casting");
        int withSpell = CombatFormulas.PlayerMaxHit(content, st);
        double aimSpell = CombatFormulas.PlayerHitChance(content, st, chicken);
        g.SetSpell(null);
        int plain = CombatFormulas.PlayerMaxHit(content, st);
        double aimPlain = CombatFormulas.PlayerHitChance(content, st, chicken);
        Check(withSpell > plain && aimSpell > aimPlain, "Air Bolt hits harder and truer");

        // Two casts' worth of glyphs: two attacks use them, then the fight stops and says why.
        g.SetSpell("air_bolt");
        string why, stopped = null;
        g.ActionChanged += r => { if (r != null) stopped = r; };
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        g.Tick(20);
        Check(st.Bank.Count("glyph_air") == 0 && st.Stats.Get(Stat.SpellsCast) == 2, "each attack used a glyph: " + st.Stats.Get(Stat.SpellsCast));
        Check(g.IsIdle && st.Stats.Get(Stat.Hits) + st.Stats.Get(Stat.Misses) == 2, "no glyphs, no attack: the fight stopped");
        Check(stopped != null && stopped.StartsWith("Out of glyphs for Air Bolt"), "and said why: " + stopped);
        Check(!g.StartCombat("chicken", out why) && why.StartsWith("Out of glyphs"), "can't start a Magic fight without glyphs: " + why);

        // No spell picked: starting picks the best one the bank has glyphs for.
        g.SetSpell(null);
        Check(!g.StartCombat("chicken", out why) && why.StartsWith("Magic needs a spell"), "no glyphs at all: " + why);
        st.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(8);
        st.Bank.Add("glyph_air", 5); st.Bank.Add("glyph_water", 5);
        Check(g.StartCombat("chicken", out why) && st.SpellId == "water_bolt", "picked Water Bolt by itself: " + why + " " + st.SpellId);
        g.StopAction();
        // Melee needs nothing.
        st.Bank.Add("bronze_sword", 1);
        Check(g.Equip("bronze_sword") && Ammo.Problem(content, st) == null, "melee needs no ammo");
        g.Equip("staff_normal");
        g.SetSpell("air_bolt");

        // Saved; an edited save with a spell above your level casts nothing.
        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(saved.SpellId == "air_bolt", "spell saved");
        saved.SpellId = "soul_surge";
        saved.Bank.Add("glyph_fire", 10); saved.Bank.Add("glyph_soul", 10);
        Check(Spells.Picked(content, saved) == null && Spells.Casting(content, saved) == null, "a spell above your level does nothing");
        // Wiki: Magic lists the spells; a glyph says which spells use it.
        var w = new Wiki(content);
        bool spells = false;
        foreach (var sec in w.Page(w.Find(WikiKind.Skill, SkillIds.Magic), g).Sections) if (sec.Title.StartsWith("Spells")) spells = sec.Lines.Count == 12;
        Check(spells, "Magic wiki lists 12 spells");
    }

    static void BowArrows()
    {
        Check(content.ArrowList.Count == 8 && content.ArrowList[0].Id == "arrow_wooden" && content.ArrowList[0].Arrow.Level == 1, "8 arrows from Wooden");
        foreach (var a in content.ArrowList)
        {
            Check(content.IsMaterial(a.Id), a.Id + " counts as a material (Sell all keeps it)");
            var r = content.Node("fletching", "fletch_" + a.Id);
            Check(r != null && r.Outputs[0].Min >= 5, a.Id + ": made in Fletching, several per action");
            long inputs = 0;
            foreach (var i in r.Inputs) inputs += i.Count * content.Item(i.ItemId).SellValue;
            Check(a.SellValue * r.Outputs[0].Max <= inputs * 3, a.Id + ": selling arrows doesn't print coins");
        }

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 }); // every attack hits for max
        g.DevOpenAllAreas();
        var st = g.State;
        string why, stopped = null;
        g.ActionChanged += r => { if (r != null) stopped = r; };
        st.Bank.Add("bow_normal", 1);
        Check(g.Equip("bow_normal") && CombatStyle.Of(content, st) == SkillIds.Ranged, "a bow makes you an archer");
        bool started = g.StartCombat("chicken", out why);
        Check(Arrows.Firing(content, st) == null && !started && why.StartsWith("Out of arrows"), "no arrows, no fight: " + why);

        // The best arrow your level allows is fired; it hits harder and truer.
        st.Bank.Add("arrow_wooden", 2);
        st.Bank.Add("arrow_iron", 5);
        Check(Arrows.Firing(content, st).Id == "arrow_wooden", "iron arrows need Ranged 10");
        var chicken = content.Monster("chicken");
        int withArrow = CombatFormulas.PlayerMaxHit(content, st);
        double aimArrow = CombatFormulas.PlayerHitChance(content, st, chicken);
        st.Bank.TryRemove("arrow_wooden", 2);
        Check(CombatFormulas.PlayerMaxHit(content, st) < withArrow && CombatFormulas.PlayerHitChance(content, st, chicken) < aimArrow, "an arrow hits harder and truer");
        st.Bank.Add("arrow_wooden", 2);

        // Two arrows: two shots, then the fight stops and says why.
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        g.Tick(20);
        Check(st.Bank.Count("arrow_wooden") == 0 && st.Stats.Get(Stat.ArrowsFired) == 2, "each shot used an arrow: " + st.Stats.Get(Stat.ArrowsFired));
        Check(g.IsIdle && stopped != null && stopped.StartsWith("Out of arrows"), "out of arrows: stopped and said why: " + stopped);
        Check(st.Bank.Count("arrow_iron") == 5, "arrows above your level are kept");
        st.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(10);
        Check(Arrows.Firing(content, st).Id == "arrow_iron", "Ranged 10 fires iron");
        // A staff doesn't use arrows.
        st.Bank.Add("staff_normal", 1);
        g.Equip("staff_normal");
        Check(Arrows.Firing(content, st) == null, "arrows only for bows");

        // Offline uses the same path: the fight ends when the arrows do.
        var off = NewGame(3);
        off.DevOpenAllAreas();
        off.State.Bank.Add("bow_normal", 1);
        off.Equip("bow_normal");
        off.State.Bank.Add("arrow_wooden", 50);
        off.StartCombat("chicken", out why);
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(4));
        OfflineProgress.Apply(loaded, 3600);
        Check(loaded.State.Bank.Count("arrow_wooden") == 0 && loaded.State.Stats.Get(Stat.ArrowsFired) == 50 && loaded.IsIdle, "offline fired all 50 and stopped");

        // Fletching wooden arrows from logs and feathers at level 1 trains Fletching.
        var h = NewGame(5);
        h.State.Bank.Add("log_normal", 1); h.State.Bank.Add("feather", 1);
        Check(h.StartSkill("fletching", "fletch_arrow_wooden", out why), "fletch wooden arrows: " + why);
        h.Tick(h.ActionSeconds(content.Node("fletching", "fletch_arrow_wooden")) + 0.01);
        Check(h.State.Bank.Count("arrow_wooden") >= 5 && h.State.Skill("fletching").Xp > 0, "made " + h.State.Bank.Count("arrow_wooden"));
        Check(content.Skill("fletching").Kind == SkillKind.Processing && content.Item("fletchers_bench") != null
            && content.IsRankWorkplace("fletchers_bench"), "Fletching is a trade: its practitioners claim a Fletcher's Bench");

        // v10 saves: bows and arrows were Crafting's. Action, queue, mastery and node stats follow them to Fletching.
        var old = NewGame(6);
        old.State.Skill("crafting").MasteryXp["craft_bowstring"] = 50;
        var json = SaveSerializer.ToJson(old.State)
            .Replace("\"craft_bowstring\"", "\"craft_arrow_iron\"");
        var v10 = Json.ParseObject(json);
        v10["version"] = 10L;
        v10["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_arrow_bronze" }, { "timer", 1.0 } };
        v10["queue"] = new List<object> { new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_arrow_steel" }, { "limit", "UntilStops" }, { "minutes", 60L } } };
        var stats = Json.GetObject(v10, "stats");
        stats["node.actions.craft_arrow_iron"] = 7L;
        stats["node.actions.craft_bow_oak"] = 3L;
        stats["node.actions.craft_bone_totem_oak"] = 2L;
        var moved = SaveSerializer.FromJson(Json.Write(v10, false, null));
        Check(moved.CurrentAction != null && moved.CurrentAction.SkillId == "fletching" && moved.CurrentAction.NodeId == "fletch_arrow_bronze", "action moved to Fletching");
        Check(moved.Queue.Count == 1 && moved.Queue[0].SkillId == "fletching" && moved.Queue[0].NodeId == "fletch_arrow_steel", "queue step moved");
        Check(moved.Skill("fletching").MasteryXp.ContainsKey("fletch_arrow_iron") && !moved.Skill("crafting").MasteryXp.ContainsKey("craft_arrow_iron"), "mastery moved");
        Check(moved.Stats.Get(Stat.NodeActions("fletch_arrow_iron")) == 7 && moved.Stats.Get(Stat.NodeActions("fletch_bow_oak")) == 3, "node stats moved (arrows and bows)");
        Check(moved.Stats.Get(Stat.NodeActions("craft_bone_totem_oak")) == 2, "Crafting's own recipes stay");

        // Wiki: Ranged lists the arrows; an arrow's page says what it does.
        var w = new Wiki(content);
        bool listed = false;
        foreach (var sec in w.Page(w.Find(WikiKind.Skill, SkillIds.Ranged), g).Sections) if (sec.Title.StartsWith("Arrows")) listed = sec.Lines.Count == 8;
        Check(listed, "Ranged wiki lists 8 arrows");
    }

    static void ForagingFlax()
    {
        var sk = content.Skill("foraging");
        Check(sk != null && sk.Kind == SkillKind.Gathering && content.Pet("pet_foraging") != null, "Foraging is a gathering skill with a pet");
        var patch = content.Node("foraging", "flax_patch");
        Check(patch != null && patch.LevelRequired == 1 && patch.Outputs[0].ItemId == "flax", "flax at Foraging 1");
        var spin = content.Node("crafting", "craft_bowstring");
        Check(spin != null && spin.LevelRequired == 1 && spin.Inputs.Count == 1 && spin.Inputs[0].ItemId == "flax"
            && spin.Outputs[0].ItemId == "bowstring", "Crafting 1 spins flax into a bowstring");
        Check(content.IsMaterial("flax") && content.IsMaterial("bowstring"), "flax and bowstrings are materials");
        foreach (var n in content.Skill("crafting").Nodes)
        {
            var it = content.Item(n.Outputs[0].ItemId);
            bool bow = it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == SkillIds.Ranged;
            Check(n.Inputs.Exists(i => i.ItemId == "bowstring") == bow, n.Id + (bow ? " needs" : " doesn't need") + " a bowstring");
        }
        // Plants all the way to 99, each later one giving more XP per hour; the late foods heal more and more.
        var plants = content.Skill("foraging").Nodes.FindAll(n => n.RequiresQuest == null); // quest rewards sit outside the ladder
        Check(plants[plants.Count - 1].LevelRequired == 99, "a level 99 plant");
        for (int i = 1; i < plants.Count; i++)
            Check(plants[i].LevelRequired > plants[i - 1].LevelRequired && plants[i].Xp / plants[i].ActionSeconds > plants[i - 1].Xp / plants[i - 1].ActionSeconds,
                plants[i].Id + " comes later and trains faster than " + plants[i - 1].Id);
        int prevHeal = 0;
        foreach (var id in new[] { "wild_berries", "mushroom", "sunfruit", "glowcap", "starbloom" })
        {
            Check(content.Item(id).Heal > prevHeal, id + " heals more than the food before");
            prevHeal = content.Item(id).Heal;
        }
        foreach (var id in new[] { "wild_berries", "mushroom", "sunfruit", "glowcap", "starbloom" })
            Check(content.Item(id).Category == ItemCategory.Food && content.Item(id).Heal > 0, id + " is food");

        // Forage flax, spin it, string a bow: the whole chain, through Game.Tick.
        var g = NewGame(3);
        g.State.Skill("foraging").MasteryXp["flax_patch"] = XpTable.XpForLevel(GameRules.ForageCleanMastery); // clean picks only
        string why;
        Check(g.StartSkill("foraging", "flax_patch", out why), "forage flax: " + why);
        g.Tick(g.ActionSeconds(patch) * 2 + 0.01);
        long flax = g.State.Bank.Count("flax"); // 2, or more if a pick was doubled
        Check(flax >= 2 && g.State.Skill("foraging").Xp > 0, "two flax and foraging xp");
        Check(g.StartSkill("crafting", "craft_bowstring", out why), "spin: " + why);
        g.Tick(g.ActionSeconds(spin) + 0.01);
        Check(g.State.Bank.Count("bowstring") >= 1 && g.State.Bank.Count("flax") < flax, "flax spun into a bowstring");
        g.StopAction();
        g.State.Bank.Add("unstrung_crude_bow", 1);
        Check(g.StartSkill("fletching", "fletch_crude_bow", out why), "string a crude bow: " + why);
        g.Tick(g.ActionSeconds(content.Node("fletching", "fletch_crude_bow")) + 0.01);
        Check(g.State.Bank.Count("crude_bow") == 1, "crude bow made");
        // No bowstring, no bow.
        var h = NewGame(4);
        h.State.Bank.Add("unstrung_crude_bow", 1);
        Check(!h.StartSkill("fletching", "fletch_crude_bow", out why), "no bow without a bowstring");
    }

    static void StyleArmour()
    {
        // Every piece of head/body/legs gear made by a skill is tied to one style; the three kinds match in bonuses.
        foreach (var set in new[] { new { S = SkillIds.Melee, Ids = new[] { "steel_helmet", "steel_platebody", "steel_platelegs" } },
            new { S = SkillIds.Ranged, Ids = new[] { "hardleather_coif", "hardleather_body", "hardleather_chaps" } },
            new { S = SkillIds.Magic, Ids = new[] { "adept_hat", "adept_robe_top", "adept_robe_bottom" } } })
            for (int i = 0; i < 3; i++)
            {
                var e = content.Item(set.Ids[i]).Equip;
                var plate = content.Item(new[] { "steel_helmet", "steel_platebody", "steel_platelegs" }[i]).Equip;
                Check(e.SkillId == set.S && Gear.ArmourStyle(e) == set.S, set.Ids[i] + " is " + set.S + " armour");
                Check(e.Accuracy == plate.Accuracy && e.Strength == plate.Strength, set.Ids[i] + " has the same bonuses as plate");
                Check(set.S == SkillIds.Melee || e.Defence < plate.Defence, set.Ids[i] + " has less defence than plate");
            }
        Check(content.Item("hardleather_body").Equip.Defence > content.Item("adept_robe_top").Equip.Defence, "robes the least defence");
        Check(Gear.ArmourStyle(content.Item("steel_shield").Equip) == null, "shields are any style");

        // Bonuses only count with the armour's style; defence always.
        var g = NewGame();
        foreach (var sk in CombatStyle.Skills) g.State.Skill(sk).Xp = XpTable.XpForLevel(20);
        g.State.Bank.Add("hardleather_body", 1);
        g.State.Bank.Add("bow_oak", 1);
        g.State.Bank.Add("bronze_sword", 1);
        Check(g.Equip("hardleather_body"), "wear leather");
        var body = content.Item("hardleather_body").Equip;
        var melee = Gear.Totals(content, g.State);
        Check(CombatStyle.Of(content, g.State) == SkillIds.Melee && melee.Accuracy == 0 && melee.Strength == 0 && melee.Defence == body.Defence, "punching: leather only defends");
        int punch = CombatFormulas.PlayerMaxHit(content, g.State);
        Check(g.Equip("bow_oak"), "wear a bow");
        var ranged = Gear.Totals(content, g.State);
        var bow = content.Item("bow_oak").Equip;
        Check(ranged.Accuracy == bow.Accuracy + body.Accuracy && ranged.Strength == bow.Strength + body.Strength && ranged.Defence == body.Defence, "with a bow, leather adds accuracy and max hit");
        Check(Gear.Totals(content, g.State, SkillIds.Magic).Strength == bow.Strength, "totals for another style leave it out");
        Check(Gear.Describe(content, body).Contains("only with Ranged"), "the hover says which style");
        Check(punch > 0, "max hit with fists");

        // Equip best picks armour for the style you fight with.
        var b = NewGame();
        foreach (var sk in CombatStyle.Skills) b.State.Skill(sk).Xp = XpTable.XpForLevel(20);
        foreach (var id in new[] { "steel_platebody", "hardleather_body", "adept_robe_top" }) b.State.Bank.Add(id, 1);
        b.State.Bank.Add("bow_oak", 1);
        b.Equip("bow_oak");
        b.EquipBest();
        Check(Gear.Worn(b.State, EquipSlot.Body) == "hardleather_body", "archers get leather: " + Gear.Worn(b.State, EquipSlot.Body));
        b.State.Bank.Add("staff_oak", 1);
        b.State.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(30);
        b.Equip("staff_oak");
        b.EquipBest();
        Check(Gear.Worn(b.State, EquipSlot.Body) == "adept_robe_top", "mages get robes: " + Gear.Worn(b.State, EquipSlot.Body));
        b.Unequip(EquipSlot.Weapon); // (Equip best would now pick a weapon first; ask for the body alone)
        Check(b.BestFor(EquipSlot.Body).Id == "steel_platebody", "fighters get plate: " + b.BestFor(EquipSlot.Body).Id);

        // Style armour needs its own style's level.
        var w = NewGame();
        w.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(20);
        Check(Gear.CanWear(content, w.State, "hardleather_body") != null && Gear.CanWear(content, w.State, "adept_robe_top") != null, "Melee doesn't wear leather or robes");
        w.State.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(20);
        w.State.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(20);
        Check(Gear.CanWear(content, w.State, "hardleather_body") == null && Gear.CanWear(content, w.State, "adept_robe_top") == null, "their own style wears them");
        Check(Gear.CanWear(content, w.State, "trollhide_body") != null, "but the tier's level is needed");

        // Where it comes from: hides from monsters + thread from flax; cloth from Foraging's cotton + glyphs.
        foreach (var hide in new[] { new { H = "hide_leather", M = "goblin" }, new { H = "hide_hard", M = "skeleton" }, new { H = "hide_troll", M = "troll" },
            new { H = "hide_wyvern", M = "wyvern" }, new { H = "hide_drake", M = "elder_drake" } })
            Check(content.Monster(hide.M).Drops.Exists(d => d.ItemId == hide.H), hide.M + " drops " + hide.H);
        var thread = content.Node("crafting", "craft_thread");
        Check(thread.Inputs[0].ItemId == "flax" && thread.LevelRequired == 1, "thread from flax at Crafting 1");
        var coif = content.Node("crafting", "craft_leather_coif");
        Check(coif.Inputs.Exists(i => i.ItemId == "hide_leather") && coif.Inputs.Exists(i => i.ItemId == "thread"), "leather from hide and thread");
        var cotton = content.Node("foraging", "cotton_bush");
        Check(cotton != null && cotton.Outputs[0].ItemId == "cotton" && cotton.Forage != null, "cotton is foraged");
        var cloth = content.Node("crafting", "craft_cloth");
        Check(cloth.Inputs[0].ItemId == "cotton" && cloth.Outputs[0].ItemId == "cloth", "cloth woven from cotton");
        var hat = content.Node("crafting", "craft_void_hat");
        Check(hat.Inputs.Exists(i => i.ItemId == "cloth") && hat.Inputs.Exists(i => i.ItemId == "glyph_void"), "void robes need void glyphs");
        foreach (var n in content.Skill("crafting").Nodes)
        {
            var e = content.Item(n.Outputs[0].ItemId).Equip;
            if (Gear.ArmourStyle(e) == null) continue;
            Check(n.LevelRequired >= e.Level, n.Id + " is crafted at or after the level it is worn");
        }
    }

    static void ForagingJunk()
    {
        foreach (var n in content.Skill("foraging").Nodes)
            Check(n.Forage != null && n.Forage.JunkItemId == "weeds" && n.Forage.JunkChance > 0 && n.Forage.JunkChance < 1, n.Id + " can give junk");
        var weeds = content.Item("weeds");
        Check(weeds != null && weeds.SellValue > 0 && weeds.SellValue < content.Item("flax").SellValue, "weeds sell for a little");
        Check(Completion.Sources(content, "weeds").Count == content.Skill("foraging").Nodes.Count, "every plant is a source of weeds");

        // Chance: full at mastery 1, falling evenly, none from the clean mastery on.
        var patch = content.Node("foraging", "flax_patch");
        var f = patch.Forage;
        int clean = GameRules.ForageCleanMastery;
        Check(f.Junk(1) == f.JunkChance && f.Clean(1) == 1 - f.JunkChance, "base chance at mastery 1");
        Check(f.Junk(20) < f.Junk(10), "shrinks with mastery");
        Check(Math.Abs(f.Junk(25) - f.JunkChance * (1 - 24.0 / (clean - 1))) < 1e-9, "falls evenly");
        Check(f.Junk(clean) == 0 && f.Clean(99) == 1, "none from mastery " + clean);
        Check(Mastery.Tree(patch).Exists(st => st.Level == clean && st.Lines.Contains("No more junk: every pick succeeds")), "mastery tree says so");

        // The loot list shows the success chance on the plant and names the junk with its chance.
        var loot1 = ForageDef.Loot(patch, 1);
        Check(loot1.Count == 2 && loot1[0].ItemId == "flax" && Math.Abs(loot1[0].Chance - (1 - f.JunkChance)) < 1e-9
            && loot1[1].ItemId == "weeds" && Math.Abs(loot1[1].Chance - f.JunkChance) < 1e-9, "mastery 1: flax " + loot1[0].Chance + ", weeds " + loot1[1].Chance);
        var loot25 = ForageDef.Loot(patch, 25);
        Check(loot25[0].Chance > loot1[0].Chance && Math.Abs(loot25[0].Chance + loot25[1].Chance - 1) < 1e-9, "evolves with mastery, adds up to 100%");
        var mastered = ForageDef.Loot(patch, clean);
        Check(mastered[0].Chance == 1 && mastered[1].Chance == 0, "mastered: flax 100%, weeds 0%");
        var hedge = ForageDef.Loot(content.Node("foraging", "nesting_hedge"), 1);
        Check(hedge.Count == 3 && Math.Abs(hedge[1].Chance - 0.01 * content.Node("foraging", "nesting_hedge").Forage.Clean(1)) < 1e-9, "extra drops scale with success too");
        Check(ForageDef.Loot(content.Node("woodcutting", "tree_normal"), 1).Count == content.Node("woodcutting", "tree_normal").Outputs.Count, "other nodes: outputs as they are");

        // Every pick gives something: junk below the chance, the plant above it. XP and mastery every time.
        var rng = new FixedRng();
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        string why;
        var seen = new List<ActionCompletedInfo>();
        g.ActionCompleted += seen.Add;
        Check(g.StartSkill("foraging", patch.Id, out why), "start: " + why);
        foreach (var u in new[] { f.JunkChance / 2, 0.9 })
        {
            rng.Value = u;
            g.Tick(g.ActionSeconds(patch) + 1e-6);
        }
        var bank = g.State.Bank;
        Check(seen.Count == 2 && seen[0].Junk && seen[0].Gained.Count == 1 && !seen[1].Junk && seen[1].Gained.Count == 1, "junk, then the plant: always an item");
        Check(bank.Count("flax") == 1 && bank.Count("weeds") == 1, "one flax, one weeds: " + bank.Count("flax") + "/" + bank.Count("weeds"));
        Check(g.State.Skill("foraging").Xp == 2 * patch.Xp && g.State.Skill("foraging").GetMasteryXp(patch.Id) == 2 * patch.MasteryXpPerAction, "XP and mastery every pick");
        var stats = g.State.Stats;
        Check(stats.Get(Stat.SkillJunk("foraging")) == 1 && stats.Get(Stat.SkillFails("foraging")) == 0 && stats.Get(Stat.SkillActions("foraging")) == 2, "counted");

        // Mastered: the same low roll gives the plant.
        g.State.Skill("foraging").MasteryXp[patch.Id] = XpTable.XpForLevel(clean);
        rng.Value = 0.0001;
        g.Tick(g.ActionSeconds(patch) + 1e-6);
        Check(bank.Count("flax") >= 2 && bank.Count("weeds") == 1, "mastered: no junk");

        // Over many picks at mastery 1 the junk rate comes out near the chance, and no pick is empty.
        var h = NewGame(9);
        h.StartSkill("foraging", patch.Id, out why);
        int picks = 4000;
        for (int i = 0; i < picks; i++)
        {
            h.State.Skill("foraging").MasteryXp[patch.Id] = 0;
            h.Tick(h.ActionSeconds(patch));
        }
        long got = h.State.Bank.Count("weeds") + h.State.Bank.Count("flax");
        double junk = h.State.Bank.Count("weeds") / (double)picks;
        Check(Math.Abs(junk - f.JunkChance) < 0.03, "junk rate " + junk);
        Check(got >= picks, "every pick gave an item: " + got + " from " + picks);
        // The wiki shows the chances at your mastery, junk named.
        var wiki = new Wiki(content);
        var page = wiki.Page(wiki.Find(WikiKind.Node, patch.Id), new Game(content, GameState.CreateNew("q", "T", T0)));
        var gives = page.Sections.Find(sec => sec.Title == "Gives");
        Check(page.Sections.Exists(sec => sec.Title == "Picking") && gives != null && gives.Lines.Exists(l => l.Label == "1 × Weeds")
            && gives.Lines.Exists(l => l.Label == "1 × Flax" && l.Value == Format.Percent(1 - f.JunkChance)), "wiki: Gives lists flax at its success chance and the weeds");
    }

    static void StyleWeapons()
    {
        foreach (var kind in new[] { "bow_", "staff_" })
        {
            string style = kind == "bow_" ? SkillIds.Ranged : SkillIds.Magic;
            int prev = 0, prevLevel = 0;
            foreach (var w in new[] { "normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood" })
            {
                var it = content.Item(kind + w);
                bool bow = kind == "bow_";
                // A bow is carved unstrung from logs (Crafting), then strung (Fletching); a staff is carved blank, then inscribed.
                var recipe = content.Node("crafting", "craft_" + (bow ? "unstrung_" : "blank_") + kind + w);
                Check(it != null && it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == style, kind + w + " is a " + style + " weapon");
                Check(recipe != null && recipe.Inputs[0].ItemId == "log_" + w, kind + w + " is crafted from its logs");
                var strung = content.Node("fletching", "fletch_" + kind + w);
                Check(bow ? strung != null && strung.Inputs.Exists(i => i.ItemId == "bowstring") : strung == null, kind + w + ": bows are strung with a bowstring, staves aren't");
                var inscribe = content.Node("inscription", "inscribe_" + kind + w);
                Check(bow ? inscribe == null : inscribe != null && inscribe.Group == "Staves" && inscribe.Inputs[0].ItemId == "blank_" + kind + w
                    && inscribe.Inputs.Count == 2 && inscribe.Inputs[1].ItemId.StartsWith("glyph_"), kind + w + ": staves are inscribed with glyphs, bows aren't");
                if (!bow && inscribe != null)
                {
                    // The glyph unlocks before the staff that needs it, and inscribing adds value.
                    var glyphNode = content.Node("inscription", "inscribe_" + inscribe.Inputs[1].ItemId.Substring("glyph_".Length));
                    Check(glyphNode != null && glyphNode.LevelRequired <= inscribe.LevelRequired, kind + w + ": its glyph comes first");
                    Check(content.Item("blank_" + kind + w).SellValue < it.SellValue, kind + w + ": inscribing adds value");
                }
                if (it == null) continue;
                Check(Gear.Score(it.Equip) > prev && it.Equip.Level > prevLevel, kind + w + " beats the wood before");
                prev = Gear.Score(it.Equip);
                prevLevel = it.Equip.Level;
            }
            Check(content.Item(kind + "normal").Equip.Level == 1, "the first " + kind + " needs level 1");
        }
        // Craft one and fight with it.
        var g = NewGame(2);
        g.State.Skill("fletching").Xp = XpTable.XpForLevel(10);
        g.State.Bank.Add("unstrung_bow_normal", 1); g.State.Bank.Add("bowstring", 1);
        string why;
        Check(g.StartSkill("fletching", "fletch_bow_normal", out why), "fletch a bow: " + why);
        g.Tick(4.5);
        Check(g.State.Bank.Count("bow_normal") >= 1 && g.Equip("bow_normal"), "made and worn");
        // Carve a blank staff (Crafting), inscribe it with Air glyphs (Inscription), wear it.
        var sg = NewGame(3);
        sg.State.Skill("crafting").Xp = XpTable.XpForLevel(9);
        sg.State.Skill("inscription").Xp = XpTable.XpForLevel(5);
        sg.State.Bank.Add("log_normal", 8); sg.State.Bank.Add("bones", 5); sg.State.Bank.Add("glyph_air", 10);
        Check(sg.StartSkill("crafting", "craft_blank_staff_normal", out why), "carve a blank staff: " + why);
        sg.Tick(sg.ActionSeconds(content.Node("crafting", "craft_blank_staff_normal")) + 0.01);
        sg.StopAction();
        Check(sg.StartSkill("inscription", "inscribe_staff_normal", out why), "inscribe the staff: " + why);
        sg.Tick(sg.ActionSeconds(content.Node("inscription", "inscribe_staff_normal")) + 0.01);
        sg.StopAction();
        Check(sg.State.Bank.Count("staff_normal") == 1 && sg.State.Bank.Count("glyph_air") == 0 && sg.State.Bank.Count("blank_staff_normal") == 0
            && sg.Equip("staff_normal"), "inscribed and worn");

        // v12 saves: craft_staff_X becomes craft_blank_staff_X (action, queue, mastery, node stats).
        var oldSave = NewGame(4);
        oldSave.State.Skill("crafting").MasteryXp["craft_bowstring"] = 40;
        var v12 = Json.ParseObject(SaveSerializer.ToJson(oldSave.State).Replace("\"craft_bowstring\"", "\"craft_staff_oak\""));
        v12["version"] = 12L;
        v12["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_staff_willow" }, { "timer", 1.0 } };
        v12["queue"] = new List<object> { new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_staff_yew" }, { "limit", "UntilStops" }, { "minutes", 60L } } };
        var st12 = Json.GetObject(v12, "stats");
        st12["node.actions.craft_staff_oak"] = 4L;
        st12["node.actions.craft_crude_staff"] = 2L;
        var up = SaveSerializer.FromJson(Json.Write(v12, false, null));
        Check(up.CurrentAction != null && up.CurrentAction.SkillId == "crafting" && up.CurrentAction.NodeId == "craft_blank_staff_willow", "v12 action carves the blank");
        Check(up.Queue.Count == 1 && up.Queue[0].NodeId == "craft_blank_staff_yew", "v12 queue step carves the blank");
        Check(up.Skill("crafting").MasteryXp.ContainsKey("craft_blank_staff_oak") && !up.Skill("crafting").MasteryXp.ContainsKey("craft_staff_oak"), "v12 mastery moved");
        Check(up.Stats.Get(Stat.NodeActions("craft_blank_staff_oak")) == 4 && up.Stats.Get(Stat.NodeActions("craft_crude_staff")) == 2, "v12 node stats moved, crude staff kept");
        // New skills came with pets, achievements and a wiki page listing the tree.
        foreach (var id in new[] { SkillIds.Ranged, SkillIds.Magic })
        {
            Check(content.PetForSkill(id) != null && content.Achievement("lvl_" + id + "_99") != null, id + " has a pet and achievements");
            var page = new Wiki(content).Page(new Wiki(content).Find(WikiKind.Skill, id), g);
            bool tree = false, weapons = false;
            foreach (var sec in page.Sections) { if (sec.Title.StartsWith("Skill tree")) tree = sec.Lines.Count == 9; if (sec.Title == "Weapons") weapons = sec.Lines.Count == 8; } // crude + one per wood
            Check(tree && weapons, id + " wiki page lists its weapons and skill tree");
        }
        Check(Totems.KindFor(content, SkillIds.Magic) == TotemKind.Combat, "bone totems boost the new styles");
    }

    static void SkillTreeRules()
    {
        Check(Talents.PointsEarned(1) == 0 && Talents.PointsEarned(3) == 1 && Talents.PointsEarned(99) == 33, "a point every 3 levels");
        Check(Talents.NextPointLevel(1) == 3 && Talents.NextPointLevel(3) == 6 && Talents.NextPointLevel(99) == 0, "next point level");
        foreach (var id in CombatStyle.Skills)
        {
            var tree = content.TalentsFor(id);
            int ranks = 0;
            foreach (var t in tree) ranks += t.MaxRank;
            Check(tree.Count == 9 && ranks > Talents.PointsEarned(99), id + " tree: 9 talents, more ranks than points (a choice)");
        }
        var g = NewGame();
        var st = g.State;
        string why;
        int changes = 0;
        g.TalentsChanged += () => changes++;
        Check(!g.LearnTalent("melee_might", out why) && why == "No skill points: the next one is at Melee level 3", "no points at level 1: " + why);
        Check(!g.LearnTalent("nope", out why), "unknown talent");
        st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        Check(Talents.PointsFree(content, st, SkillIds.Melee) == 10 && Talents.PointsFree(content, st, SkillIds.Magic) == 0, "points are per style");
        Check(!g.LearnTalent("melee_weapon_mastery", out why) && why == "Needs Might rank 3", "needs the talent above: " + why);
        Check(!g.LearnTalent("magic_arcane_power", out why), "melee points don't buy magic talents");
        for (int i = 0; i < 5; i++) Check(g.LearnTalent("melee_might", out why), "might rank " + (i + 1) + ": " + why);
        Check(!g.LearnTalent("melee_might", out why) && why == "Already at rank 5", "max rank: " + why);
        for (int i = 0; i < 5; i++) Check(g.LearnTalent("melee_weapon_mastery", out why), "weapon mastery: " + why);
        Check(Talents.PointsFree(content, st, SkillIds.Melee) == 0 && Talents.PointsSpent(content, st, SkillIds.Melee) == 10 && changes == 10, "ten spent");
        Check(!g.LearnTalent("melee_iron_skin", out why) && why.StartsWith("No skill points"), "out of points: " + why);
        Check(st.Stats.Get(Stat.TalentRanks) == 10, "stat counts ranks");

        // Saved, and bad data is dropped or harmless.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Talents.Rank(back, "melee_might") == 5 && Talents.Rank(back, "melee_weapon_mastery") == 5 && back.Talents.Count == 2, "talents saved");
        st.Talents["gone_talent"] = 4;
        st.Talents["melee_frenzy"] = -2;
        back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Talents.PointsSpent(content, back, SkillIds.Melee) == 10 && Talents.Rank(back, "melee_frenzy") == 0, "unknown ids and negative ranks don't count");
        st.Talents.Remove("gone_talent"); st.Talents.Remove("melee_frenzy");
        var old = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v3.json"));
        Check(old.Talents.Count == 0, "old saves load with no talents");

        // Reset gives every point back.
        Check(g.ResetTalents(SkillIds.Magic) == 0 && changes == 10, "nothing to reset in another tree");
        Check(g.ResetTalents(SkillIds.Melee) == 10 && st.Talents.Count == 0 && Talents.PointsFree(content, st, SkillIds.Melee) == 10 && changes == 11, "reset refunds");
        Check(Talents.Describe(TalentEffect.Speed, 0.06) == "−6% attack time" && content.Talent("melee_might").Describe(0) == "+4% max hit", "descriptions");
    }

    static void SkillTreeCombat()
    {
        var g = NewGame();
        var st = g.State;
        foreach (var id in CombatStyle.Skills) st.Skill(id).Xp = XpTable.XpForLevel(45); // 15 points each
        var m = content.Monster("skeleton");
        int hit0 = CombatFormulas.PlayerMaxHit(content, st);
        double acc0 = CombatFormulas.PlayerHitChance(content, st, m), eva0 = CombatFormulas.MonsterHitChance(content, st, m);
        double kill0 = CombatFormulas.SecondsPerKill(content, st, m);
        for (int i = 0; i < 5; i++) g.LearnTalent("melee_might");
        Check(CombatFormulas.PlayerMaxHit(content, st) == (int)Math.Floor(hit0 * 1.2 + 1e-9), "might: +20% max hit");
        for (int i = 0; i < 3; i++) g.LearnTalent("melee_weapon_mastery");
        Check(CombatFormulas.PlayerHitChance(content, st, m) > acc0, "weapon mastery: more hits");
        for (int i = 0; i < 4; i++) g.LearnTalent("melee_frenzy");
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - GameRules.PlayerAttackSeconds * 0.92) < 1e-9, "frenzy: -8% attack time");
        for (int i = 0; i < 3; i++) g.LearnTalent("melee_iron_skin");
        Check(CombatFormulas.MonsterHitChance(content, st, m) < eva0, "iron skin: hit less");
        Check(CombatFormulas.SecondsPerKill(content, st, m) < kill0 && Talents.PointsFree(content, st, SkillIds.Melee) == 0, "faster kills");
        // Only the tree of the style in use applies.
        for (int i = 0; i < 5; i++) g.LearnTalent("ranged_steady_aim");
        Check(CombatFormulas.PlayerMaxHit(content, st) == (int)Math.Floor(hit0 * 1.2 + 1e-9), "ranged talents don't touch melee");
        st.Bank.Add("bow_normal", 1);
        g.Equip("bow_normal");
        int bowHit = (int)Math.Floor(CombatFormulas.PlayerMaxHit(st.Level(SkillIds.Ranged), content.Item("bow_normal").Equip.Strength) * GameRules.RangedDamage + 1e-9);
        Check(CombatFormulas.PlayerMaxHit(content, st) == bowHit, "with a bow the melee tree is off: " + CombatFormulas.PlayerMaxHit(content, st) + " vs " + bowHit);
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - GameRules.RangedAttackSeconds) < 1e-9, "and so is frenzy");

        // XP talent: same rolls, 10% more style xp (hitpoints xp unchanged).
        var plain = NewGame(9);
        var wise = NewGame(9);
        string why;
        foreach (var x in new[] { plain, wise })
        {
            x.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(99); // maxed, so the extra xp can't change the rolls
            x.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(99);
            if (x == wise) for (int i = 0; i < 5; i++) Check(x.LearnTalent("melee_veteran", out why), "veteran: " + why);
            x.StartCombat("chicken", out why);
            x.Tick(600);
        }
        double start = XpTable.XpForLevel(99);
        Check(Math.Abs((wise.State.Skill(SkillIds.Melee).Xp - start) / (plain.State.Skill(SkillIds.Melee).Xp - start) - 1.1) < 1e-9, "veteran: +10% melee xp");
        Check(Math.Abs(wise.State.Skill(SkillIds.Hitpoints).Xp - plain.State.Skill(SkillIds.Hitpoints).Xp) < 1e-9, "hitpoints xp unchanged");

        // Crits, lifesteal and double loot, with every roll succeeding. Works offline too (same path).
        var l = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); l.DevOpenAllAreas();
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Hitpoints }) l.State.Skill(id).Xp = XpTable.XpForLevel(60); // 20 points
        foreach (var t in new[] { "melee_veteran", "melee_veteran", "melee_veteran", "melee_plunder", "melee_plunder", "melee_plunder",
            "melee_brutality", "melee_brutality", "melee_iron_skin", "melee_iron_skin", "melee_iron_skin", "melee_bloodthirst", "melee_bloodthirst" })
            Check(l.LearnTalent(t, out why), t + ": " + why);
        Check(Math.Abs(CombatFormulas.CritChance(content, l.State) - 0.04) < 1e-9, "brutality: 4% crits");
        int crits = 0, biggest = 0;
        l.CombatHit += h => { if (h.ByPlayer && h.Crit) { crits++; biggest = Math.Max(biggest, h.Damage); } };
        PlayerHealth.Ensure(l.State);
        PlayerHealth.Hurt(l.State, 3000);
        l.StartCombat("troll", out why);
        OfflineProgress.Apply(l, 600);
        double kills = l.State.Stats.Get(Stat.Kills("troll"));
        Check(kills > 0 && crits > 0 && l.State.Stats.Get(Stat.Crits) == crits, "crits land and are counted: " + crits);
        Check(biggest == CombatFormulas.CritHit(content, l.State) && biggest > CombatFormulas.PlayerMaxHit(content, l.State), "a crit deals 150% of max hit: " + biggest);
        Check(l.State.Stats.Get(Stat.DoubleLoot) == kills && l.State.Stats.Get(Stat.ItemGained("bones")) == kills * 2 * 2, "plunder doubles the loot: " + l.State.Stats.Get(Stat.ItemGained("bones")));
        Check(l.State.Stats.Get(Stat.HpLeeched) > 0, "bloodthirst heals");
        // Second Wind: more regen while fighting.
        var r0 = NewGame(1); var r1 = NewGame(1);
        foreach (var x in new[] { r0, r1 })
        {
            foreach (var id in new[] { SkillIds.Melee, SkillIds.Hitpoints }) x.State.Skill(id).Xp = XpTable.XpForLevel(60);
            if (x == r1) foreach (var t in new[] { "melee_iron_skin", "melee_iron_skin", "melee_iron_skin", "melee_bloodthirst", "melee_bloodthirst", "melee_bloodthirst",
                "melee_second_wind", "melee_second_wind", "melee_second_wind", "melee_second_wind" }) Check(x.LearnTalent(t, out why), t + ": " + why);
        }
        Check(Math.Abs(Talents.Bonus(content, r1.State, SkillIds.Melee, TalentEffect.Regen) - 1.0) < 1e-9 && Talents.Bonus(content, r0.State, SkillIds.Melee, TalentEffect.Regen) == 0, "second wind: +100% regen at rank 4");
        // And it really heals twice as fast in a fight: same wound, half a second before anyone swings.
        double[] healed = new double[2];
        for (int k = 0; k < 2; k++)
        {
            var x = k == 0 ? r0 : r1;
            PlayerHealth.Ensure(x.State);
            PlayerHealth.Hurt(x.State, 50);
            double hp = PlayerHealth.Current(x.State);
            Check(x.StartCombat("chicken", out why), "fight: " + why);
            x.Tick(0.5);
            healed[k] = PlayerHealth.Current(x.State) - hp;
        }
        Check(healed[0] > 0 && Math.Abs(healed[1] / healed[0] - 2) < 1e-6, "second wind doubles regen in combat: " + healed[0] + " vs " + healed[1]);
    }


    static void MusicSlots()
    {
        Check(string.Join(",", MusicTracks.For(null)) == "menu,gameplay", "no profile = menu, then gameplay");
        var g = NewGame();
        Check(string.Join(",", MusicTracks.For(g)) == "gameplay", "idle = gameplay");
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "start woodcutting: " + why);
        Check(string.Join(",", MusicTracks.For(g)) == "skill_woodcutting,gameplay", "skill track, then gameplay");
        Check(g.StartCombat("chicken", out why), "start combat: " + why);
        Check(string.Join(",", MusicTracks.For(g)) == "combat,gameplay", "combat track, then gameplay");
    }

    static void SailingRanks()
    {
        var sk = content.Skill("sailing");
        Check(sk != null && sk.Kind == SkillKind.Gathering && sk.Ranks.Count == 3 && content.Pet("pet_sailing") != null, "Sailing: gathering, three ranks, a pet");
        Check(sk.Ranks[0].Name == "Deckhand" && sk.Ranks[1].Name == "Skipper" && sk.Ranks[2].Name == "Captain", "Deckhand, Skipper, Captain");
        Check(sk.Ranks[1].WorkplaceId == "skiff" && sk.Ranks[2].WorkplaceId == "ship" && sk.Ranks[2].Fee == 0, "a skiff, then a ship (no fee)");
        foreach (var n in sk.Nodes) Check(n.Group == sk.Ranks[n.Rank].Name, n.Id + " is filed under its rank");
        // A Skipper's scene shows you steering your own skiff, a Captain's your ship and crew; Deckhands keep the skill's verb.
        foreach (var n in sk.Nodes) Check(n.SceneVerb == (n.Rank == 1 ? "steer" : n.Rank == 2 ? "ship" : null), n.Id + " scene verb: " + n.SceneVerb);
        // Apprentice jobs pay a wage: coins first. Later voyages bring cargo.
        foreach (var n in Ranks.NodesAt(sk, 0)) Check(n.Outputs[0].ItemId == ItemIds.Coins, n.Id + " pays a wage");
        foreach (var n in sk.Nodes) if (n.Rank > 0) Check(n.Outputs[0].ItemId != ItemIds.Coins, n.Id + " brings cargo");
        Check(content.Node("crafting", "craft_skiff") != null && content.Node("crafting", "craft_ship") != null, "boats are crafted");
        Check(content.IsMaterial("skiff") && content.IsMaterial("ship"), "boats count as materials (kept by Sell all)");
        Check(!Exchange.Goods(content).Contains(ItemIds.Coins), "a wage isn't traded on the Exchange");

        // Shiphands: named so; the hold gives little. The fishing boat: a slow random fish of any level, one loot row.
        foreach (var n in Ranks.NodesAt(sk, 0)) Check(n.Name.EndsWith(" Shiphand"), n.Id + " is a shiphand job");
        var boat = content.Node("sailing", "crew_fishing_boat");
        var catchDrop = boat.Outputs[1];
        Check(catchDrop.Label == "Random fish" && catchDrop.Min == 1 && catchDrop.Max == 1 && catchDrop.Chance <= 0.1
            && Array.IndexOf(catchDrop.OneOf, "raw_moonray") >= 0 && Array.IndexOf(catchDrop.OneOf, "raw_shrimp") >= 0, "random fish of any level, slowly");
        var boatLoot = ForageDef.Loot(boat, 1);
        Check(boatLoot.Count == 2 && boatLoot[1].Label == "Random fish", "one 'Random fish' loot row");
        var merchantLoot = ForageDef.Loot(content.Node("sailing", "crew_merchant_ship"), 1);
        Check(merchantLoot.Count == 6 && merchantLoot.Exists(d => d.ItemId == "ore_tin") && merchantLoot.Exists(d => d.ItemId == "feather"), "the merchant ship lists each basic material");
        var fishSeen = new HashSet<string>();
        var rg = NewGame(3);
        for (int i = 0; i < 400; i++)
        {
            var got = new List<ItemStack>();
            rg.RollDrops(new[] { new Drop(catchDrop.ItemId, 1, 1, 1) { OneOf = catchDrop.OneOf, Label = catchDrop.Label } }, 1, got);
            Check(got.Count == 1 && got[0].Count == 1 && Array.IndexOf(catchDrop.OneOf, got[0].ItemId) >= 0, "one fish from the pool");
            fishSeen.Add(got[0].ItemId);
        }
        Check(fishSeen.Count == catchDrop.OneOf.Length, "every fish can come up");

        var g = NewGame(1, false);
        int claimed = 0;
        g.RankClaimed += (id, r) => { if (id == "sailing") claimed++; };
        string why;
        Check(g.Rank("sailing") == 0 && Ranks.Current(content, g.State, "sailing").Name == "Deckhand", "everyone starts as a deckhand");
        Check(g.StartSkill("sailing", "crew_ferry", out why), "crew the ferry: " + why);
        g.Tick(3.01);
        Check(g.State.Bank.Count(ItemIds.Coins) >= 1 && g.State.Skill("sailing").Xp > 0, "paid and trained");
        g.StopAction();

        // Level alone doesn't open a practitioner's voyage.
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(99);
        Check(!g.StartSkill("sailing", "sail_coastal_run", out why) && why == "Requires Skipper rank", "voyage needs the rank: " + why);
        Check(g.NodeLockReason(content.Node("sailing", "sail_trade_route")) == "Requires Captain rank", "captain's voyage");
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(39);
        Check(g.CanClaimRank("sailing") == "Requires Sailing level 40", "level first: " + g.CanClaimRank("sailing"));
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(40);
        Check(g.CanClaimRank("sailing") == "Needs a Skiff", "then a skiff: " + g.CanClaimRank("sailing"));

        // Build the skiff with Crafting (an apprentice crafter can: it's below level 40), then claim Practitioner.
        g.State.Skill("crafting").Xp = XpTable.XpForLevel(25);
        g.State.Ranks["crafting"] = Ranks.Practitioner;
        var skiff = content.Node("crafting", "craft_skiff");
        foreach (var i in skiff.Inputs) g.DevGive(i.ItemId, i.Count);
        Check(g.StartSkill("crafting", skiff.Id, out why), "build a skiff: " + why);
        g.Tick(g.ActionSeconds(skiff) + 0.01);
        Check(g.State.Bank.Count("skiff") == 1, "a skiff in the bank");
        Check(g.ClaimRank("sailing", out why) && g.Rank("sailing") == 1 && claimed == 1, "claimed Skipper: " + why);
        Check(g.State.Bank.Count("skiff") == 0, "the skiff is now yours on the water (used up)");
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(40);
        Check(g.StartSkill("sailing", "sail_coastal_run", out why), "coastal run: " + why);
        g.StopAction();
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(59);
        Check(g.CanClaimRank("sailing") == "Requires Sailing level 60", "captain is later: " + g.CanClaimRank("sailing"));

        // Only a master hires: workers and the foreman wait for the last rank, whatever the level and coins.
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(80);
        g.DevGive(ItemIds.Coins, 10000000);
        Check(!g.Buy("sailing_worker2", out why) && why.StartsWith("Requires Captain rank"), "no crew before captain: " + why);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(60);
        Check(g.CanBuy("woodcutting_worker2").StartsWith("Requires Master rank"), "every skill: workers need a master");
        g.DevGive("ship", 1);
        long coins = g.State.Coins;
        Check(g.ClaimRank("sailing", out why) && g.Rank("sailing") == 2 && g.State.Bank.Count("ship") == 0 && g.State.Coins == coins, "claimed Captain with the ship: " + why);
        Check(g.CanClaimRank("sailing") == "Already Captain" && Ranks.Next(content, g.State, "sailing") == null, "top rank");
        Check(g.Buy("sailing_worker2", out why), "a master hires: " + why);
        Check(g.Buy("sailing_foreman", out why), "and a first mate (foreman): " + why);
        Check(content.Upgrade("sailing_foreman").Name == "First Mate" && content.Skill("sailing").ForemanTitle == "First Mate"
            && content.Upgrade("woodcutting_foreman").Name == "Woodcutting Foreman", "at sea the foreman is the First Mate");
        Check(NewGame().CanAssignForeman("sailing", "crew_ferry") == "Hire a first mate first", "named in messages too");
        Check(g.AssignForeman("sailing", "sail_far_isles", out why), "send the foreman on a master's voyage: " + why);

        // Saved.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Ranks.Of(back, "sailing") == 2, "rank saved");

        // Wiki: the skill page lists the ranks; a voyage's page and hover card say which rank it needs.
        var w = new Wiki(content);
        Check(PageHas(w.Page(w.Find(WikiKind.Skill, "sailing"), NewGame()), "Captain"), "skill page lists the ranks");
        Check(PageHas(w.Page(w.Find(WikiKind.Node, "sail_coastal_run"), NewGame()), "Skipper"), "node page names its rank");
        Check(PageHas(w.Page(w.Find(WikiKind.Item, "skiff"), NewGame()), "Skipper"), "the skiff's page says what it's for");
    }

    static void Careers()
    {
        // Every trade: Apprentice (learn) from level 1, Practitioner at 40 with a workplace another skill makes,
        // Master at 60 (a guild fee, or Sailing's ship). Level 40+ nodes need a practitioner.
        foreach (var sk in content.SkillList)
        {
            if (sk.Kind == SkillKind.Combat) { Check(!sk.HasRanks, sk.Id + ": combat has no career"); continue; }
            if (sk.Kind == SkillKind.Quest) { Check(!sk.HasRanks, sk.Id + ": questing has no career"); continue; }
            Check(sk.Ranks.Count == 3 && sk.Ranks[1].Level == Ranks.PractitionerLevel && sk.Ranks[2].Level == Ranks.MasterLevel, sk.Id + ": three ranks at 1/40/60");
            Check(sk.Ranks[1].WorkplaceId != null, sk.Id + ": a practitioner claims a workplace");
            Check(sk.Ranks[2].WorkplaceId != null || sk.Ranks[2].Fee == Ranks.MasterFee, sk.Id + ": a master pays the guild or brings a workplace");
            foreach (var n in sk.Nodes) if (n.LevelRequired >= Ranks.PractitionerLevel) Check(n.Rank >= 1, n.Id + ": level 40+ needs a practitioner");
            foreach (var u in content.UpgradesForSkill(sk.Id))
                if (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman)
                    Check(u.LevelRequired >= sk.Ranks[2].Level, u.Id + ": a hire's level is at least the master rank's (" + u.LevelRequired + ")");
        }

        // Claim with a fee: Woodcutting.
        var g = NewGame(1, false);
        string why;
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(65);
        Check(!g.StartSkill("woodcutting", "tree_maple", out why) && why == "Requires Practitioner rank", "a maple needs a practitioner: " + why);
        g.DevGive("logging_camp", 1);
        Check(g.ClaimRank("woodcutting", out why) && g.Rank("woodcutting") == 1 && g.State.Bank.Count("logging_camp") == 0, "practitioner with a logging camp: " + why);
        Check(g.StartSkill("woodcutting", "tree_maple", out why), "maples now: " + why);
        g.StopAction();
        Check(g.CanClaimRank("woodcutting").StartsWith("Need "), "the guild fee: " + g.CanClaimRank("woodcutting"));
        g.DevGive(ItemIds.Coins, Ranks.MasterFee + 5);
        double spent = g.State.Stats.Get(Stat.CoinsSpent);
        Check(g.ClaimRank("woodcutting", out why) && g.Rank("woodcutting") == 2 && g.State.Coins == 5, "master for 25K: " + why);
        Check(g.State.Stats.Get(Stat.CoinsSpent) - spent == Ranks.MasterFee, "the fee counts as coins spent");
        Check(g.CanBuy("woodcutting_worker2") == null || !g.CanBuy("woodcutting_worker2").Contains("rank"), "a master hires");

        // Old saves (before ranks): level 20+ (what they had open) is a practitioner; anyone with workers or a foreman is a master.
        var old = NewGame(1, false);
        old.State.Skill("mining").Xp = XpTable.XpForLevel(30);
        old.State.Skill("fishing").Xp = XpTable.XpForLevel(30);
        old.State.Upgrades["fishing_worker2"] = 1;
        var json = SaveSerializer.ToJson(old.State).Replace("\"ranks\"", "\"ranks_gone\""); json = System.Text.RegularExpressions.Regex.Replace(json, "\"version\"\\s*:\\s*\\d+", "\"version\":8");
        var st = SaveSerializer.FromJson(json);
        var loaded = new Game(content, st, new SystemRng(1));
        Check(loaded.Rank("mining") == 1 && loaded.Rank("fishing") == 2 && loaded.Rank("cooking") == 0, "old save seeded: mining "
            + loaded.Rank("mining") + ", fishing " + loaded.Rank("fishing") + ", cooking " + loaded.Rank("cooking"));
        Check(!SaveSerializer.ToJson(loaded.State).Contains("seedRanks"), "seeded once");
        var dev = NewGame(1, false);
        dev.DevMasterAll();
        Check(dev.Rank("cooking") == 2 && dev.Rank("sailing") == 2, "dev: master every skill");
    }

    static bool PageHas(WikiPage p, string text)
    {
        if (p == null) return false;
        foreach (var s in p.Sections) foreach (var r in s.Lines) if ((r.Label + " " + r.Value).Contains(text)) return true;
        return false;
    }

    static void RanksValidate()
    {
        var c = ContentDb.CreateDefault();
        var sk = c.Skill("sailing");
        sk.Ranks[2].WorkplaceId = "log_normal"; // not made by another skill's recipe
        sk.Ranks[1].Level = 70;                // above the rank after it
        var errors = string.Join("\n", c.Validate().ToArray());
        foreach (var want in new[] { "workplace log_normal must be made by another skill's recipe", "rank Captain: Level must be above the rank before",
            "sail_coastal_run: a node of rank Skipper can't need a lower level than the rank" })
            Check(errors.Contains(want), "expected: " + want + "\n" + errors);
        var c2 = ContentDb.CreateDefault();
        c2.Skill("sailing").Ranks.RemoveAt(2);
        Check(string.Join("\n", c2.Validate().ToArray()).Contains("has a career"), "three ranks: " + string.Join("\n", c2.Validate().ToArray()));
        var c3 = ContentDb.CreateDefault();
        c3.Skill("cooking").Ranks[1].WorkplaceId = null;
        Check(string.Join("\n", c3.Validate().ToArray()).Contains("cooking rank Practitioner"), "a practitioner needs a workplace");
    }

    // ---------------- Audit fixes ----------------

    /// <summary>A time when the item is in supply and its market multiplier is at least minMult.</summary>
    static DateTime MarketTime(string itemId, double minMult)
    {
        var t = T0;
        while (Exchange.ShortageEnds(itemId, t) != null || Exchange.Multiplier(itemId, t) < minMult) t = t.AddMinutes(20);
        return t;
    }

    static void ExchangeNoArbitrage()
    {
        foreach (var mult in new[] { 0.6, 0.95, 1.2, 1.45 })
        {
            var g = NewGame();
            var at = MarketTime("flax", mult);
            g.Now = () => at;
            g.State.Bank.Add("coins", 10000000);
            foreach (var n in new long[] { 1, 50, 500 })
            {
                long before = g.State.Coins;
                long got = g.ExchangeBuy("flax", n);
                g.ExchangeSell("flax", got);
                Check(got == n && g.State.Coins < before, "round trip of " + n + " at x" + Exchange.Multiplier("flax", at).ToString("0.00") + " loses coins: " + (g.State.Coins - before));
                g.Tick(Exchange.RestockSeconds * 2); // restock and let pressure fade
                g.State.MarketUtc = at;
            }
        }
        // One big sale is priced like many small ones.
        var a = NewGame(); var b = NewGame();
        var t = MarketTime("log_normal", 0.6);
        a.Now = () => t; b.Now = () => t;
        a.State.Bank.Add("log_normal", 100000); b.State.Bank.Add("log_normal", 100000);
        long big = a.ExchangeSell("log_normal", 100000), small = 0;
        for (int i = 0; i < 100; i++) small += b.ExchangeSell("log_normal", 1000);
        Check(Math.Abs(big - small) <= 100, "one sale of 100k ~ 100 sales of 1k: " + big + " vs " + small);
        Check(big < 100000 * content.Item("log_normal").SellValue * Exchange.Multiplier("log_normal", t) * 0.6, "a huge sale isn't paid at the opening price");
        // Buying all you can afford never overspends.
        var c = NewGame();
        c.Now = () => t;
        c.State.Bank.Add("coins", 1000);
        long bought = c.ExchangeBuy("log_normal", 500);
        Check(bought > 0 && c.State.Coins >= 0 && c.ExchangeBuyCost("log_normal", 1) > c.State.Coins || bought == 500, "buys the most it can afford: " + bought);
    }

    static void ExchangeClockBack()
    {
        var g = NewGame();
        var high = MarketTime("ore_copper", 1.0);
        g.Now = () => high;
        g.Tick(1);
        double price = g.ExchangeSellPrice("ore_copper");
        var past = high.AddDays(-3);
        g.Now = () => past;
        g.Tick(1);
        Check(g.MarketNow() == high && g.ExchangeSellPrice("ore_copper") == price, "the market doesn't go back with the clock");
        Check(g.ExchangeShortageEnds("ore_copper") == Exchange.ShortageEnds("ore_copper", high), "nor do shortages");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.MarketUtc == high, "market time saved");
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State).Replace("\"marketUtc\"", "\"x\""));
        Check(old.MarketUtc == old.ClockHighUtc, "older saves start the market at the clock mark");
        g.Now = () => high.AddHours(1);
        Check(g.MarketNow() == high.AddHours(1), "and it moves on with real time");
    }

    static void OfflineIdleExchange()
    {
        var g = NewGame();
        var at = MarketTime("ore_copper", 0.6);
        g.Now = () => at;
        g.State.Bank.Add("coins", 1000000);
        g.ExchangeBuy("ore_copper", Exchange.StockCap);
        Check(g.ExchangeStock("ore_copper") == 0 && g.IsIdle, "sold out, idle");
        g.Now = () => at.AddHours(6); // shortages follow the market clock; pick a window in supply below
        var r = OfflineProgress.Apply(g, 6 * 3600);
        Check(r.SecondsSimulated == 6 * 3600 && !r.HasAnything, "idle time runs, nothing to report");
        Check(!g.State.ExchangeTaken.ContainsKey("ore_copper"), "restocked while away");
        Check(!g.State.ExchangePressure.ContainsKey("ore_copper") || Math.Abs(g.State.ExchangePressure["ore_copper"]) < Exchange.StockCap / 4.0, "pressure faded while away");
        Check(g.State.History != null, "history kept");
    }

    static void ClockWrongAhead()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var s = pm.Create("A");
        double cap = GameRules.OfflineCapHours * 3600;
        // The phone boots in 2038, the game loads and saves; then the clock is put right.
        clock.Advance(TimeSpan.FromDays(365 * 12));
        Check(OfflineProgress.Claim(s, clock.UtcNow) > cap, "the wrong clock looked like a long absence");
        s.Daily.Day = Dailies.DayOf(clock.UtcNow);
        s.Daily.LastLoginDay = s.Daily.Day;
        pm.Save(s);
        clock.Advance(TimeSpan.FromDays(-365 * 12));
        Check(OfflineProgress.Claim(s, clock.UtcNow) == 0, "clock back: nothing now");
        Check(s.ClockDebtSeconds == cap && s.ClockHighUtc == clock.UtcNow, "owes what the jump could have earned (the cap), mark moved back");
        Check(s.Daily.Day == Dailies.DayOf(clock.UtcNow), "daily tasks roll again tomorrow, not in 2038");
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(30));
        Check(Math.Abs(OfflineProgress.Claim(s, clock.UtcNow) - (30 * 3600 - cap)) < 1e-6, "the debt is paid from the next absence");
        Check(s.ClockDebtSeconds == 0, "then it's gone");
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(2));
        Check(Math.Abs(OfflineProgress.Claim(s, clock.UtcNow) - 7200) < 1e-6, "back to normal");
        // Forward and back again still can't be repeated for more time.
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(10));
        double gained = OfflineProgress.Claim(s, clock.UtcNow);
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(-10));
        OfflineProgress.Claim(s, clock.UtcNow);
        pm.Save(s);
        clock.Advance(TimeSpan.FromHours(10));
        Check(gained == 36000 && OfflineProgress.Claim(s, clock.UtcNow) == 0, "the same jump again earns nothing");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.ClockDebtSeconds == s.ClockDebtSeconds, "debt saved");
    }

    static void SaveStampsTicked()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var s = pm.Create("A");
        clock.Advance(TimeSpan.FromHours(3)); // minimised: only 10 minutes were ticked
        pm.Save(s, T0.AddMinutes(10));
        Check(s.LastSavedUtc == T0.AddMinutes(10), "stamped with the ticked time");
        Check(Math.Abs(OfflineProgress.Claim(s, clock.UtcNow) - (3 * 3600 - 600)) < 1e-6, "the rest is owed at the next load");
        pm.Save(s, clock.UtcNow.AddHours(1));
        Check(s.LastSavedUtc == clock.UtcNow, "never stamped in the future");
    }

    static string ForemanCombatRun(double step, double total)
    {
        var g = NewGame(5);
        var s = g.State;
        s.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(25);
        s.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(12);
        s.Skill("foraging").Xp = XpTable.XpForLevel(99);
        s.Upgrades["foraging_foreman"] = 1;
        string why;
        Check(g.AssignForeman("foraging", "berry_bush", out why), "assign: " + why);
        g.SetFood("wild_berries");
        Check(g.StartCombat("bandit", out why), "fight: " + why);
        for (double t = 0; t < total - 1e-9; t += step) g.Tick(step);
        return "kills " + s.Stats.Get(Stat.Kills("bandit")) + " deaths " + s.Stats.Get(Stat.Deaths) + " eaten " + s.Stats.Get(Stat.FoodEaten)
            + " berries " + s.Bank.Count("wild_berries");
    }

    static void ForemanCombatTickSize()
    {
        string small = ForemanCombatRun(0.05, 600), chunk = ForemanCombatRun(60, 600), one = ForemanCombatRun(600, 600);
        Check(small == chunk && chunk == one, "same fight: " + small + " | " + chunk + " | " + one);
    }

    static string ForemanRecipeRun(double step, double total)
    {
        var g = NewGame(7);
        var s = g.State;
        s.Skill("fishing").Xp = XpTable.XpForLevel(99);
        s.Upgrades["fishing_foreman"] = 1;
        string why;
        Check(g.AssignForeman("fishing", "spot_shrimp", out why), "assign: " + why);
        s.Bank.Add("raw_shrimp", 10); // lasts past the foreman's first trip, which must land in time to be cooked
        Check(g.StartSkill("cooking", "cook_shrimp", out why), "cook: " + why);
        for (double t = 0; t < total - 1e-9; t += step) g.Tick(step);
        return "cooked " + s.Stats.Get(Stat.ItemGained("shrimp")) + " raw " + s.Bank.Count("raw_shrimp") + " idle " + g.IsIdle;
    }

    static void ForemanRecipeTickSize()
    {
        string small = ForemanRecipeRun(0.05, 900), chunk = ForemanRecipeRun(60, 900), one = ForemanRecipeRun(900, 900);
        Check(small == chunk && chunk == one, "same cooking: " + small + " | " + chunk + " | " + one);
    }

    static void ProfileCopiedFile()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var a = pm.Create("A");
        store.Files["profile_" + a.ProfileId + "_backup"] = store.Files["profile_" + a.ProfileId]; // copied by hand
        store.Files.Remove("index");
        var pm2 = new ProfileManager(store, content, clock);
        Check(pm2.List().Count == 2, "the copy is listed as its own profile: " + pm2.List().Count);
        var copy = pm2.Load(a.ProfileId + "_backup");
        Check(copy.ProfileId == a.ProfileId + "_backup", "the copy loads under its file's id");
        copy.ProfileName = "Copy";
        pm2.Save(copy);
        Check(pm2.Load(a.ProfileId).ProfileName == "A", "saving the copy leaves the original alone");
        pm2.Delete(a.ProfileId + "_backup");
        var pm3 = new ProfileManager(store, content, clock);
        Check(pm3.List().Count == 1 && pm3.List()[0].Id == a.ProfileId, "deleted for good");
    }

    sealed class FlakyStorage : ISaveStorage
    {
        public readonly MemorySaveStorage Inner = new MemorySaveStorage();
        public string FailRead, FailWrite;
        public bool Exists(string key) { return Inner.Exists(key); }
        public string Read(string key) { if (key == FailRead) throw new IOException("bad sector"); return Inner.Read(key); }
        public string ReadBackup(string key) { return Inner.ReadBackup(key); }
        public void Write(string key, string text) { if (key == FailWrite) throw new IOException("disk full"); Inner.Write(key, text); }
        public void Quarantine(string key) { Inner.Quarantine(key); }
        public void Delete(string key) { Inner.Delete(key); }
        public IEnumerable<string> Keys() { return Inner.Keys(); }
    }

    static void ProfileLoadFailures()
    {
        var store = new FlakyStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var a = pm.Create("A");
        pm.Save(a); // now there's a backup
        store.FailRead = "profile_" + a.ProfileId;
        var back = pm.Load(a.ProfileId);
        Check(back != null && back.ProfileName == "A" && pm.LoadWarning != null, "an unreadable main file falls back to the backup");
        store.FailRead = null;
        pm.LoadWarning = null;
        store.FailWrite = "index";
        Check(pm.Load(a.ProfileId).ProfileName == "A", "a failed index write doesn't stop the load");
    }

    static void NamesAndBankLimits()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0));
        var name = new string('a', 23) + "\U0001F600"; // the emoji's two halves sit at 23 and 24
        var p = pm.Create(name);
        Check(p.ProfileName == new string('a', 23), "cut before the emoji, not through it: " + p.ProfileName.Length);
        var bank = new Bank();
        bank.Add("x", long.MaxValue - 5);
        bank.Add("x", 100);
        Check(bank.Count("x") == long.MaxValue, "counts saturate instead of wrapping negative");
    }

    static string FightRun(string monster, double step, double total, bool food)
    {
        var g = NewGame(11);
        var s = g.State;
        s.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        s.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(20);
        if (food) { s.Bank.Add("wild_berries", 20); g.SetFood("wild_berries"); }
        string why;
        Check(g.StartCombat(monster, out why), "fight " + monster + ": " + why);
        for (double t = 0; t < total - 1e-9; t += step) g.Tick(step);
        return "kills " + s.Stats.Get(Stat.Kills(monster)) + " deaths " + s.Stats.Get(Stat.Deaths) + " eaten " + s.Stats.Get(Stat.FoodEaten)
            + " hp " + PlayerHealth.Current(s).ToString("0.000") + " xp " + s.Skill(SkillIds.Melee).Xp.ToString("0.000");
    }

    static void CombatTickSize()
    {
        foreach (var m in new[] { "chicken", "goblin", "bandit" })
            foreach (var food in new[] { false, true })
            {
                string a = FightRun(m, 0.05, 600, food), b = FightRun(m, 60, 600, food), c = FightRun(m, 600, 600, food);
                Check(a == b && b == c, m + (food ? " with food" : "") + ": " + a + " | " + b + " | " + c);
            }
    }

    static void CompletionMissedChoice()
    {
        var g = NewGame();
        var s = g.State;
        string item = "lamplighter_lantern";
        QuestDef quest = null;
        QuestChoice keep = null, other = null;
        foreach (var q in content.QuestList)
            foreach (var st in q.Steps)
                foreach (var ch in st.Choices)
                    if (ch.Reward.Items.Exists(i => i.ItemId == item)) { quest = q; keep = ch; foreach (var o in st.Choices) if (o != ch) other = o; }
        Check(quest != null && other != null, "the lantern is a quest answer's reward");
        int total = Completion.Of(content, s).Items.Total;
        Check(!Completion.Missed(content, s, item), "not missed before choosing");
        s.Quests[quest.Id] = new QuestProgress { Choice = other.Id };
        Check(Completion.Missed(content, s, item) && Completion.Of(content, s).Items.Total == total - 1, "the other answer: left out of the log");
        s.Quests[quest.Id].Choice = keep.Id;
        Check(!Completion.Missed(content, s, item) && Completion.Of(content, s).Items.Total == total, "chosen: still to find");
        Check(!Completion.Missed(content, s, "log_normal"), "ordinary items are never missed");
    }

    static void SearchManyOnce()
    {
        string nest = null;
        foreach (var it in content.ItemList) if (it.Contents != null && it.Contents.Count > 0) { nest = it.Id; break; }
        Check(nest != null, "a searchable item exists");
        var g = NewGame();
        g.State.Bank.Add(nest, 200000);
        int events = 0;
        g.ItemGained += (id, n) => events++;
        var gained = new List<ItemStack>();
        long n2 = g.SearchItem(nest, 200000, gained);
        Check(n2 == 200000 && events == gained.Count && events <= content.Item(nest).Contents.Count, "one gain per item: " + events);
        long sum = 0;
        foreach (var st in gained) { sum += st.Count; Check(g.State.Bank.Count(st.ItemId) == st.Count, st.ItemId + " banked"); }
        Check(sum > 0, "something came out");
    }

    static void OfflineDailies()
    {
        var g = NewGame();
        g.Now = () => T0;
        g.CheckDailies();
        // Today's tasks: one ten-minute Woodcutting task, done while away.
        g.State.Daily.Tasks.Clear();
        g.State.Daily.Tasks.Add(new DailyTask { Kind = DailyKind.Train, SkillId = "woodcutting", Amount = 600,
            Baseline = g.State.Stats.Get(Stat.SkillSeconds("woodcutting")) });
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(g.State.Daily.Tasks[0].Complete(g.State) && g.State.Daily.Tasks[0].Announced, "done while away");
        Check(r.DailyTasks.Count == 1 && r.DailyTasks[0] == g.State.Daily.Tasks[0] && r.HasAnything, "and in the report");
    }

    static void ValidateTreesAndSpeed()
    {
        var c = ContentDb.CreateDefault();
        var t = c.TalentsFor(SkillIds.Melee).Find(x => x.Row == 2);
        t.Requires = null;
        var errs = string.Join("\n", c.Validate().ToArray());
        Check(errs.Contains(t.Id + ": a talent below the top row requires the one above it"), "a lower talent with no requirement");
        var c2 = ContentDb.CreateDefault();
        var t2 = c2.TalentsFor(SkillIds.Melee).Find(x => x.Row == 1 && x.Col == 0);
        t2.Requires = c2.TalentsFor(SkillIds.Melee).Find(x => x.Row == 0 && x.Col == 1).Id;
        Check(string.Join("\n", c2.Validate().ToArray()).Contains(t2.Id + ": must require the talent directly above it"), "a requirement in another column");
        var c3 = ContentDb.CreateDefault();
        var u = c3.UpgradeList.Find(x => x.Kind == UpgradeKind.Efficiency);
        u.Value = -0.5;
        Check(string.Join("\n", c3.Validate().ToArray()).Contains(u.Id + ": Efficiency value per level must be > 0"), "negative speed upgrade");
    }

    static void PetRealTime()
    {
        var node = content.Node("woodcutting", "tree_normal");
        // A roll between the boosted and base chances: drops only if the base time is (wrongly) used.
        foreach (var boosted in new[] { false, true })
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 });
            AllMasters(g);
            string why;
            if (boosted)
            {
                g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(99);
                g.State.Bank.Add("coins", 100000000);
                Check(g.Buy("woodcutting_worker2", out why) && g.Buy("woodcutting_worker3", out why), "hire: " + why);
            }
            double real = g.ActionSeconds(node);
            Check(!boosted || real < node.ActionSeconds * 0.8, "workers speed it up: " + real);
            // Boosted: between the real and base chances, so the base time (the old bug) would drop it. Unboosted: under it.
            var rng = new FixedRng { Value = (boosted ? (real + node.ActionSeconds) / 2 : real / 2) / (GameRules.PetAverageHours * 3600) };
            var g2 = new Game(content, g.State, rng);
            Check(g2.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
            g2.Tick(real + 1e-6);
            bool got = g2.State.Pets.ContainsKey(content.PetForSkill("woodcutting").Id);
            Check(got == !boosted, boosted ? "a faster action is a smaller pet chance" : "the unboosted base time still drops it");
        }
        // Clicks skip time, so they don't add pet chance: a fully clicked action rolls with ~0 seconds.
        var c = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 1e-12 });
        string w;
        c.StartSkill("woodcutting", "tree_normal", out w);
        int clicks = (int)Math.Ceiling(1 / GameRules.ActiveClickFraction);
        for (int i = 0; i < clicks; i++) c.ActiveClick();
        Check(c.State.Stats.Get(Stat.SkillActions("woodcutting")) >= 1 && !c.State.Pets.ContainsKey(content.PetForSkill("woodcutting").Id), "an all-clicks action earns no pet time");
    }

    static void DailiesIgnoreOvertime()
    {
        var a = NewGame(); var b = NewGame();
        string why;
        foreach (var g in new[] { a, b })
        {
            g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(99);
            g.State.Bank.Add("coins", 100000000);
            Check(g.Buy("woodcutting_worker2", out why), "hire: " + why);
        }
        Check(b.BuyOvertime("woodcutting", out why), "overtime: " + why);
        var node = content.Node("woodcutting", "tree_normal");
        Check(b.ActionSeconds(node) < a.ActionSeconds(node), "overtime is faster now");
        Check(Math.Abs(b.ActionSeconds(node, false) - a.ActionSeconds(node)) < 1e-12, "but not in the lasting speed");
        a.Now = () => T0; b.Now = () => T0;
        a.CheckDailies(); b.CheckDailies();
        var ta = a.State.Daily.Tasks; var tb = b.State.Daily.Tasks;
        bool same = ta.Count == tb.Count;
        for (int i = 0; same && i < ta.Count; i++) same = ta[i].Kind == tb[i].Kind && ta[i].TargetId == tb[i].TargetId && ta[i].Amount == tb[i].Amount;
        Check(same, "the same day's tasks with or without overtime");
    }

    static void QuestNodesNoShopChances()
    {
        var g = NewGame();
        g.State.Bank.Add("coins", 1000000000);
        foreach (var sk in content.SkillList) g.State.Skill(sk.Id).Xp = XpTable.XpForLevel(99);
        string why;
        int checkedNodes = 0;
        foreach (var sk in content.SkillList)
        {
            foreach (var u in content.UpgradesForSkill(sk.Id))
                if (u.Kind == UpgradeKind.Thrift || u.Kind == UpgradeKind.Surplus) while (g.Buy(u.Id, out why)) { }
            foreach (var n in sk.QuestNodes)
            {
                checkedNodes++;
                Check(g.KeepChance(n) == 0 && g.DoubleChance(n) == 0, n.Id + ": no shop keep/double chance");
            }
        }
        Check(checkedNodes > 0, "there are quest nodes");
        Check(g.KeepChance(content.Node("smithing", "smelt_iron")) > 0, "ordinary recipes still get Thrift");
    }

    static void DevEquipNoDupe()
    {
        var g = NewGame();
        g.DevInfiniteResources = true;
        string why;
        Check(!g.Equip("bow_normal", out why) && why == "Not in your bank", "can't equip what you don't own");
        g.State.Bank.Add("bow_normal", 1);
        Check(g.Equip("bow_normal", out why), "can equip what you own: " + why);
        g.Unequip(content.Item("bow_normal").Equip.Slot);
        Check(g.State.Bank.Count("bow_normal") == 1, "and get exactly it back");
        g.DevInfiniteResources = false;
    }

    static void KnowhowNotNew()
    {
        var g = NewGame(1);
        g.State.Bank.Add(ItemIds.Coins, 1000000000);
        Check(g.CanBuy("woodcutting_knowhow") == null && !g.IsNewInShop("woodcutting_knowhow"), "affordable know-how isn't new");
        foreach (var u in g.Content.UpgradeList)
            if (u.Kind != UpgradeKind.Efficiency) Check(g.IsNewInShop(u.Id) == (g.CanBuy(u.Id) == null), u.Id + ": new when buyable");
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(30);
        string why;
        Check(g.IsNewInShop("smithing_thrift"), "thrift is new when it opens");
        Check(g.Buy("smithing_thrift", out why) && g.CanBuy("smithing_thrift") == null && !g.IsNewInShop("smithing_thrift"), "but not again after its first level");
    }

    static void StyleTraining()
    {
        foreach (var style in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic })
        {
            var u = content.Upgrade(style + "_knowhow");
            Check(u != null && u.Kind == UpgradeKind.Efficiency && u.SkillId == style, style + " has Training");
            var g = NewGame(1);
            double before = CombatFormulas.AttackSeconds(content, g.State, style);
            g.State.Upgrades[u.Id] = 20;
            Check(Math.Abs(CombatFormulas.AttackSeconds(content, g.State, style) - before / 2) < 1e-9, style + ": 20 levels halve the swing");
        }
        var m = content.Upgrade("melee_knowhow");
        Check(content.Upgrade("ranged_knowhow").BaseCost == m.BaseCost && content.Upgrade("magic_knowhow").CostGrowth == m.CostGrowth, "styles priced alike");
    }

    static void UpgradesNormalizedOnLoad()
    {
        var s = GameState.CreateNew("p1", "Test", T0);
        s.Upgrades["woodcutting_worker2"] = 5;
        s.Upgrades["smithing_thrift"] = 99;
        s.Upgrades["no_such_upgrade"] = 3;
        s.Upgrades["woodcutting_knowhow"] = 4;
        var g = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(s)));
        Check(g.State.UpgradeLevel("woodcutting_worker2") == 1 && g.Boosts("woodcutting").Workers == 2, "one-off capped at 1");
        Check(g.State.UpgradeLevel("smithing_thrift") == 10, "repeatable capped at MaxLevel");
        Check(!g.State.Upgrades.ContainsKey("no_such_upgrade"), "unknown id dropped");
        Check(g.State.UpgradeLevel("woodcutting_knowhow") == 4, "valid levels kept");
    }

    static void SaveReportsNonFinite()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        Check(pm.LastSaveNonFinite.Count == 0, "a clean save reports nothing");
        s.Skill("mining").Xp = double.NaN;
        pm.Save(s);
        Check(pm.LastSaveNonFinite.Count == 1 && pm.LastSaveNonFinite[0].Contains("mining"), "the NaN is named: " + string.Join(",", pm.LastSaveNonFinite.ToArray()));
        Check(pm.Load(s.ProfileId).Skill("mining").Xp == 0, "still saved (as 0), so the save never fails");
    }

    static void EquipBestNeedsAmmo()
    {
        var g = NewGame();
        var st = g.State;
        st.Bank.Add("bow_normal", 1);
        st.Bank.Add("staff_normal", 1);
        Check(g.BestFor(EquipSlot.Weapon) == null, "no arrows or glyphs: empty hands stay empty");
        g.EquipBest();
        Check(Gear.Worn(st, EquipSlot.Weapon) == null && g.AmmoProblem() == null, "still able to fight");
        st.Bank.Add("arrow_wooden", 10);
        var best = g.BestFor(EquipSlot.Weapon);
        Check(best != null && best.Id == "bow_normal", "with arrows the bow is picked");
        st.Bank.Take("arrow_wooden", 10);
        st.Bank.Add("glyph_air", 100);
        best = g.BestFor(EquipSlot.Weapon);
        Check(best != null && best.Id == "staff_normal", "with glyphs for a spell the staff is picked");
        // A worn bow is still kept (it never switches style), even out of arrows.
        Check(g.Equip("bow_normal") && g.EquipBest() == 0 && Gear.Worn(st, EquipSlot.Weapon) == "bow_normal", "a worn bow stays");
    }

    static void CombatClicksNoPetTime()
    {
        // The rng always rolls 1e-12: every hit lands and any non-zero pet chance drops the pet.
        Func<Game> fight = () =>
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 1e-12 });
            g.DevOpenAllAreas();
            string why;
            Check(g.StartCombat(content.MonsterList[0].Id, out why), "fight: " + why);
            return g;
        };
        string melee = content.PetForSkill(SkillIds.Melee).Id, hp = content.PetForSkill(SkillIds.Hitpoints).Id;
        var clicked = fight();
        int clicks = (int)Math.Ceiling(1 / GameRules.ActiveClickFraction);
        for (int i = 0; i < clicks; i++) clicked.ActiveClick();
        var cs = clicked.State;
        Check(cs.Stats.Get(Stat.Hits) == 1, "the clicks made one attack");
        Check(!cs.Pets.ContainsKey(melee) && !cs.Pets.ContainsKey(hp) && cs.Stats.Get(Stat.WishOrbsFound) == 0, "an all-clicks attack earns no pet or orb time");
        Check(cs.Stats.Get(Stat.SkillSeconds(SkillIds.Melee)) == 0, "and no time trained");
        var idle = fight();
        idle.Tick(GameRules.PlayerAttackSeconds + 1e-6);
        Check(idle.State.Pets.ContainsKey(melee) && idle.State.Pets.ContainsKey(hp), "a waited-out attack still rolls with its full time");
    }

    static void OfflineFirstStop()
    {
        // Smelting runs out of ore (first stop), then a fight with no food is lost (second stop).
        var g = NewGame();
        g.State.Bank.Add("ore_copper", 20);
        g.State.Bank.Add("ore_tin", 20);
        MonsterDef boss = null;
        foreach (var m in content.MonsterList) if (!content.IsQuestBoss(m) && (boss == null || m.MaxHit > boss.MaxHit)) boss = m;
        g.Enqueue(QueueEntry.Skill("smithing", "smelt_bronze", 60));
        g.Enqueue(QueueEntry.Combat(boss.Id, 600));
        g.StartQueue();
        var r = OfflineProgress.Apply(g, 8 * 3600);
        Check(g.State.Stats.Get(Stat.Deaths) == 1, "the fight was lost too");
        Check(r.StopReason == "Out of materials" && r.StoppedAfterSeconds <= 60, "the first stop's reason and time: " + r.StopReason + " @" + r.StoppedAfterSeconds);
    }

    // ---------------- The Reaper ----------------

    /// <summary>A game with a monster that kills a level 1 player within seconds.</summary>
    static Game DeathGame(int seed = 3)
    {
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "dragon", Name = "Dragon", Hitpoints = 100000, MaxHit = 500, AttackLevel = 99, AttackSeconds = 1 });
        return new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(seed));
    }

    static void Die(Game g)
    {
        string why;
        Check(g.StartCombat("dragon", out why), "fight the dragon: " + why);
        g.Tick(60);
        Check(g.IsIdle, "died");
    }

    static void ReaperTakesGear()
    {
        var g = DeathGame();
        foreach (var id in new[] { "bronze_sword", "bronze_helmet", "bronze_shield" }) { g.State.Bank.Add(id, 1); Check(g.Equip(id), "wear " + id); }
        ReaperVisit? came = null;
        g.ReaperCame += v => came = v;
        Die(g);
        Check(came == ReaperVisit.Awaits && Reaper.Awaits(g.State), "he came and waits");
        Check(g.ReaperChoices().Count == 3, "he'll take any of the 3 pieces worn: " + g.ReaperChoices().Count);
        string why;
        Check(!g.StartCombat("dragon", out why) && why.Contains("Reaper"), "no fighting while he waits: " + why);
        Check(g.CanStartSkill("woodcutting", "tree_normal") == null, "skilling still works");
        Check(g.GiveToReaper("bronze_platebody") != null, "only what you wore");
        Check(g.GiveToReaper("bronze_sword") == null, "give him the sword");
        Check(!Reaper.Awaits(g.State) && g.State.Reaper.Keep["bronze_sword"] == 1, "the sword is in his Keep");
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == null && g.State.Bank.Count("bronze_sword") == 0, "and gone from you");
        Check(Gear.Worn(g.State, EquipSlot.Head) == "bronze_helmet", "the rest stays worn");
        Check(g.StartCombat("dragon", out why), "fighting opens again: " + why);
        Check(g.State.Stats.Get(Stat.ReaperTaken) == 1 && !Reaper.Marked(g.State), "counted, and no Mark");

        // An item taken off after death (into the bank) can still be given.
        var g2 = DeathGame();
        g2.State.Bank.Add("bronze_helmet", 1);
        g2.Equip("bronze_helmet");
        Die(g2);
        g2.Unequip(EquipSlot.Head);
        Check(g2.GiveToReaper("bronze_helmet") == null && g2.State.Bank.Count("bronze_helmet") == 0, "taken from the bank");
    }

    static void ReaperKeepToll()
    {
        var item = content.Item("bronze_platebody");
        Check(Reaper.Toll(item) == Math.Max(GameRules.ReaperTollMin, (long)Math.Ceiling(item.SellValue * GameRules.ReaperTollShare)), "toll is a share of the value");
        Check(Reaper.Toll(content.Item("log_normal")) == GameRules.ReaperTollMin, "never below the minimum");
        var g = DeathGame();
        g.State.Bank.Add("bronze_platebody", 1);
        g.Equip("bronze_platebody");
        Die(g);
        g.GiveToReaper("bronze_platebody");
        long toll = Reaper.Toll(item);
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        Check(g.ReclaimFromReaper("bronze_platebody") != null, "no coins, no toll");
        g.State.Bank.Add(ItemIds.Coins, toll);
        double gained = g.State.Stats.Get(Stat.ItemGained("bronze_platebody"));
        Check(g.ReclaimFromReaper("bronze_platebody") == null, "pay the toll");
        Check(g.State.Coins == 0 && g.State.Bank.Count("bronze_platebody") == 1 && g.State.Reaper.Keep.Count == 0, "coins for the item");
        Check(g.State.Stats.Get(Stat.ItemGained("bronze_platebody")) == gained, "a return, not a new find");
        Check(g.State.Stats.Get(Stat.ReaperTolls) == 1 && g.State.Stats.Get(Stat.ReaperCoins) == toll, "counted");
        Check(g.ReclaimFromReaper("bronze_platebody") != null, "nothing left to buy back");
    }

    static void ReaperMark()
    {
        var g = DeathGame();
        ReaperVisit? came = null;
        g.ReaperCame += v => came = v;
        Die(g);
        Check(came == ReaperVisit.Mark && !Reaper.Awaits(g.State), "nothing worn: no waiting, a Mark");
        Check(g.State.Reaper.MarkSeconds == GameRules.ReaperMarkSeconds, "for the full time");
        Check(Reaper.XpMultiplier(g.Content, g.State, SkillIds.Melee) == 1 - GameRules.ReaperMarkXpCut
            && Reaper.XpMultiplier(g.Content, g.State, SkillIds.Hitpoints) < 1, "combat XP is cut");
        Check(Reaper.XpMultiplier(g.Content, g.State, "woodcutting") == 1, "skilling XP isn't");
        double before = g.State.Skill(SkillIds.Melee).Xp;
        g.AddXp(SkillIds.Melee, 100);
        Check(Math.Abs(g.State.Skill(SkillIds.Melee).Xp - before - 100 * (1 - GameRules.ReaperMarkXpCut)) < 1e-6, "half the xp");
        Check(g.State.Stats.Get(Stat.ReaperXpLost) > 0, "the lost xp is counted");

        // Only fighting runs it down.
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(300);
        Check(g.State.Reaper.MarkSeconds == GameRules.ReaperMarkSeconds, "skilling doesn't run it down");
        var dummy = g.Content.MonsterList[0];
        Check(g.StartCombat(dummy.Id, out why), "fight: " + why);
        g.Tick(100);
        Check(Math.Abs(g.State.Reaper.MarkSeconds - (GameRules.ReaperMarkSeconds - 100)) < 1e-6, "fighting does: " + g.State.Reaper.MarkSeconds);
        g.Tick(GameRules.ReaperMarkSeconds);
        Check(!Reaper.Marked(g.State) && Reaper.XpMultiplier(g.Content, g.State, SkillIds.Melee) == 1, "it runs out");
    }

    static void ReaperOfferGone()
    {
        var g = DeathGame();
        g.State.Bank.Add("bronze_sword", 1);
        g.Equip("bronze_sword");
        Die(g);
        Check(g.AcceptReaperMark() != null, "no Mark while he can still take the sword");
        g.Unequip(EquipSlot.Weapon);
        g.State.Bank.Take("bronze_sword", 1); // sold since
        Check(g.ReaperChoices().Count == 0, "nothing left to give");
        Check(g.AcceptReaperMark() == null && !Reaper.Awaits(g.State) && Reaper.Marked(g.State), "he settles for the Mark");
    }

    static void ReaperSavedAndOffline()
    {
        var g = DeathGame();
        g.State.Bank.Add("bronze_sword", 1);
        g.State.Bank.Add("bronze_helmet", 1);
        g.Equip("bronze_sword");
        string why;
        g.StartCombat("dragon", out why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(r.ReaperAwaits && r.HasAnything && Reaper.Awaits(g.State), "an offline death leaves him waiting");
        Check(g.State.Reaper.ArrivedUtc < DateTime.UtcNow.AddMinutes(-50), "arrived on the simulated clock (early in the absence)");
        g.GiveToReaper("bronze_sword");
        g.State.Reaper.MarkSeconds = 123;
        g.State.Reaper.Offer.Add("bronze_helmet");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Reaper.Offer.Count == 1 && back.Reaper.Offer[0] == "bronze_helmet", "offer saved");
        Check(back.Reaper.Keep["bronze_sword"] == 1 && Math.Abs(back.Reaper.MarkSeconds - 123) < 1e-9, "keep and Mark saved");
        Check(Math.Abs((back.Reaper.ArrivedUtc - g.State.Reaper.ArrivedUtc).TotalSeconds) < 1, "arrival saved");

        // No gear offline: the report says he left his Mark.
        var g2 = DeathGame();
        g2.StartCombat("dragon", out why);
        var r2 = OfflineProgress.Apply(g2, 3600);
        Check(!r2.ReaperAwaits && r2.ReaperMarks == 1, "the Mark is in the report");
    }

    static void DevInstantDeaths()
    {
        // In a fight: the real death (the Reaper, HP refilled, the fight stopped with the monster's name).
        var g = NewGame();
        g.State.Bank.Add("bronze_sword", 1);
        g.Equip("bronze_sword");
        string why, stop = null;
        g.ActionChanged += r => stop = r;
        Check(g.StartCombat(content.MonsterList[0].Id, out why), "fight: " + why);
        g.State.PlayerHp = 1;
        g.DevDie();
        Check(g.IsIdle && stop != null && stop.Contains("defeated") && Reaper.Awaits(g.State), "died in the fight: " + stop);
        Check(g.State.Stats.Get(Stat.Deaths) == 1 && g.State.PlayerHp == PlayerHealth.Max(g.State), "counted, HP refilled");
        // Out of a fight, with nothing on: the Mark.
        var idle = NewGame();
        idle.DevDie();
        Check(Reaper.Marked(idle.State) && idle.State.Stats.Get(Stat.Deaths) == 1, "dropped dead while idle: the Mark");

        // Stature: only while thieving; a knockout with the long stun, Stature refilled, the action carries on.
        var t = NewGame();
        Check(t.DevStatureKnockOut() != null, "not thieving: refused");
        var mark = content.Skill("thieving").Nodes[0];
        Check(t.StartSkill("thieving", mark.Id, out why), "pickpocket: " + why);
        bool knocked = false;
        t.ActionCompleted += info => knocked |= info.KnockedOut;
        Check(t.DevStatureKnockOut() == null && knocked, "knocked out");
        var sa = (SkillAction)t.CurrentAction;
        Check(sa.KnockedOut && Math.Abs(sa.StunLeft - GameRules.KnockoutStunSeconds) < 1e-9, "the knockout stun: " + sa.StunLeft);
        Check(t.State.Stats.Get(Stat.KnockedOut) == 1 && t.State.PlayerStature == PlayerStature.Max(t.State), "counted, Stature refilled");
        Check(!Reaper.Awaits(t.State) && !Reaper.Marked(t.State) && t.State.Stats.Get(Stat.Deaths) == 0, "no Reaper for a knockout");
    }
}
