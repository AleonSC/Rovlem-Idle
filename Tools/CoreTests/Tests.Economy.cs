using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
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

    static void Selling()
    {
        var g = NewGame();
        g.State.Bank.Add("log_oak", 10);
        g.State.Bank.Add("shrimp", 2);
        g.State.FoodItemId = "shrimp";
        int oak = content.Item("log_oak").SellValue;
        Check(g.SellItem("log_oak", 4) == 4 * oak && g.State.Bank.Count("coins") == 4 * oak && g.State.Bank.Count("log_oak") == 6, "sell 4 oak");
        Check(g.SellItem("log_oak", 100) == 6 * oak && !g.State.Bank.Has("log_oak"), "sell more than owned sells all");
        Check(g.SellItem("coins", 5) == 0, "coins can't be sold");
        g.SellItem("shrimp", 2);
        Check(g.State.FoodItemId == null, "selling all food clears food choice");
        Check(History.CoinsEarned(g.State) == 10 * oak + 2 * content.Item("shrimp").SellValue, "sales counted once in coins earned: " + History.CoinsEarned(g.State));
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
        f.Tick(3.1);
        Check(f.State.Stats.Get(Stat.WishOrbsFound) >= 1, "combat finds orbs");

        // Unlucky: none.
        var n = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 });
        n.StartSkill("woodcutting", "tree_normal", out why);
        n.Tick(60);
        Check(n.State.Stats.Get(Stat.WishOrbsFound) == 0, "very rare: none in a minute of bad luck");
    }

    static void ShopBuy()
    {
        var g = NewGame();
        string why;
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why.Contains("level 10"), "bronze needs level 10: " + why);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(10);
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why.StartsWith("Need"), "no coins: " + why);
        g.State.Bank.Add(ItemIds.Coins, 1000000);
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why == "Need 25 more Bronze Bars", "tools need bars too: " + why);
        Check(Format.Plural("Bronze Bar", 1) == "Bronze Bar" && Format.Plural("Lockpicks", 4) == "Lockpicks" && Format.Plural("Potato", 2) == "Potatoes", "plurals");
        g.State.Bank.Add("bar_bronze", 27);
        g.State.Bank.Add("bar_iron", 100);
        Check(!g.Buy("woodcutting_tool_iron", out why) && why.Contains("Bronze"), "tiers in order: " + why);
        Check(g.Buy("woodcutting_tool_bronze", out why), "bronze: " + why);
        Check(g.State.Coins == 1000000 - 500 && g.State.Bank.Count("bar_bronze") == 2, "coins and bars spent");
        Check(content.IsMaterial("bar_bronze") && content.IsMaterial("ore_tin") && content.IsMaterial("log_normal") && content.IsMaterial("feather") && !content.IsMaterial("copper_sword"), "materials: bars, ores, logs and feathers (Crafting); not gear");
        Check(!g.Buy("woodcutting_tool_bronze", out why) && why == "Owned", "one-off");
        Check(!g.Buy("woodcutting_tool_iron", out why) && why.Contains("level 20"), "level gate: " + why);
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
        g.State.Bank.Add("bar_bronze", 500);
        g.State.Bank.Add("bar_iron", 500);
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

        // 3.25 s chops at 3.78x: each of the 3 swings on their own at 1.26x (2.58 s), so 16 each in 41.27 s, 48 in all
        int done = 0;
        g.ActionCompleted += info => done++;
        g.Tick(16 * 3.25 / 1.26 + 0.001); // float slack on the last chop
        Check(done == 48, "48 chops at 3.78x, got " + done);
    }

    static void ShopToolsAndWorkersMax()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 100000000);
        foreach (var m in new[] { "bronze", "iron", "steel", "duskite", "starsteel" }) g.State.Bank.Add("bar_" + m, 800);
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

    /// <summary>What the shop's cards say: each supply's sentence, and "speed now / with it" as buying it then makes it.</summary>
    static void ShopCards()
    {
        foreach (var it in content.ItemList)
            if (Supplies.Is(it)) Check(Supplies.Describe(content, it).Length > 0, it.Id + " says what it is for");
        Check(!Supplies.Is(content.Item("training_sword")) && !Supplies.Is(content.Item("bar_iron")), "supplies: sold in the shop, and not worn");
        string hen = Supplies.Describe(content, content.Item("hen"));
        Check(hen == "Lives in a small pen and eats potatoes. Gives 20 feathers and 4 eggs at each harvest.", "the hen's card: " + hen);
        string sheep = Supplies.Describe(content, content.Item("sheep"));
        Check(sheep.Contains(" wool") && !sheep.Contains("wools"), "wool isn't counted by the piece: " + sheep);

        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 100000000);
        foreach (var m in new[] { "bronze", "iron", "steel", "duskite", "starsteel" }) g.State.Bank.Add("bar_" + m, 800);
        foreach (var skill in new[] { "woodcutting", "cooking", Cartography.SkillId })
        {
            g.State.Skill(skill).Xp = XpTable.XpForLevel(99);
            foreach (var u in content.UpgradeList)
            {
                if (u.SkillId != skill || g.CanBuy(u.Id) != null) continue;
                var with = g.Boosts(skill).With(u);
                string why;
                Check(g.Buy(u.Id, out why), "buy " + u.Id + ": " + why);
                var now = g.Boosts(skill);
                Check(Math.Abs(now.OwnSpeed - with.OwnSpeed) < 1e-9 && now.Workers == with.Workers && Math.Abs(now.KeepChance - with.KeepChance) < 1e-9
                    && Math.Abs(now.ExtraChance - with.ExtraChance) < 1e-9 && Math.Abs(now.ExploreCut - with.ExploreCut) < 1e-9, u.Id + ": the card's \"with it\" is what buying it gives");
            }
        }
        Check(Math.Abs(g.Boosts("cooking").OwnSpeed * g.Boosts("cooking").WorkerPower - g.Boosts("cooking").SpeedMultiplier) < 1e-9, "own speed x crew = the whole boost");
    }

    /// <summary>Hired workers add items only: XP and proficiency per hour stay what you'd get alone, items grow with the crew.</summary>
    static void WorkersGiveNoXp()
    {
        Func<int, Game> run = workers =>
        {
            var g = NewGame();
            g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(90);
            for (int n = 2; n <= workers; n++) g.State.Upgrades["woodcutting_worker" + n] = 1;
            string why;
            Check(g.StartSkill("woodcutting", "tree_normal", out why), "start: " + why);
            g.Tick(3600);
            return g;
        };
        var solo = run(1);
        var crew = run(5);
        var node = content.Skill("woodcutting").Node("tree_normal");
        Check(Math.Abs(crew.XpShare(node) - 0.2) < 1e-9 && Math.Abs(crew.XpPerAction(node) - node.Xp / 5) < 1e-9, "5 workers: a fifth of the XP per action");
        double soloXp = solo.State.Skill("woodcutting").Xp - XpTable.XpForLevel(90), crewXp = crew.State.Skill("woodcutting").Xp - XpTable.XpForLevel(90);
        Check(Math.Abs(crewXp - soloXp) <= node.Xp, "same XP per hour with or without workers: " + soloXp + " vs " + crewXp);
        double soloM = solo.State.Skill("woodcutting").GetProficiencyXp(node.Id), crewM = crew.State.Skill("woodcutting").GetProficiencyXp(node.Id);
        Check(Math.Abs(crewM - soloM) <= node.ProficiencyXpPerAction * 2, "same proficiency XP per hour: " + soloM + " vs " + crewM);
        long soloLogs = solo.State.Bank.Count("log_normal"), crewLogs = crew.State.Bank.Count("log_normal");
        Check(crewLogs > soloLogs * 4.5, "five times the logs: " + soloLogs + " vs " + crewLogs);

        // Your own swings give all of the node's XP, a worker's none.
        crew.ActionCompleted += i => Check(i.Xp == (i.Member == 0 ? node.Xp : 0), "member " + i.Member + " gives " + i.Xp + " xp");
        crew.Tick(60);

        // Clicking pushes your own swing, so it's worth as much XP whatever the crew.
        Func<int, double> clicked = workers =>
        {
            var g = run(workers);
            double was = g.State.Skill("woodcutting").Xp;
            for (int i = 0; i < 2400; i++) { g.ActiveClick(); g.Tick(0.25); }
            return g.State.Skill("woodcutting").Xp - was;
        };
        double aloneClicks = clicked(1), crewClicks = clicked(5);
        Check(aloneClicks > (soloXp / 6) * 2 && Math.Abs(crewClicks - aloneClicks) <= node.Xp * 2, "clicks give the same XP with a crew: " + aloneClicks + " vs " + crewClicks);
    }

    static void ShopProcessingUpgrades()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 100000000);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(30);
        string why;
        Check(content.Upgrade("woodcutting_thrift") == null && content.Upgrade("woodcutting_surplus") == null, "gathering has no thrift/surplus");
        var node = content.Skill("smithing").Nodes[0];
        double baseDouble = g.ExtraChance(node); // proficiency's own
        Check(g.KeepChance(node) == 0 && Math.Abs(baseDouble - Proficiency.ExtraChance(1)) < 1e-9, "only proficiency's chances without upgrades");
        for (int i = 0; i < 10; i++) g.Buy("smithing_thrift", out why);
        for (int i = 0; i < 10; i++) g.Buy("smithing_surplus", out why);
        Check(g.State.UpgradeLevel("smithing_thrift") == 10 && g.State.UpgradeLevel("smithing_surplus") == 10, "both maxed");
        Check(Math.Abs(g.KeepChance(node) - 0.20) < 1e-9 && Math.Abs(g.ExtraChance(node) - baseDouble - 0.25) < 1e-9, "thrift 20% keep, surplus 25% double");
        Check(g.KeepChance(content.Skill("mining").Nodes[0]) == 0, "gathering nodes never keep inputs");

        // 2000 smelts: about 20% keep their ore (proficiency's keep only starts at 50) and at least 25% double
        // (proficiency adds its own 0.5% per level as it grows).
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

    static void CosmeticsRules()
    {
        var g = NewGame();
        foreach (CosmeticSlot slot in Enum.GetValues(typeof(CosmeticSlot)))
        {
            var def = g.EquippedCosmetic(slot);
            Check(def != null && def.IsDefault && g.OwnsCosmetic(def.Id), slot + ": default equipped and owned");
        }
        string why;
        Check(!g.EquipCosmetic("frame_iron"), "can't equip what you don't own");
        Check(!g.BuyCosmetic("frame_iron", out why) && why.StartsWith("Need"), "too poor: " + why);
        Check(g.CanBuyCosmetic("frame_plain") == "Owned", "default is owned");

        g.State.Bank.Add(ItemIds.Coins, 110000);
        Check(g.BuyCosmetic("frame_iron", out why), "buy: " + why);
        Check(g.State.Coins == 10000, "cost taken: " + g.State.Coins);
        Check(g.State.Stats.Get(Stat.CoinsSpent) == 100000 && g.State.Stats.Get(Stat.CosmeticBought("frame_iron")) == 1, "counted in stats");
        Check(g.CanBuyCosmetic("frame_iron") == "Owned", "no double buy");
        foreach (CosmeticSlot cs in System.Enum.GetValues(typeof(CosmeticSlot)))
            foreach (var cd in g.Content.CosmeticsFor(cs))
                Check(g.CanBuyCosmeticNow(cd.Id) == (g.CanBuyCosmetic(cd.Id) == null), cd.Id + ": bool and reason checks agree");
        Check(g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_plain", "buying doesn't equip");

        int changes = 0;
        g.CosmeticsChanged += c => changes++;
        Check(g.EquipCosmetic("frame_iron") && g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_iron", "equip");
        Check(g.EquippedCosmetic(CosmeticSlot.Theme).IsDefault, "other slot untouched");
        Check(g.EquipCosmetic("frame_plain") && !g.State.Cosmetics.Equipped.ContainsKey(CosmeticSlot.Frame), "default clears the slot");
        Check(g.UnlockCosmetic("frame_gilded") && !g.UnlockCosmetic("frame_gilded"), "grant once");
        Check(g.EquipCosmetic("frame_gilded") && g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_gilded", "equip granted");
        Check(changes == 4, "change events: " + changes);
        g.UnlockCosmetic("bg_night_sky");
        Check(g.EquipCosmetic("bg_night_sky"), "equip a background");
        Check(g.EquippedCosmetic(CosmeticSlot.Background).Id == "bg_night_sky" && g.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_gilded", "each slot keeps its own");
        Check(!g.EquipCosmetic("bg_embers"), "can't equip an unowned background");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        g.UnlockCosmetic("cursor_comet");
        Check(g.EquipCosmetic("cursor_comet") && g.EquippedCosmetic(CosmeticSlot.Cursor).Id == "cursor_comet", "equip a cursor");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Cosmetics.Equipped[CosmeticSlot.Cursor] == "cursor_comet", "cursor saved");
        Check(back.Cosmetics.Equipped[CosmeticSlot.Background] == "bg_night_sky", "background saved");
    }

    static void CosmeticsSave()
    {
        var g = NewGame();
        g.UnlockCosmetic("frame_iron");
        g.EquipCosmetic("frame_iron");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Cosmetics.Owned.Contains("frame_iron") && s.Cosmetics.Equipped[CosmeticSlot.Frame] == "frame_iron", "round trip");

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

    static void ThemeColorRules()
    {
        var g = NewGame();
        ThemePick pick;
        foreach (var part in ThemeColors.Parts) Check(!g.ThemeColor(part, out pick), part + ": default colours at first");
        Check(g.SetThemeColor(ThemePart.Accent, new ThemePick(5, 3)) && g.ThemeColor(ThemePart.Accent, out pick) && pick.Hue == 5 && pick.Sat == 3, "pick a colour, free");
        Check(g.State.Coins == 0, "costs nothing");
        Check(!g.SetThemeColor(ThemePart.Text, new ThemePick(ThemeColors.Hues, 1)) && !g.SetThemeColor(ThemePart.Text, new ThemePick(0, ThemeColors.Sats + 1))
              && !g.ThemeColor(ThemePart.Text, out pick), "off the wheel is refused");
        Check(new ThemePick(7, 0).Hue == 0, "the grey centre has no hue");
        Check(ThemeColors.OnRing(2, 1).Ring == 1 && new ThemePick(2, 1).Ring == 1 && new ThemePick(2, ThemeColors.Sats).Ring == ThemeColors.Rings,
              "bar steps sit on the nearest ring, never the grey centre");
        Check(g.SetThemeColor(ThemePart.Background, new ThemePick(0, 0)), "grey centre");

        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Cosmetics.Colors.Count == 2 && back.Cosmetics.Colors[ThemePart.Accent].Equals(new ThemePick(5, 3))
              && back.Cosmetics.Colors[ThemePart.Background].Equals(new ThemePick(0, 0)), "saved");

        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d["themeColors"] = new Dictionary<string, object> { { "Accent", "h99r1" }, { "Text", "nope" }, { "Glow", "h01r1" }, { "Background", 4L } };
        Check(SaveSerializer.FromJson(Json.Write(d)).Cosmetics.Colors.Count == 0, "bad picks are dropped");
        d["themeColors"] = new Dictionary<string, object> { { "Accent", "h05r3" }, { "Text", "h02r9" } };
        var old = SaveSerializer.FromJson(Json.Write(d)).Cosmetics.Colors;
        Check(old.Count == 1 && old[ThemePart.Accent].Equals(ThemeColors.OnRing(5, 3)), "old ring picks load as their step");

        // Borders: its classes come after Background's, so they win; unset, Background's borders apply.
        var uss = ThemeColors.Uss();
        Check(uss.IndexOf("." + ThemeColors.ClassFor(ThemePart.Borders, new ThemePick(0, 0))) > uss.LastIndexOf(".tc-background-"), "Borders after Background");
        foreach (var kv in ThemeColors.Variables(ThemePart.Borders, new ThemePick(3, 2)))
        {
            bool inBg = false;
            foreach (var b in ThemeColors.Variables(ThemePart.Background, new ThemePick(3, 2))) inBg |= b.Key == kv.Key;
            Check(inBg, kv.Key + " is set by Background too, so unset Borders follow it");
        }

        var frost = ThemeColors.Preset("frost");
        g.ApplyThemePreset(frost);
        foreach (var part in ThemeColors.Parts) Check(g.ThemeColor(part, out pick) && pick.Equals(frost.Of(part)), "preset sets " + part);
        g.ResetThemeColors();
        Check(!g.ThemeColor(ThemePart.Accent, out pick) && !SaveSerializer.ToJson(g.State).Contains("themeColors"), "reset to the default");

        // Every cell has its own class and keeps contrast: text on panels, dark text on the accent.
        var seen = new HashSet<string>();
        foreach (var part in ThemeColors.Parts)
            for (int sat = 0; sat <= ThemeColors.Sats; sat++)
                for (int hue = 0; hue < ThemeColors.Hues; hue++)
                    seen.Add(ThemeColors.ClassFor(part, new ThemePick(hue, sat)));
        Check(seen.Count == ThemeColors.Parts.Length * (ThemeColors.Hues * ThemeColors.Sats + 1), "one class per step: " + seen.Count);
        for (int hue = 0; hue < ThemeColors.Hues; hue++)
        {
            var p = new ThemePick(hue, ThemeColors.Sats);
            float r, gg, b, r2, g2, b2;
            ThemeColors.MainColor(ThemePart.Text, p, out r, out gg, out b);
            ThemeColors.MainColor(ThemePart.Background, p, out r2, out g2, out b2);
            Check(Contrast(r, gg, b, r2, g2, b2) >= 7, "text on panels, hue " + hue);
            ThemeColors.MainColor(ThemePart.Accent, p, out r, out gg, out b);
            Check(Contrast(r, gg, b, r2, g2, b2) >= 4.5, "accent on panels, hue " + hue);
        }
    }

    static double Contrast(float r1, float g1, float b1, float r2, float g2, float b2)
    {
        Func<float, double> lin = c => c <= 0.04045 ? c / 12.92 : Math.Pow((c + 0.055) / 1.055, 2.4);
        double l1 = 0.2126 * lin(r1) + 0.7152 * lin(g1) + 0.0722 * lin(b1), l2 = 0.2126 * lin(r2) + 0.7152 * lin(g2) + 0.0722 * lin(b2);
        return (Math.Max(l1, l2) + 0.05) / (Math.Min(l1, l2) + 0.05);
    }

    static void FreeThemesMigration()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 7);
        var e = Json.ParseObject(SaveSerializer.ToJson(g.State));
        e["version"] = 16L;
        e["cosmetics"] = new Dictionary<string, object> {
            { "owned", new List<object> { "theme_ember", "theme_frost", "frame_iron" } },
            { "equipped", new Dictionary<string, object> { { "Theme", "theme_frost" }, { "Frame", "frame_iron" } } } };
        var v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
        Check(v.State.Coins == 100007, "each paid theme refunded: " + v.State.Coins);
        Check(!v.State.Cosmetics.Owned.Contains("theme_ember") && v.State.Cosmetics.Owned.Contains("frame_iron"), "old themes leave, the rest stay");
        Check(v.EquippedCosmetic(CosmeticSlot.Theme).IsDefault && v.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_iron", "equips");
        ThemePick pick;
        Check(v.ThemeColor(ThemePart.Accent, out pick) && pick.Equals(ThemeColors.Preset("frost").Accent), "the worn theme becomes its colours");

        e = Json.ParseObject(SaveSerializer.ToJson(NewGame().State));
        e["version"] = 16L;
        e["cosmetics"] = new Dictionary<string, object> { { "owned", new List<object> { "theme_grove" } }, { "equipped", new Dictionary<string, object>() } };
        v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
        Check(v.State.Coins == 50000 && !v.ThemeColor(ThemePart.Accent, out pick), "owned but not worn: refund only");
    }

    static void ButtonLooksMigration()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 7);
        var e = Json.ParseObject(SaveSerializer.ToJson(g.State));
        e["version"] = 26L;
        e["cosmetics"] = new Dictionary<string, object> {
            { "owned", new List<object> { "button_gilded", "button_neon_trail", "frame_iron" } },
            { "equipped", new Dictionary<string, object> { { "Button", "button_gilded" }, { "Frame", "frame_iron" } } } };
        var v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
        Check(v.State.Coins == 250007, "each button look refunded at its price: " + v.State.Coins);
        Check(v.State.Cosmetics.Owned.Count == 1 && v.EquippedCosmetic(CosmeticSlot.Frame).Id == "frame_iron", "other cosmetics stay");
        Check(v.State.Cosmetics.Equipped.Count == 1, "no button look stays equipped");

        // Outfits and look weapons were free until v27: what was worn stays yours, the rest is bought.
        e = Json.ParseObject(SaveSerializer.ToJson(NewGame().State));
        e["version"] = 26L;
        e.Remove("cosmetics");
        e["outfit"] = "pirate";
        e["lookWeapon"] = "blade";
        v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
        Check(v.OutfitOf().Id == "pirate" && v.WeaponOf().Id == "blade" && v.OwnsCosmetic("outfit_pirate") && v.OwnsCosmetic("weapon_blade"), "the worn outfit and weapon are kept");
        Check(v.State.Cosmetics.Owned.Count == 2 && !v.OwnsCosmetic("outfit_knight"), "the others are locked");
    }

    static void ThemeColorsUss()
    {
        string want = ThemeColors.Uss();
        if (updateTheme) File.WriteAllText(ThemeColors.UssFile, want);
        Check(File.Exists(ThemeColors.UssFile) && File.ReadAllText(ThemeColors.UssFile) == want,
            ThemeColors.UssFile + " is out of date: run Tools/CoreTests/run.sh --update-theme and commit it");
        Check(StyleOrder().Contains("theme-colors"), "named in Styles/order.txt");
    }

    static void CharacterLookRules()
    {
        var g = NewGame();
        foreach (var part in CharacterLooks.Parts)
        {
            Check(g.LookOf(part) == CharacterLooks.Default(part), part + " starts at its default");
            var ids = new HashSet<string>();
            foreach (var o in CharacterLooks.Options(part))
                Check(ids.Add(o.Id) && o.Hex.Length == 7 && o.Hex[0] == '#', part + " option " + o.Id + ": unique id, #rrggbb");
        }
        Check(CharacterLooks.Parts.Length == Enum.GetValues(typeof(LookPart)).Length, "every part listed");
        Check(g.SetLook(LookPart.Tunic, "navy") && g.LookOf(LookPart.Tunic).Id == "navy", "pick a tunic");
        Check(!g.SetLook(LookPart.Tunic, "nope") && g.LookOf(LookPart.Tunic).Id == "navy", "unknown id refused");
        Check(g.SetLook(LookPart.Skin, "umber"), "pick a skin");
        Check(g.SetLook(LookPart.Helm, "steel") && !g.State.Look.Picked.ContainsKey(LookPart.Helm), "the default isn't stored");

        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Look.Picked[LookPart.Tunic] == "navy" && s.Look.Picked[LookPart.Skin] == "umber" && s.Look.Picked.Count == 2, "round trip");

        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d["look"] = new Dictionary<string, object> { { "Tunic", "gone" }, { "Nonsense", "navy" }, { "Skin", 5L } };
        var bad = new Game(content, SaveSerializer.FromJson(Json.Write(d)), new SystemRng(1));
        Check(bad.LookOf(LookPart.Tunic) == CharacterLooks.Default(LookPart.Tunic) && bad.LookOf(LookPart.Skin) == CharacterLooks.Default(LookPart.Skin), "bad data falls back");
        d.Remove("look");
        var old = new Game(content, SaveSerializer.FromJson(Json.Write(d)), new SystemRng(1));
        Check(old.State.Look.Picked.Count == 0, "older saves load with defaults");

        g.ResetLook();
        Check(g.LookOf(LookPart.Tunic) == CharacterLooks.Default(LookPart.Tunic) && g.State.Look.Picked.Count == 0, "reset");

        // Outfits and weapons are cosmetics: locked until bought in the shop (the defaults and empty hands are free).
        Check(!g.SetOutfit("robe") && !g.SetWeapon("bow") && !g.EquipCosmetic("outfit_robe"), "outfits and weapons start locked");
        string why;
        var robe = content.Cosmetic("outfit_robe");
        Check(!g.BuyCosmetic(robe.Id, out why), "not without coins");
        g.State.Bank.Add(ItemIds.Coins, robe.Cost);
        Check(g.BuyCosmetic(robe.Id, out why) && g.State.Coins == 0 && g.OutfitOf() == CharacterLooks.Outfits[0], "bought, not put on");
        Check(g.EquipCosmetic(robe.Id) && g.OutfitOf().Id == "robe" && g.EquippedCosmetic(CosmeticSlot.Outfit) == robe && !g.State.Cosmetics.Equipped.ContainsKey(CosmeticSlot.Outfit), "worn through the look");
        Check(g.EquipCosmetic("outfit_adventurer") && g.EquippedCosmetic(CosmeticSlot.Outfit).IsDefault, "back to the default");
        Check(g.CanBuyCosmetic("weapon_none") == "Owned" && g.CanBuyCosmetic("outfit_gravecloth") != null, "empty hands are free, Gravecloth is the Hall's");
        foreach (var c in content.CosmeticList)
            if (CosmeticDef.IsLook(c.Slot)) { Check(c.IsDefault || c.Free || c.HallOnly || c.SlayerOnly || c.Cost > 0, c.Id + " has a price"); if (c.Cost > 0) g.UnlockCosmetic(c.Id); }

        // Outfits: unique ids, the first is the default, colours kept, saved, bad data falls back, Reset clears it.
        var outfitIds = new HashSet<string>();
        foreach (var o in CharacterLooks.Outfits)
            Check(outfitIds.Add(o.Id) && (o.IsMastery || Shows(o, LookPart.Tunic) || Shows(o, LookPart.Glow)), "outfit " + o.Id + ": unique, shows a tunic (or glow)");
        foreach (var id in new[] { "knight", "gravecloth", "circuit", "sentinel", "mastery_arcana", "mastery_thieving", "mastery_melee", "mastery_slayer" }) // gauntlets, bone hands, gloves: no skin to colour
            Check(!Shows(CharacterLooks.FindOutfit(id), LookPart.Skin), "outfit " + id + " covers the skin");
        Check(Array.FindAll(CharacterLooks.Outfits, o => Shows(o, LookPart.Skin)).Length == CharacterLooks.Outfits.Length - 8, "the others show some");
        Check(CharacterLooks.Outfits[0].Id == "adventurer", "the default outfit is the art as drawn");
        Check(g.OutfitOf() == CharacterLooks.Outfits[0], "starts in the default outfit");
        g.SetLook(LookPart.Skin, "umber");
        Check(g.SetOutfit("robe") && g.OutfitOf().Id == "robe" && g.LookOf(LookPart.Skin).Id == "umber", "wear a robe, colours kept");
        Check(!g.State.Look.Shows(LookPart.Helm), "a hood hides the helm");
        Check(!g.SetOutfit("nope") && g.OutfitOf().Id == "robe", "unknown outfit refused");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Look.Outfit == "robe", "outfit round trip");
        var od = Json.ParseObject(SaveSerializer.ToJson(g.State));
        od["outfit"] = "gone";
        Check(new Game(content, SaveSerializer.FromJson(Json.Write(od)), new SystemRng(1)).OutfitOf() == CharacterLooks.Outfits[0], "unknown saved outfit falls back");
        Check(g.SetOutfit("adventurer") && g.State.Look.Outfit == null, "the default outfit isn't stored");
        g.SetOutfit("wizard");
        g.ResetLook();
        Check(g.OutfitOf() == CharacterLooks.Outfits[0], "reset takes the outfit off too");

        // Look weapons: default sword, "none" is empty-handed, saved, unknown refused / falls back, Reset clears.
        var weaponIds = new HashSet<string>();
        foreach (var w in CharacterLooks.Weapons) Check(weaponIds.Add(w.Id), "weapon " + w.Id + " unique");
        Check(CharacterLooks.Weapons[0].Id == "sword" && g.WeaponOf() == CharacterLooks.Weapons[0], "starts with the sword");
        Check(g.SetWeapon("none") && g.WeaponOf().Id == "none", "unequip the look weapon");
        Check(!g.SetWeapon("nope") && g.WeaponOf().Id == "none", "unknown weapon refused");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Look.Weapon == "none", "weapon round trip");
        var wd = Json.ParseObject(SaveSerializer.ToJson(g.State));
        wd["lookWeapon"] = "gone";
        Check(new Game(content, SaveSerializer.FromJson(Json.Write(wd)), new SystemRng(1)).WeaponOf() == CharacterLooks.Weapons[0], "unknown saved weapon falls back");
        Check(g.SetWeapon("sword") && g.State.Look.Weapon == null, "the default weapon isn't stored");
        g.SetWeapon("bow");
        g.ResetLook();
        Check(g.WeaponOf() == CharacterLooks.Weapons[0], "reset puts the sword back");

        // Glow and Blade: glow shows only in circuit armour, the blade colour only with the blade; both saved.
        Check(!g.State.Look.Shows(LookPart.Glow) && !g.State.Look.Shows(LookPart.Blade), "no glow or blade colour by default");
        Check(g.SetOutfit("circuit") && g.State.Look.Shows(LookPart.Glow) && !g.State.Look.Shows(LookPart.Tunic), "circuit armour: glow, no tunic");
        Check(g.SetWeapon(CharacterLooks.BladeWeapon) && g.State.Look.Shows(LookPart.Blade), "the blade shows its colour");
        Check(g.SetLook(LookPart.Glow, "ember") && g.SetLook(LookPart.Blade, "crimson"), "pick glow and blade colours");
        var gs = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Look;
        Check((gs.Outfit == "circuit" && gs.Of(LookPart.Glow).Id == "ember" && gs.Of(LookPart.Blade).Id == "crimson"), "glow and blade round trip");
        g.ResetLook();
    }

    /// <summary>Whether the character in this whole outfit shows a colour.</summary>
    static bool Shows(Outfit o, LookPart part)
    {
        var look = new CharacterLook();
        look.Wear(o);
        return look.Shows(part);
    }

    static void OutfitMixRules()
    {
        var g = NewGame();
        Func<OutfitPart, string> worn = p => g.OutfitOf(p).Id;
        Check(!g.SetOutfit(OutfitPart.Head, "pirate") && !g.SetOutfit(OutfitPart.Head, "mastery_mining") && g.OutfitOf().Id == "adventurer", "a locked outfit's parts are locked too");
        foreach (var id in new[] { "outfit_pirate", "outfit_robe", "outfit_wizard", "outfit_knight", "outfit_circuit", "weapon_bow" }) g.UnlockCosmetic(id);

        // One part at a time over the rest; four of the same is that outfit, as if picked whole.
        Check(g.SetOutfit(OutfitPart.Head, "pirate") && worn(OutfitPart.Head) == "pirate" && worn(OutfitPart.Body) == "adventurer", "one part worn over the rest");
        Check(g.OutfitOf() == null && g.EquippedCosmetic(CosmeticSlot.Outfit) == null, "a mix is no outfit");
        Check(!g.SetOutfit(OutfitPart.Body, "nope") && worn(OutfitPart.Body) == "adventurer", "unknown outfit refused");
        foreach (var part in CharacterLooks.OutfitParts) Check(g.SetOutfit(part, "pirate"), part + " of the pirate");
        Check(g.OutfitOf().Id == "pirate" && g.State.Look.Mixed.Count == 0 && g.State.Look.Outfit == "pirate", "all four parts are the outfit");
        Check(CharacterLooks.OutfitParts.Length == Enum.GetValues(typeof(OutfitPart)).Length, "every part listed");

        // Robes: they cover the legs, and have none to give.
        Check(g.SetOutfit(OutfitPart.Body, "robe") && g.State.Look.Hidden(OutfitPart.Legs) && worn(OutfitPart.Legs) == "pirate", "a robe goes over the legs");
        Check(!g.SetOutfit(OutfitPart.Legs, "robe") && !g.SetOutfit(OutfitPart.Legs, "wizard"), "a robe's legs can't be worn");
        Check(g.SetOutfit(OutfitPart.Legs, "knight") && g.SetOutfit(OutfitPart.Body, "pirate") && worn(OutfitPart.Legs) == "knight", "legs picked under a robe show without it");
        g.SetOutfit(OutfitPart.Body, "robe");
        Check(g.SetOutfit(OutfitPart.Head, "robe") && g.SetOutfit(OutfitPart.Hands, "robe") && g.OutfitOf().Id == "robe", "head, body and hands of a robe are the robe");
        Check(g.SetOutfit(OutfitPart.Body, "wizard") && g.OutfitOf() == null && worn(OutfitPart.Legs) == "knight", "another robe is a mix");
        Check(g.SetOutfit("robe") && g.SetOutfit(OutfitPart.Body, "pirate") && worn(OutfitPart.Legs) == "adventurer", "a robe put on whole has the default trousers under it");
        Check(Array.FindAll(CharacterLooks.Outfits, o => o.Robed).Length == 9, "nine robes");

        // A colour's row shows while a visible part has it.
        g.SetOutfit("circuit");
        Check(!g.State.Look.Shows(LookPart.Tunic) && g.SetOutfit(OutfitPart.Body, "robe") && g.State.Look.Shows(LookPart.Tunic) && g.State.Look.Shows(LookPart.Glow), "a robe with a glowing helmet: tunic and glow");
        g.ResetLook();
        Check(g.State.Look.Shows(LookPart.Trousers) && g.SetOutfit(OutfitPart.Body, "robe") && g.State.Look.Shows(LookPart.Trousers) == CharacterLooks.FindOutfit("robe").Uses(OutfitPart.Body, LookPart.Trousers), "legs under a robe show no colour");

        // Saved, in the profile's portrait too; a gone outfit reads as the default.
        g.ResetLook();
        g.SetOutfit(OutfitPart.Head, "knight");
        g.SetOutfit(OutfitPart.Legs, "pirate");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Look;
        Check(back.Signature() == g.State.Look.Signature() && back.Worn(OutfitPart.Head).Id == "knight" && back.Worn(OutfitPart.Legs).Id == "pirate" && back.Worn(OutfitPart.Hands).Id == "adventurer", "a mix is saved");
        Check(CharacterLook.FromJson(g.State.Look.ToJson()).Signature() == back.Signature() && g.State.Look.Clone().Signature() == back.Signature(), "a profile's portrait copies it");
        var copy = g.State.Look.Clone();
        copy.Wear(OutfitPart.Head, CharacterLooks.Outfits[0]);
        Check(worn(OutfitPart.Head) == "knight" && copy.Signature() != back.Signature(), "a copy is its own, and the key follows each part");
        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d["outfitMix"] = new Dictionary<string, object> { { "Head", "gone" }, { "Tail", "pirate" }, { "Body", 5L }, { "Legs", "robe" } };
        d["lookHeld"] = "gone";
        var bad = SaveSerializer.FromJson(Json.Write(d)).Look;
        Check(bad.OutfitWorn() == CharacterLooks.Outfits[0] && bad.WeaponShown() == CharacterLooks.Weapons[0], "bad data falls back, a robe's legs too");
        Check(g.SetOutfit("knight") && g.OutfitOf().Id == "knight" && g.State.Look.Mixed.Count == 0, "a full set puts on all four");
        g.SetOutfit(OutfitPart.Hands, "pirate");
        g.ResetLook();
        Check(g.OutfitOf() == CharacterLooks.Outfits[0], "reset takes a mix off");

        // Weapons: a mastery outfit's tool while any part of it shows; putting on a part keeps the weapon in hand.
        foreach (var id in new[] { "mining", "fishing", SkillIds.Magic }) g.DevSetLevel(id, 99);
        g.SetWeapon("bow");
        Check(g.SetOutfit(OutfitPart.Head, "mastery_mining") && g.WeaponOf().Id == "bow", "one mastery part leaves the weapon as it is");
        Check(g.SetWeapon(CharacterLooks.ToolWeapon) && g.State.Look.WeaponName() == "Golden pickaxe" && g.State.Look.WeaponArt() == "tool_mining", "but its tool can be picked");
        Check(g.SetOutfit(OutfitPart.Hands, "mastery_fishing") && g.State.Look.HeldFrom().Id == "mastery_mining", "the tool stays while its helmet does");
        Check(g.State.Look.Bringing().Count == 2 && g.HoldFrom("mastery_fishing") && g.State.Look.WeaponName() == "Golden rod", "two outfits, two tools");
        back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Look;
        Check(back.WeaponArt() == "tool_fishing" && CharacterLook.FromJson(g.State.Look.ToJson()).WeaponArt() == "tool_fishing", "the tool is saved");
        Check(g.SetOutfit(OutfitPart.Hands, "pirate") && g.WeaponOf().Id == "bow" && !g.HoldFrom("mastery_fishing"), "a tool goes with its last part, the everyday weapon is back");
        Check(!g.HoldFrom("pirate") && !g.HoldFrom("nope"), "an everyday outfit has no tool");
        g.SetOutfit("mastery_mining");
        Check(g.WeaponOf().Id == CharacterLooks.ToolWeapon && g.SetOutfit(OutfitPart.Body, "pirate") && g.WeaponOf().Id == CharacterLooks.ToolWeapon, "a set's tool stays in a mix");
        Check(g.SetWeapon("bow") && g.SetOutfit(OutfitPart.Body, "mastery_mining") && g.OutfitOf().Id == "mastery_mining" && g.WeaponOf().Id == "bow", "and so does a weapon when the set is complete again");
        Check(g.SetOutfit(OutfitPart.Legs, "pirate") && g.WeaponOf().Id == "bow", "and when it's broken up");

        // What it comes with may be a weapon not bought: free while a part shows.
        g.ResetLook();
        Check(!g.SetWeapon("staff") && g.SetOutfit(OutfitPart.Head, "mastery_magic") && g.WeaponOf().Id == "sword", "Stormcaller's hat brings no staff by itself");
        Check(g.SetWeapon("staff") && g.WeaponOf().Id == "staff" && !g.OwnsCosmetic("weapon_staff"), "but it can be picked, unbought");
        Check(g.SetWeapon("sword") && g.WeaponOf().Id == "sword" && g.SetWeapon("staff") && g.SetOutfit(OutfitPart.Head, "pirate") && g.WeaponOf().Id == "sword", "and goes with the hat");
        // Under a robe an outfit's legs don't show, so they bring nothing.
        g.ResetLook();
        g.SetOutfit(OutfitPart.Legs, "mastery_mining");
        g.SetWeapon(CharacterLooks.ToolWeapon);
        Check(g.SetOutfit(OutfitPart.Body, "robe") && g.WeaponOf().Id == "sword" && g.State.Look.Bringing().Count == 0, "covered legs bring no tool");
    }

    /// <summary>The outfits' art (Art/Parts, ArtGen art/mix_parts.py) has every outfit, clip and weapon, and LookPainter puts it
    /// together right: the default outfit from its parts is the art as drawn (every mix: Tools/ArtGen/mixcheck.py).</summary>
    static void OutfitPartArt()
    {
        const string art = "Assets/Resources/Art/", dir = art + "Parts/";
        var parts = LookParts.Parse(File.ReadAllText(dir + "parts.txt"));
        var pieces = new Dictionary<string, LookPieces>();
        foreach (var o in CharacterLooks.Outfits)
        {
            int[] cut;
            Check(parts.Cuts.TryGetValue(o.Id, out cut) && File.Exists(dir + "Outfits/" + o.Id + ".png"), "outfit " + o.Id + " has its parts");
            var sheet = Png.Read(dir + "Outfits/" + o.Id + ".png");
            var p = pieces[o.Id] = new LookPieces(sheet, cut[0], cut[1]);
            Check(p.Robed == o.Robed, o.Id + ": a robe in the art too");
            foreach (var part in CharacterLooks.OutfitParts)
            {
                if (part == OutfitPart.Legs && o.Robed) continue;
                string want = "", has = ColoursIn(sheet, part, o.Robed);
                foreach (var look in CharacterLooks.Parts) if (o.Uses(part, look)) want += look + " ";
                Check(has == want, o.Id + "'s " + part + " shows " + has + "(CharacterLooks says " + want + ")");
            }
        }
        Check(Directory.GetFiles(dir + "Outfits", "*.png").Length == CharacterLooks.Outfits.Length && parts.Cuts.Count == CharacterLooks.Outfits.Length, "no outfit art without an outfit");

        var none = Png.Read(dir + "Look/none.png");
        foreach (var o in CharacterLooks.Outfits)
            foreach (var part in CharacterLooks.OutfitParts)
            {
                if (part == OutfitPart.Legs && o.Robed) continue;
                int solid = 0;
                foreach (int c in LookPainter.Piece(part, pieces[o.Id], none).Px) if (((c >> 24) & 255) == 255) solid++;
                Check(solid > 30, o.Id + "'s " + part + " has a picture (" + solid + " pixels)");
            }

        // A portrait per look weapon and tool.
        var held = new List<string>();
        foreach (var w in CharacterLooks.Weapons) if (w.Id != CharacterLooks.ToolWeapon) held.Add(w.Id);
        foreach (var o in CharacterLooks.Outfits) if (o.ToolName != null) held.Add("tool_" + o.SkillId);
        foreach (var w in held) Check(parts.Find(w) != null && File.Exists(dir + "Look/" + w + ".png"), "the portrait with " + w);
        Check(Directory.GetFiles(dir + "Look", "*.png").Length == held.Count, "no portrait art without a weapon");

        // Every sprite of the player, whole again from the default outfit's parts.
        var first = pieces[CharacterLooks.Outfits[0].Id];
        var mix = new LookMix(first, first, first, first);
        int clips = 0;
        foreach (var f in Directory.GetFiles(art + "Anim", "player_*.png"))
        {
            string name = Path.GetFileNameWithoutExtension(f);
            var clip = parts.Find(name);
            Check(clip != null && File.Exists(dir + "Anim/" + name + ".png"), name + " can be dressed");
            Check(SamePicture(LookPainter.Paint(clip, Png.Read(dir + "Anim/" + name + ".png"), mix, false), Png.Read(f)), name + " put together is as drawn");
            clips++;
        }
        Check(Directory.GetFiles(dir + "Anim", "*.png").Length == clips, "no clip that isn't in the game");
        Check(SamePicture(LookPainter.Paint(parts.Find("sword"), Png.Read(dir + "Look/sword.png"), mix, true), Png.Read(art + "Characters/player.png")), "the portrait put together is as drawn");
    }

    static bool SamePicture(LookSheet a, LookSheet b)
    {
        if (a == null || a.W != b.W || a.H != b.H) return false;
        for (int i = 0; i < a.Px.Length; i++)
            if (a.Px[i] != b.Px[i] && ((a.Px[i] | b.Px[i]) >> 24 & 255) != 0) return false;
        return true;
    }

    /// <summary>The colours a part's art has in it: the exact shades (f 0.50-1.00) of the default ones, as PlayerLook recolours them.</summary>
    static string ColoursIn(LookSheet a, OutfitPart part, bool robed)
    {
        // The atlas: 64 px side cells (head, body, legs in three steps), 32 px portrait pieces (head, body, legs, slits, back),
        // the palette (the hands first). What shows of the legs under a robe is part of its body.
        const int C = LookPieces.Cell, F = LookPieces.Front;
        var areas = part == OutfitPart.Head ? new[] { new[] { 0, 0, C, C }, new[] { 0, C, F, F } }
            : part == OutfitPart.Body ? new[] { new[] { C, 0, robed ? 4 * C : C, C }, new[] { F, C, F, F }, new[] { 4 * F, C, F, F } }
            : part == OutfitPart.Legs ? new[] { new[] { 2 * C, 0, 3 * C, C }, new[] { 2 * F, C, F, F } }
            : new[] { new[] { 0, C + F, 6, 1 } };
        string found = "";
        foreach (var look in CharacterLooks.Parts)
        {
            if (look == LookPart.Blade) continue; // a weapon's
            var shades = new HashSet<int>();
            int rgb = Convert.ToInt32(CharacterLooks.Default(look).Hex.Substring(1), 16);
            for (int f = 50; f <= 100; f++)
                shades.Add((Shaded(rgb >> 16, f) << 16) | (Shaded(rgb >> 8, f) << 8) | Shaded(rgb, f));
            bool any = false;
            foreach (var r in areas)
                for (int y = r[1]; y < r[1] + r[3]; y++)
                    for (int x = r[0]; x < r[0] + r[2]; x++)
                    {
                        int c = a.Px[y * a.W + x];
                        any |= ((c >> 24) & 255) == 255 && shades.Contains(c & 0xFFFFFF);
                    }
            if (any) found += look + " ";
        }
        return found;
    }

    static int Shaded(int c, int f) { return (int)((c & 255) * (f / 100.0)); }

    static void MasteryOutfitRules()
    {
        // One per skill, each with a weapon that exists and (for a tool) a name and an icon.
        Check(MasteryOutfits.All(content).Count == content.SkillList.Count, "a mastery outfit per skill");
        int mastery = 0;
        foreach (var o in CharacterLooks.Outfits)
        {
            if (!o.IsMastery) { Check(o.Holds == null, o.Id + ": an everyday outfit holds the picked weapon"); continue; }
            mastery++;
            Check(content.Skill(o.SkillId) != null && o.Id == CharacterLooks.MasteryPrefix + o.SkillId, o.Id + ": named after a skill");
            Check(CharacterLooks.FindWeapon(o.Holds) != null, o.Id + " holds a known weapon");
            Check((o.Holds == CharacterLooks.ToolWeapon) == (o.ToolName != null), o.Id + ": a tool has a name");
            Check(o.ToolName == null || File.Exists("Assets/Resources/Art/Ui/look_tool_" + o.SkillId + ".png"), o.Id + ": the tool has an icon");
        }
        Check(mastery == content.SkillList.Count, "and no others");

        // Locked below 99, announced once.
        var g = NewGame();
        Check(MasteryOutfits.Unlocked(g.State) == 0 && !g.SetOutfit("mastery_mining"), "locked in a new game");
        g.DevSetLevel("mining", 98);
        Check(!g.SetOutfit("mastery_mining") && MasteryOutfits.Unseen(g.State).Count == 0, "still locked at 98");
        g.DevSetLevel("mining", 99);
        Check(MasteryOutfits.Unlocked(g.State) == 1 && MasteryOutfits.Unseen(g.State).Count == 1, "unlocked at 99, not announced yet");
        MasteryOutfits.MarkSeen(g.State);
        Check(MasteryOutfits.Unseen(g.State).Count == 0, "announced once");
        Check(!g.SetWeapon(CharacterLooks.ToolWeapon), "no mastery tool in an everyday outfit");

        // It comes with its tool; another weapon you own can stand in; the everyday pick is kept.
        Check(g.State.Cosmetics.Owned.Count == 0, "nothing bought");
        foreach (var id in new[] { "weapon_bow", "weapon_staff", "outfit_robe" }) g.UnlockCosmetic(id);
        g.SetWeapon("bow");
        Check(g.SetOutfit("mastery_mining") && g.WeaponOf().Id == CharacterLooks.ToolWeapon && g.State.Look.WeaponName() == "Golden pickaxe", "worn with its pickaxe");
        Check(g.State.Look.Shows(LookPart.Skin) && !g.State.Look.Shows(LookPart.Tunic), "only the skin can be recoloured");
        Check(g.SetOutfit("robe") && g.WeaponOf().Id == "bow", "the everyday weapon is back in an everyday outfit");
        g.SetOutfit("mastery_mining");
        Check(g.SetWeapon("staff") && g.WeaponOf().Id == "staff", "another weapon in a mastery outfit");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Look.WeaponShown().Id == "staff" && back.Look.OutfitWorn().Id == "mastery_mining" && back.MasterySeen.Contains("mining"), "saved");
        Check(CharacterLook.FromJson(g.State.Look.ToJson()).Signature() == g.State.Look.Signature() && g.State.Look.Clone().Signature() == g.State.Look.Signature(), "a profile's portrait copies it");
        Check(g.SetOutfit("mastery_mining") && g.WeaponOf().Id == "staff", "picking the worn outfit again changes nothing");
        Check(g.SetWeapon(CharacterLooks.ToolWeapon) && g.WeaponOf().Id == CharacterLooks.ToolWeapon, "and the tool again");
        g.DevSetLevel(SkillIds.Melee, 99);
        Check(g.SetOutfit("mastery_melee") && g.WeaponOf().Id == "sword" && !g.SetWeapon(CharacterLooks.ToolWeapon), "Warlord holds the sword, no tool");
        g.ResetLook();
        Check(g.OutfitOf() == CharacterLooks.Outfits[0] && g.WeaponOf() == CharacterLooks.Weapons[0] && !g.State.Look.OwnWeapon, "reset clears it all");

        // With weapons for sale: what an outfit holds is free with it, and only with it.
        var h = NewGame();
        h.DevSetLevel(SkillIds.Magic, 99);
        Check(h.SetOutfit("mastery_magic") && h.WeaponOf().Id == "staff" && !h.OwnsCosmetic("weapon_staff"), "Stormcaller's staff needs no buying");
        Check(h.EquippedCosmetic(CosmeticSlot.Outfit) == null && h.EquippedCosmetic(CosmeticSlot.Weapon) == null, "the shop doesn't call them equipped");
        Check(!h.SetWeapon("axe") && h.WeaponOf().Id == "staff", "another weapon must be bought");
        Check(h.SetWeapon("sword") && h.WeaponOf().Id == "sword" && h.SetWeapon("staff") && h.WeaponOf().Id == "staff", "a free one and back");
        Check(h.SetOutfit("adventurer") && h.WeaponOf().Id == "sword" && !h.SetWeapon("staff"), "the staff goes with the outfit");
        h.SetOutfit("mastery_magic");
        var e = Json.ParseObject(SaveSerializer.ToJson(h.State));
        e["version"] = 26L;
        e["lookWeapon"] = "bow"; // free when it was picked
        var v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
        Check(v.OutfitOf().Id == "mastery_magic" && v.State.Cosmetics.Owned.Count == 1 && v.OwnsCosmetic("weapon_bow"), "an older save keeps the mastery outfit on, and owns only its everyday weapon");
        var bad = new CharacterLook { Weapon = CharacterLooks.ToolWeapon };
        Check(bad.WeaponShown() == CharacterLooks.Weapons[0], "a saved tool with no outfit for it reads as the default");
    }

    static void BankSkillingFilter()
    {
        var g = NewGame(3);
        foreach (var id in new[] { "outfit_mining", "gloves_fishing", "silver_ruby_band", "masquerade_mask", "relic_sun_disc" })
            Check(g.IsSkillingItem(id), id + " is a skilling item");
        foreach (var id in new[] { "ore_copper", "log_oak", "bronze_sword", "coins", "nope" })
            Check(!g.IsSkillingItem(id), id + " is not");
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
        int logs = 10 * content.Item("log_normal").SellValue, tin = 3 * content.Item("ore_tin").SellValue;
        Check(g.ValueOfSellAll() == logs + 10 + tin, "sell-all value skips locked and food");
        Check(g.ValueOfSellAll(ItemCategory.Equipment) == 10 && g.ValueOfSellAll(ItemCategory.Bar) == 0, "sell-all value per category");
        Check(g.SellAllUnlocked(ItemCategory.Equipment) == 10 && g.State.Bank.Count("log_normal") == 10, "category sell-all leaves other tabs");
        Check(g.ValueOfSellAll() == logs + tin, "rest still sells");
        Check(g.SellAllUnlocked() == logs + tin && g.State.Bank.Count("log_normal") == 0, "sold the unlocked logs");
        Check(g.State.Bank.Count("bar_bronze") == 5 && g.State.Bank.Count("shrimp") == 4, "kept locked and food");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.LockedItems.Contains("bar_bronze"), "locks saved");
        foreach (var id in new[] { "wish_orb_1", "relic_sun_disc", "slingshot" })
        {
            g.State.Bank.Add(id, 1);
            Check(!g.SellsWithAll(id), "Sell all keeps " + id);
        }
        g.SellAllUnlocked();
        Check(g.State.Bank.Count("wish_orb_1") == 1 && g.State.Bank.Count("relic_sun_disc") == 1 && g.State.Bank.Count("slingshot") == 1, "one-of-a-kind finds stay in the bank");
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
        g.State.Bank.Add("copper_sword", 2);
        Check(g.Equip("copper_sword", out why) && g.Equip("copper_sword", out why) && g.Unequip(EquipSlot.Weapon), "equip moves");
        Check(got.Count == 0, "equip moves aren't gains");
    }

    static void SailingRanks()
    {
        var sk = content.Skill("sailing");
        Check(sk != null && sk.Kind == SkillKind.Gathering && sk.Ranks.Count == 3 && content.Pet("pet_sailing") != null, "Sailing: gathering, three ranks, a pet");
        Check(sk.Ranks[0].Name == "Deckhand" && sk.Ranks[1].Name == "Skipper" && sk.Ranks[2].Name == "Captain", "Deckhand, Skipper, Captain");
        Check(sk.Ranks[1].Thing == "Skiff" && sk.Ranks[2].Thing == "Ship" && sk.Ranks[2].Cost == Ranks.MasterCost, "a skiff, then a ship, at every master's price");
        foreach (var n in sk.Nodes) Check(n.Group == (n.Group == ContentDb.DockChores ? ContentDb.DockChores : sk.Ranks[n.Rank].Name) && (n.Group != ContentDb.DockChores || n.Rank == 0), n.Id + " is filed under its rank (dock chores: Deckhand)");
        // A Skipper's scene shows you steering your own skiff, a Captain's your ship and crew; Deckhands keep the skill's verb.
        foreach (var n in sk.Nodes) Check(n.SceneVerb == (n.Rank == 1 ? "steer" : n.Rank == 2 ? "ship" : null), n.Id + " scene verb: " + n.SceneVerb);
        // Apprentice jobs pay a wage: coins first. Later voyages bring cargo.
        foreach (var n in Ranks.NodesAt(sk, 0)) Check(n.Outputs[0].ItemId == ItemIds.Coins, n.Id + " pays a wage");
        // (Not the firmament, WorldEdge: there's no cargo past the edge of the world, only a chip of sky.)
        foreach (var n in sk.Nodes) if (n.Rank > 0 && n.Survey == null && n.Edge == EdgeSite.None) Check(n.Outputs[0].ItemId != ItemIds.Coins, n.Id + " brings cargo");
        Check(!Exchange.Goods(content).Contains(ItemIds.Coins), "a wage isn't traded on the Exchange");

        // Shiphands: named so. The fishing boat: a share of the small fish caught at its level (no deep-water fish), one loot row.
        foreach (var n in Ranks.NodesAt(sk, 0)) Check(n.Name.EndsWith(" Shiphand") || n.Group == ContentDb.DockChores, n.Id + " is a shiphand job or a dock chore");
        // Dock chores come first: menial work on the quay before any ship takes you on (mockups/sailing-dock-chores).
        var chores = sk.Nodes.FindAll(n => n.Group == ContentDb.DockChores);
        int firstCrew = int.MaxValue;
        foreach (var n in Ranks.NodesAt(sk, 0)) if (n.Group != ContentDb.DockChores) firstCrew = Math.Min(firstCrew, n.LevelRequired);
        Check(chores.Count == 5 && chores.Exists(n => n.LevelRequired == 1), "five dock chores, one at level 1");
        Check(firstCrew == 10 && content.Node("sailing", "crew_ferry").LevelRequired == 10, "no ship before level 10: " + firstCrew);
        foreach (var n in chores) Check(n.Rank == 0 && n.LevelRequired < firstCrew && n.Inputs.Count == 0, n.Id + ": a deckhand's chore before the crew jobs");
        var boat = content.Node("sailing", "crew_fishing_boat");
        var catchDrop = boat.Outputs[1];
        Check(catchDrop.Label == "Random fish" && catchDrop.Min >= 1 && catchDrop.Max >= catchDrop.Min && catchDrop.Cargo
            && Array.IndexOf(catchDrop.OneOf, "raw_moonray") < 0 && Array.IndexOf(catchDrop.OneOf, "raw_shrimp") >= 0, "random small fish, as cargo");
        foreach (var f in catchDrop.OneOf)
        {
            var spot = content.Skill("fishing").Nodes.Find(n => n.Outputs.Count > 0 && n.Outputs[0].ItemId == f);
            Check(spot != null && spot.LevelRequired <= boat.LevelRequired, f + ": caught at Fishing " + boat.LevelRequired + " or below");
        }
        var boatLoot = ForageDef.Loot(boat, 1);
        Check(boatLoot.Count == 2 && boatLoot[1].Label == "Random fish", "one 'Random fish' loot row");
        var merchantLoot = ForageDef.Loot(content.Node("sailing", "crew_merchant_ship"), 1);
        Check(merchantLoot.Count == 5 && merchantLoot.Exists(d => d.ItemId == "ore_tin") && merchantLoot.Exists(d => d.ItemId == "flax"), "the merchant ship lists each basic material");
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
        int gained = 0;
        g.RankGained += (id, r) => { if (id == "sailing") gained++; };
        string why;
        Check(g.Rank("sailing") == 0 && Ranks.Current(content, g.State, "sailing").Name == "Deckhand", "everyone starts as a deckhand");
        Check(!g.StartSkill("sailing", "crew_ferry", out why), "no ship takes on a level 1 deckhand");
        Check(g.StartSkill("sailing", "dock_scrub_deck", out why), "scrub the deck: " + why);
        g.Tick(2.51);
        Check(g.State.Bank.Count(ItemIds.Coins) >= 1 && g.State.Skill("sailing").Xp > 0, "paid and trained");
        g.StopAction();

        // Level alone doesn't open a practitioner's voyage.
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(99);
        Check(!g.StartSkill("sailing", "sail_coastal_run", out why) && why == "Needs Skipper rank: buy a Skiff in the Shop for 5,000 coins", "voyage needs the rank: " + why);
        Check(g.NodeLockReason(content.Node("sailing", "sail_trade_route")) == "Needs Captain rank: buy a Ship in the Shop for 25K coins", "captain's voyage");
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(39);
        g.DevGive(ItemIds.Coins, Ranks.PractitionerCost - 1 - g.State.Coins);
        Check(g.CanBuyRank("sailing") == "Requires Sailing level 40", "level first: " + g.CanBuyRank("sailing"));
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(40);
        Check(g.CanBuyRank("sailing") == "Need 1 more coins" && !g.BuyRank("sailing", out why) && g.Rank("sailing") == 0, "then the coins: " + g.CanBuyRank("sailing"));
        g.DevGive(ItemIds.Coins, 8);
        Check(g.BuyRank("sailing", out why) && g.Rank("sailing") == 1 && gained == 1 && g.State.Coins == 7, "Skipper for 5,000: " + why);
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(40);
        Check(g.StartSkill("sailing", "sail_coastal_run", out why), "coastal run: " + why);
        g.StopAction();
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(59);
        Check(g.CanBuyRank("sailing") == "Requires Sailing level 60", "captain is later: " + g.CanBuyRank("sailing"));

        // Only a master hires: workers and the foreman wait for the last rank, whatever the level and coins.
        g.State.Skill("sailing").Xp = XpTable.XpForLevel(80);
        g.DevGive(ItemIds.Coins, 10000000);
        Check(!g.Buy("sailing_worker2", out why) && why.StartsWith("Requires Captain rank"), "no crew before captain: " + why);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(60);
        Check(g.CanBuy("woodcutting_worker2").StartsWith("Requires Master rank"), "every skill: workers need a master");
        long coins = g.State.Coins;
        Check(g.BuyRank("sailing", out why) && g.Rank("sailing") == 2 && g.State.Coins == coins - 25000, "Captain with the ship, 25K: " + why);
        Check(g.CanBuyRank("sailing") == "Already Captain" && Ranks.Next(content, g.State, "sailing") == null, "top rank");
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
        Check(PageHas(w.Page(w.Find(WikiKind.Skill, "sailing"), NewGame()), "a Skiff  ·  5,000g"), "with what the shop sells them as and the price");
        Check(w.Find(WikiKind.Item, "skiff") == null, "a skiff is no item");
    }

    static void RankShelf()
    {
        // What the shop says a rank does: the player's reason to buy it. Nothing sold as a rank is an item or a recipe.
        var st = NewGame(1, false).State;
        foreach (var sk in content.SkillList)
            foreach (var r in sk.Ranks)
            {
                if (r.Index == 0) continue;
                string opens = Ranks.Opens(content, st, sk, r);
                Check(opens.Length > 0 && opens.EndsWith("."), sk.Id + " " + r.Name + " says what it opens: " + opens);
                if (r.Index == Ranks.Master) Check(opens.Contains("Lets you hire "), sk.Id + ": a master hires: " + opens);
                if (r.ThingId == null) continue;
                Check(content.Item(r.ThingId) == null, r.ThingId + " isn't an item");
                foreach (var made in new[] { "craft_", "smith_" })
                    foreach (var o in content.SkillList) Check(o.Node(made + r.ThingId) == null, made + r.ThingId + " isn't a recipe");
            }
        var mining = content.Skill("mining");
        int nodes = Ranks.NodesAt(mining, Ranks.Practitioner).FindAll(n => Cartography.Known(st, n)).Count; // two hidden seams aren't told
        Check(Ranks.Opens(content, st, mining, mining.Ranks[1]) == "Opens Titanium Rock and " + (nodes - 1) + " more.", "Mining: " + Ranks.Opens(content, st, mining, mining.Ranks[1]));
        Check(Ranks.Opens(content, st, mining, mining.Ranks[2]) == "Lets you hire workers and a foreman.", "its master: " + Ranks.Opens(content, st, mining, mining.Ranks[2]));
        Check(Ranks.Opens(content, st, content.Skill("sailing"), content.Skill("sailing").Ranks[2]).EndsWith("workers and a first mate."), "the first mate at sea");
        Check(Ranks.FullName(mining, mining.Ranks[1]) == "Mining Practitioner" && Ranks.FullName(content.Skill("thieving"), content.Skill("thieving").Ranks[2]) == "Gang Boss", "full names");
        // A hidden node not found yet isn't named or counted.
        foreach (var h in content.HiddenNodes)
        {
            var sk = content.Skill(h.SkillId);
            if (h.Rank > 0) Check(!Ranks.Opens(content, st, sk, sk.Ranks[h.Rank]).Contains(h.Name), h.Id + " stays hidden");
        }
    }

    static void Careers()
    {
        // Every trade: Apprentice (learn) from level 1, Practitioner at 40 (the shop sells it as a thing of
        // the trade, for 5,000), Master at 60 for 25K. Level 40+ nodes need a practitioner.
        foreach (var sk in content.SkillList)
        {
            if (sk.Kind == SkillKind.Combat) { Check(!sk.HasRanks, sk.Id + ": combat has no career"); continue; }
            if (sk.Kind == SkillKind.Quest) { Check(!sk.HasRanks, sk.Id + ": questing has no career"); continue; }
            Check(sk.Ranks.Count == 3 && sk.Ranks[1].Level == Ranks.PractitionerLevel && sk.Ranks[2].Level == Ranks.MasterLevel, sk.Id + ": three ranks at 1/40/60");
            Check(sk.Ranks[1].Thing != null && sk.Ranks[1].Cost == 5000 && sk.Ranks[2].Cost == 25000, sk.Id + ": 5,000, then 25K");
            foreach (var n in sk.Nodes) if (n.LevelRequired >= Ranks.PractitionerLevel) Check(n.Rank >= 1, n.Id + ": level 40+ needs a practitioner");
            foreach (var u in content.UpgradesForSkill(sk.Id))
                if (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman)
                    Check(u.LevelRequired >= sk.Ranks[2].Level, u.Id + ": a hire's level is at least the master rank's (" + u.LevelRequired + ")");
        }

        // Buying them: Woodcutting.
        var g = NewGame(1, false);
        string why;
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(65);
        Check(!g.StartSkill("woodcutting", "tree_maple", out why) && why == "Needs Practitioner rank: buy a Logging Camp in the Shop for 5,000 coins", "the lock says what to buy: " + why);
        Check(!Ranks.Buyable(content, g.State, "woodcutting"), "no coins: not for sale to you");
        g.DevGive(ItemIds.Coins, 5000);
        Check(Ranks.Buyable(content, g.State, "woodcutting") && g.CanBuyRank("woodcutting") == null, "5,000 coins: buyable (sidebar ◆, the shop's NEW)");
        double spent = g.State.Stats.Get(Stat.CoinsSpent);
        Check(g.BuyRank("woodcutting", out why) && g.Rank("woodcutting") == 1 && g.State.Coins == 0, "practitioner: " + why);
        Check(g.StartSkill("woodcutting", "tree_maple", out why), "maples now: " + why);
        g.StopAction();
        Check(g.CanBuyRank("woodcutting") == "Need 25K more coins", "master costs more: " + g.CanBuyRank("woodcutting"));
        g.DevGive(ItemIds.Coins, 25005);
        Check(g.BuyRank("woodcutting", out why) && g.Rank("woodcutting") == 2 && g.State.Coins == 5, "master for 25K: " + why);
        Check(g.State.Stats.Get(Stat.CoinsSpent) - spent == 30000, "both count as coins spent");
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
        sk.Ranks[2].ThingId = "log_normal"; // an item: nothing you could have in the bank
        sk.Ranks[1].Level = 70;            // above the rank after it
        var errors = string.Join("\n", c.Validate().ToArray());
        foreach (var want in new[] { "log_normal is a picture's name, not an item's id", "rank Captain: Level must be above the rank before",
            "sail_coastal_run: a node of rank Skipper can't need a lower level than the rank" })
            Check(errors.Contains(want), "expected: " + want + "\n" + errors);
        var c2 = ContentDb.CreateDefault();
        c2.Skill("sailing").Ranks.RemoveAt(2);
        Check(string.Join("\n", c2.Validate().ToArray()).Contains("has a career"), "three ranks: " + string.Join("\n", c2.Validate().ToArray()));
        var c3 = ContentDb.CreateDefault();
        c3.Skill("cooking").Ranks[1].Thing = null;
        c3.Skill("mining").Ranks[2].Cost = 5000;
        c3.Skill("fishing").Ranks[1].ThingId = "mine_cart";
        errors = string.Join("\n", c3.Validate().ToArray());
        foreach (var want in new[] { "cooking rank Practitioner: a practitioner buys a Thing", "mining rank Master: the Shop sells it, for more than the rank before", "mine_cart is already another rank's" })
            Check(errors.Contains(want), "expected: " + want + "\n" + errors);
    }

    // ---------------- Audit fixes ----------------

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
        s.Bank.Add("raw_shrimp", 11); // lasts past the foreman's first trip, which must land in time to be cooked (not 10: 16 shrimp would run out just as the second trip lands)
        Check(g.StartSkill("cooking", "cook_shrimp", out why), "cook: " + why);
        for (double t = 0; t < total - 1e-9; t += step) g.Tick(step);
        return "cooked " + s.Stats.Get(Stat.ItemGained("shrimp")) + " raw " + s.Bank.Count("raw_shrimp") + " idle " + g.IsIdle;
    }

    static void ForemanRecipeTickSize()
    {
        string small = ForemanRecipeRun(0.05, 900), chunk = ForemanRecipeRun(60, 900), one = ForemanRecipeRun(900, 900);
        Check(small == chunk && chunk == one, "same cooking: " + small + " | " + chunk + " | " + one);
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
}

static partial class Tests
{
    /// <summary>ActionSeconds is cached per node behind Game.StatVersion: every change that moves it must show at once.</summary>
    static void ActionSecondsCacheFollowsChanges()
    {
        var g = NewGame();
        var s = g.State;
        foreach (var sk in content.SkillList) s.Skill(sk.Id).Xp = XpTable.XpForLevel(99);
        g.InvalidateStats(); // levels set straight into State
        s.Bank.Add(ItemIds.Coins, 1000000000);
        string why;

        ItemDef gloves = null;
        foreach (var it in content.ItemList) if (it.Glove != null && it.Glove.Perk == GlovePerk.Swift) gloves = it;
        Check(gloves != null, "some gloves make actions faster");
        string skill = gloves.Glove.SkillId;
        var node = content.Skill(skill).Nodes[0];
        // The cached value must always equal a fresh one (InvalidateStats drops the cache).
        Func<double> fresh = () => { g.InvalidateStats(); return g.ActionSeconds(node); };
        Func<string, double> same = what =>
        {
            double cached = g.ActionSeconds(node), f = fresh();
            Check(cached == f, what + ": cached " + cached + " = fresh " + f);
            return cached;
        };

        double t0 = same("start");
        int v = g.StatVersion;
        Check(g.ActionSeconds(node) == t0 && g.StatVersion == v, "reading doesn't move the version");

        // A shop upgrade.
        UpgradeDef tool = null;
        foreach (var u in content.UpgradesForSkill(skill)) if (u.Kind == UpgradeKind.Tool && tool == null) tool = u;
        foreach (var m in tool.Materials) s.Bank.Add(m.ItemId, m.Count);
        g.ActionSeconds(node);
        v = g.StatVersion;
        Check(g.Buy(tool.Id, out why), "buy a tool: " + why);
        double t1 = same("after a tool");
        Check(t1 < t0 && g.StatVersion != v, "a tool speeds it up at once and moves the version");

        // A proficiency level.
        g.ActionSeconds(node);
        g.AddProficiencyXp(skill, node.Id, ProficiencyCurve.XpForLevel(25));
        double t2 = same("after proficiency 25");
        Check(t2 < t1, "proficiency 25 speeds it up at once");

        // Overtime: starts with a shift, ends when used up (or is taken away).
        foreach (var u in content.UpgradesForSkill(skill)) if (u.Kind == UpgradeKind.Worker) g.Buy(u.Id, out why);
        double t3 = same("after workers");
        Check(g.BuyOvertime(skill, out why), "overtime: " + why);
        double t4 = same("on overtime");
        Check(t4 < t3, "overtime speeds it up at once");
        g.SpendOvertime(skill, GameRules.OvertimeMaxSeconds);
        Check(same("overtime over") == t3, "and back when it runs out");
        g.BuyOvertime(skill, out why);
        g.ActionSeconds(node);
        s.Overtime.Remove(skill); // even straight from State: the cache checks the clock
        Check(g.ActionSeconds(node) == t3, "overtime gone from State: back at once");

        // Gloves in the skill's gear set, and swapping sets.
        g.WearGearSet(skill, g.GearSet(skill).Active);
        double t5 = same("wearing the skill's set");
        s.Bank.Add(gloves.Id, 1);
        Check(g.Equip(gloves.Id, out why), "gloves on: " + why);
        double t6 = same("gloves on");
        Check(t6 < t5, "gloves speed it up at once");
        g.WearGearSet(SkillIds.Melee, 0);
        double t7 = same("combat set on");
        Check(t7 == t5, "another set: the gloves are off");
        v = g.StatVersion;
        double inside = 0;
        g.PreviewGearSet(skill, () => inside = g.ActionSeconds(node));
        Check(inside == t6 && g.StatVersion == v && g.ActionSeconds(node) == t7, "a preview shows the set's speed and leaves the cache alone");
        g.PreviewGearSet<NodeDef>(skill, n => inside = g.ActionSeconds(n), node);
        Check(inside == t6, "the closure-free preview too");
        g.WearGearSet(skill, g.GearSet(skill).Active);
        Check(same("skill set back") == t6, "back on: gloves count again");
        Check(g.Unequip(EquipSlot.Gloves) && same("gloves off") == t5, "gloves off: slower at once");

        // A quest that speeds a skill up.
        QuestDef quest = null;
        string speedSkill = null;
        foreach (var q in content.QuestList)
            foreach (var st in q.Steps) // DevQuestStep takes a choice step's first answer
                if (quest == null && st.Choices.Count > 0 && st.Choices[0].Reward.Speed > 0) { quest = q; speedSkill = st.Choices[0].Reward.SpeedSkillId; }
        Check(quest != null, "a quest answer speeds a skill up");
        var qnode = content.Skill(speedSkill).Nodes[0];
        double q0 = g.ActionSeconds(qnode);
        for (int i = 0; i < 50 && !Quests.IsDone(s, quest.Id); i++) g.DevQuestStep(quest.Id);
        Check(Quests.IsDone(s, quest.Id), "quest done");
        double q1 = g.ActionSeconds(qnode);
        g.InvalidateStats();
        Check(q1 < q0 && q1 == g.ActionSeconds(qnode), "its speed reward shows at once: " + q0 + " -> " + q1);
    }
}

static partial class Tests
{
    /// <summary>The bank keeps first-seen order while stacks empty and come back (holes, then compaction).</summary>
    static void BankOrderWithHoles()
    {
        var b = new Bank();
        var expect = new List<string>();
        for (int i = 0; i < 100; i++) { b.Add("item" + i, 2); expect.Add("item" + i); }
        int v = b.Version;
        for (int i = 0; i < 100; i += 3) { b.Take("item" + i, 2); expect.Remove("item" + i); } // emptied: out of the order
        for (int i = 0; i < 100; i += 9) { b.Add("item" + i, 1); if (!expect.Contains("item" + i)) expect.Add("item" + i); } // back at the end
        b.Take("item1", 1); // not emptied: stays put
        for (int i = 0; i < 100; i += 2) if (b.Count("item" + i) > 0 && i % 5 == 0) { b.Take("item" + i, b.Count("item" + i)); expect.Remove("item" + i); }
        var got = new List<string>();
        foreach (var st in b.Items) got.Add(st.ItemId);
        Check(string.Join(",", got.ToArray()) == string.Join(",", expect.ToArray()), "first-seen order kept: " + string.Join(",", got.ToArray()));
        Check(got.Count == b.DistinctItems, "every stack listed once");
        Check(b.Version > v, "Version moves with every change");
        b.Clear();
        b.Add("x", 1);
        got.Clear();
        foreach (var st in b.Items) got.Add(st.ItemId);
        Check(got.Count == 1 && got[0] == "x", "cleared, then one item");
    }

    /// <summary>
    /// Side sources (Sailing, Thieving) never beat the skill that makes a material: each item comes in at most at 75% of
    /// the per-hour rate of that skill's best node open at the same level (full speed, no upgrades, every theft a
    /// success, a sea chart's extra roll counted where it applies), and at least at 50%. Gems count (Mining's gem rocks).
    /// LEMROV_SIDE_RATES=1 prints every rate.
    /// </summary>
    static void SideSourceRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        foreach (var skillId in new[] { "sailing", "thieving" })
            foreach (var n in content.Skill(skillId).Nodes)
            {
                double actions = 3600 / n.ActionSeconds;
                foreach (var d in n.Outputs)
                {
                    if (d.ItemId == ItemIds.Coins) continue; // the wage: Sailing and Thieving are coin skills
                    var ids = d.OneOf ?? new[] { d.ItemId };
                    double perHour = actions * d.Chance * (d.Min + d.Max) / 2.0 * (n.Supply != null && !d.Cargo ? 2 : 1);
                    double bestHome = 0;
                    foreach (var id in ids)
                    {
                        if (NoSideRule(id)) continue;
                        double home = HomeRate(id, skillId, n.LevelRequired);
                        if (home <= 0 && d.Cargo) home = FirstHomeRate(id, skillId); // cargo carried before its own skill can make it (Sailing's sunfruit): against that skill's first node
                        if (home <= 0) continue;
                        bestHome = Math.Max(bestHome, home);
                        double share = perHour / ids.Length / home;
                        if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,6:0}/h  {3,4:0%}", n.Id, id, perHour / ids.Length, share));
                        Check(share <= 0.75, n.Id + ": " + id + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                    }
                    // A pool ("Random fish") is one material: the whole pool against the best of its items' skills.
                    // Gems are exempt from the minimum: their rocks give one every swing, other sources stay rare finds.
                    if (bestHome > 0 && !IsGem(d.ItemId))
                        Check(perHour / bestHome >= 0.5, n.Id + ": " + (d.Label ?? d.ItemId) + " at " + Math.Round(perHour / bestHome * 100) + "% of its own skill's rate (min 50%)");
                }
            }
    }

    /// <summary>
    /// Extra resources (Game.ExtraChance): gathering gets them from node and skill proficiency (not skill level), with no
    /// cap; recipes get keep-materials instead, capped at GameRules.PreserveCap. At base, gathering's lead grows from
    /// GatherAhead at level 1 to about 1.4 with every node at proficiency 99.
    /// </summary>
    static void ExtraResources()
    {
        var tree = content.Node("woodcutting", "tree_normal");
        var bronze = content.Node("smithing", "smelt_bronze");
        Func<int, bool, double> lead = (lvl, allNodes) =>
        {
            var g = NewGame();
            g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(lvl);
            g.State.Skill("smithing").Xp = XpTable.XpForLevel(lvl);
            foreach (var n in content.Skill("woodcutting").Nodes)
                if (allNodes || n == tree) g.AddProficiencyXp("woodcutting", n.Id, ProficiencyCurve.XpForLevel(lvl));
            foreach (var n in content.Skill("smithing").Nodes)
                if (allNodes || n == bronze) g.AddProficiencyXp("smithing", n.Id, ProficiencyCurve.XpForLevel(lvl));
            // Logs per hour of chopping over logs an hour of a recipe would burn, with the recipe paced like bronze.
            return GameRules.GatherAhead * (1 + g.ExtraChance(tree)) * (1 - g.KeepChance(bronze));
        };
        double l1 = lead(1, false), l50 = lead(50, false), l99 = lead(99, false), all99 = lead(99, true);
        Check(Math.Abs(l1 - GameRules.GatherAhead) < 1e-9, "level 1: lead is GatherAhead: " + l1);
        Check(l50 > l1 && l99 > l1 && all99 > l99, "the lead grows: " + Math.Round(l1, 2) + " -> " + Math.Round(l50, 2) + " -> " + Math.Round(l99, 2) + " -> " + Math.Round(all99, 2));
        Check(Math.Abs(all99 - 1.42) < 0.01, "every node at 99: an hour of gathering feeds about 1.4 of processing: " + all99);

        // Skill level alone gives no extra: only proficiency does.
        var lv = NewGame();
        lv.State.Skill("woodcutting").Xp = XpTable.XpForLevel(99);
        Check(lv.ExtraChance(tree) == 0, "level 99, proficiency 1: no extra");

        // Recipes get no extra from level or proficiency: they keep materials instead.
        var r = NewGame();
        r.State.Skill("smithing").Xp = XpTable.XpForLevel(99);
        r.State.Skill("smithing").ProficiencyXp[bronze.Id] = ProficiencyCurve.XpForLevel(99);
        Check(r.ExtraChance(bronze) == 0 && Math.Abs(r.KeepChance(bronze) - 0.05) < 1e-9, "recipes: no extra, 5% keep at 99");
        // Keep-materials stops at the cap however much is stacked.
        foreach (var u in content.UpgradeList)
            if (u.SkillId == "smithing" && u.Kind == UpgradeKind.Thrift) r.State.Upgrades[u.Id] = u.MaxLevel;
        Check(r.KeepChance(bronze) <= GameRules.PreserveCap + 1e-9, "keep is capped: " + r.KeepChance(bronze));

        // Node proficiency 99: +9.8%, one roll for one more lot.
        var x = NewGame();
        x.State.Skill("woodcutting").ProficiencyXp[tree.Id] = ProficiencyCurve.XpForLevel(99);
        Check(Math.Abs(x.ExtraChance(tree) - 0.098) < 1e-9, "proficiency 99: +9.8%: " + x.ExtraChance(tree));
        Check(x.RollExtra(tree, new FixedRng { Value = 0.99 }) == 0 && x.RollExtra(tree, new FixedRng { Value = 0 }) == 1, "a roll for one more");
    }

    /// <summary>
    /// Recipe pace (GameRules.GatherAhead): at base, a recipe that uses gathered materials takes GatherAhead times as
    /// long as gathering them, so an hour of gathering feeds a bit more than an hour of processing.
    /// </summary>
    static void RecipePace()
    {
        Check(GameRules.GatherAhead > 1, "gathering stays ahead");
        var shrimp = content.Node("cooking", "cook_shrimp");
        Check(Math.Abs(shrimp.ActionSeconds - content.Node("fishing", "spot_shrimp").ActionSeconds * GameRules.GatherAhead) < 0.06, "shrimp: " + shrimp.ActionSeconds + "s");
        // Smelting keeps its written times (2.9-13s), not paced off mining: copper 2.9s, bronze 5.8s, steel 8.65s, astralite 13s.
        foreach (var m in new[] { "copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite" })
        {
            double t = content.Node("smithing", "smelt_" + m).ActionSeconds;
            Check(t >= 2.9 && t <= 13, m + " bar takes " + t + "s");
        }
        Check(content.Node("smithing", "smelt_bronze").ActionSeconds == 5.8 && content.Node("smithing", "smelt_steel").ActionSeconds == 8.65
            && content.Node("smithing", "smelt_astralite").ActionSeconds == 13.0, "bronze 5.8s, steel 8.65s, astralite 13s");
        // Kitchen pace: every dish follows one level curve whatever its ingredients (farm and pen produce too), potions
        // take 10-30s, and teas keep their written 2-4.4s, each tier a little longer than the last.
        double lastTea = 0;
        foreach (var n in content.Skill("cooking").Nodes)
        {
            if (n.Group == "Fish" || n.Group == "Meat" || n.Group == "Meals")
                Check(n.ActionSeconds == GameRules.DishSeconds(n.LevelRequired) && n.ActionSeconds >= 4.9 && n.ActionSeconds <= 15.2, n.Id + " takes " + n.ActionSeconds + "s");
            if (n.Group == "Teas")
            {
                Check(n.ActionSeconds > lastTea && n.ActionSeconds <= 4.4, n.Id + " is a tier above the last tea: " + n.ActionSeconds + "s");
                lastTea = n.ActionSeconds;
            }
        }
        Check(content.Node("cooking", "cook_beef_steak").ActionSeconds == content.Node("cooking", "cook_glimmerfin").ActionSeconds, "beef cooks as long as fish of its level");
        foreach (var n in content.Skill("herblore").Nodes)
            if (n.Inputs.Count > 0) Check(n.ActionSeconds >= 10 && n.ActionSeconds <= 30, n.Id + " brews in " + n.ActionSeconds + "s");
        // Leather and robes: 4s per hide or fabric, so a body gives the same XP per hour as a coif.
        foreach (var n in content.Skill("crafting").Nodes)
            if ((n.Group == "Leather" || n.Group == "Robes") && content.Item(n.Outputs[0].ItemId).Equip != null)
            {
                long per = n.Inputs[0].Count; // hides, or fabric
                Check(Math.Abs(n.ActionSeconds - 4.0 * per) < 0.01, n.Id + ": " + n.ActionSeconds + "s for " + per);
            }
        // Charted-land nodes don't speed up recipes: yew recipes take longer than maple ones (Old-Growth Yew is a bonus).
        Check(content.Node("crafting", "craft_unstrung_bow_yew").ActionSeconds > content.Node("crafting", "craft_unstrung_bow_maple").ActionSeconds
            && content.Node("crafting", "craft_blank_staff_yew").ActionSeconds > content.Node("crafting", "craft_blank_staff_maple").ActionSeconds, "yew recipes outlast maple ones");
        Check(content.Node("herblore", "brew_nettle_draught").ActionSeconds == 10 && content.Node("herblore", "brew_starbloom_elixir").ActionSeconds == 30, "potions 10s to 30s");
    }

    /// <summary>
    /// Forge pace (GameRules.ForgeTime): a Smithing recipe made from bars takes ForgeTime times the time to smelt all its
    /// bars, and pays each bar's smelting XP. A sword is never quicker than its bar.
    /// </summary>
    static void ForgePace()
    {
        var smithing = content.Skill("smithing");
        int forged = 0;
        foreach (var n in smithing.Nodes)
        {
            if (n.Id.StartsWith("smelt_") || n.QuestId != null) continue;
            double slowest = 0, smeltAll = 0, xp = 0;
            foreach (var i in n.Inputs)
            {
                NodeDef smelt = null;
                foreach (var s in smithing.Nodes) if (s.Id.StartsWith("smelt_") && s.Outputs[0].ItemId == i.ItemId) smelt = s;
                Check(smelt != null, n.Id + " is made from smelted bars");
                if (smelt == null) continue;
                slowest = Math.Max(slowest, smelt.ActionSeconds);
                smeltAll += i.Count * smelt.ActionSeconds;
                xp += i.Count * smelt.Xp;
            }
            Check(n.ActionSeconds >= slowest, n.Id + " takes " + n.ActionSeconds + "s, its bar " + slowest + "s");
            Check(GameRules.ForgeTime >= 1 && Math.Abs(n.ActionSeconds - smeltAll * GameRules.ForgeTime) < 0.06 && Math.Abs(n.Xp - xp) < 0.06,
                n.Id + ": " + n.ActionSeconds + "s, " + n.Xp + " xp");
            forged++;
        }
        Check(forged > 50, "gear, lockpicks and nails are paced: " + forged);
        // A platebody (5 bars) takes five times a sword: every piece of a metal gives the same XP per hour.
        var sword = content.Node("smithing", "smith_steel_sword"); var body = content.Node("smithing", "smith_steel_platebody");
        Check(Math.Abs(body.ActionSeconds - 5 * sword.ActionSeconds) < 0.11 && Math.Abs(body.Xp / body.ActionSeconds - sword.Xp / sword.ActionSeconds) < 0.05, "platebody is 5x a sword, same XP per hour");
    }

    /// <summary>
    /// Gathering yield is off for now (GameRules.GatherYield is 1 at every level): one action gathers one item, and raw
    /// materials keep their written prices.
    /// </summary>
    static void GatherYield()
    {
        for (int l = 1; l <= 99; l++) Check(GameRules.GatherYield(l) == 1, "yield is 1 at level " + l);
        Check(GameRules.GatherYieldCoal == 1, "coal gets no extra");
        // The base nodes, written at one: no pass multiplies them (special nodes written at more, like Royal Oak, keep theirs).
        foreach (var n in new[] { content.Node("woodcutting", "tree_normal"), content.Node("woodcutting", "tree_oak"), content.Node("mining", "rock_copper"),
            content.Node("mining", "rock_coal"), content.Node("fishing", "spot_shrimp") })
            Check(n.Outputs[0].Min == 1 && n.Outputs[0].Max == 1, n.Id + ": one per action, not " + n.Outputs[0].Min + "-" + n.Outputs[0].Max);
        var tree = content.Node("woodcutting", "tree_normal").Outputs[0];
        Check(tree.ItemId == "log_normal" && tree.Min == 1 && tree.Max == 1, "a normal tree gives one log");
        Check(content.Node("woodcutting", "tree_normal").Outputs[1].Min == 1 && content.Node("woodcutting", "tree_normal").Outputs[1].ItemId == "bird_nest", "a nest stays one nest");
    }

    static bool IsGem(string itemId) { return Array.Exists(ContentDb.Gems, g => g.Id == itemId); }

    /// <summary>Materials no side-rate test holds (owner, 2026-12-23): feathers have no one home skill, and monsters keep
    /// their hides whatever skill gives them too. Bones have no home node, so they need no entry.</summary>
    static bool NoSideRule(string itemId) { return itemId == "feather" || itemId.StartsWith("hide_"); }

    /// <summary>Logs, ore, fibres and fish, by the level they are gathered at: what Woodcutting, Mining, Fishing and
    /// Foraging mainly gather (gems, feathers and nests aside), with Husbandry's wool and Farming's ember cotton.</summary>
    static Dictionary<string, int> BasicMaterials()
    {
        var levels = new Dictionary<string, int>();
        foreach (var s in content.SkillList)
        {
            bool gathering = s.Id == "woodcutting" || s.Id == "mining" || s.Id == "fishing" || s.Id == "foraging";
            foreach (var n in s.Nodes)
            {
                if (n.Outputs.Count == 0 || n.Outputs[0].OneOf != null) continue;
                var id = n.Outputs[0].ItemId;
                bool counts = gathering ? n.Inputs.Count == 0 && !IsGem(id) && id != "feather" && id != "bird_nest"
                    : s.Id == "husbandry" && id == "wool" && !n.Animal || id == "ember_cotton" && n.Plot;
                if (counts && (!levels.ContainsKey(id) || n.LevelRequired < levels[id])) levels[id] = n.LevelRequired;
            }
        }
        return levels;
    }

    /// <summary>An hour of skilling a material: its best node at this level, or for a crop all its tier's plots.</summary>
    static double SkillingRate(string itemId, int level)
    {
        double best = HomeRate(itemId, "combat", level);
        if (best > 0) return best;
        foreach (var n in content.Skill("farming").Nodes)
            if (n.Plot && n.Outputs.Count > 0 && n.Outputs[0].ItemId == itemId)
                best = GameRules.FarmPlotsPerTier * (n.Outputs[0].Min + n.Outputs[0].Max) / 2.0 * n.Outputs[0].Chance * 3600 / n.ActionSeconds;
        return best;
    }

    /// <summary>
    /// The owner's drop curve (2026-12-25): what a monster of this combat level gives an hour of a material gathered at
    /// this level, as a share of skilling it. Low (1-39) fades from half at 1 to nothing at 60; mid (40-59) grows from
    /// nothing at 40 to half at 99; high (60+) from nothing at 60 to a quarter at 99. A mid or high material just under
    /// its start is a trace (2%).
    /// </summary>
    static double DropShare(int opens, int monsterLevel)
    {
        if (opens < 40) return Math.Max(0, 0.5 * (60 - monsterLevel) / 59.0);
        double share = opens < 60 ? 0.5 * (monsterLevel - 40) / 59.0 : 0.25 * (monsterLevel - 60) / 39.0;
        if (share < 0.02 && monsterLevel >= (opens < 60 ? 35 : 55)) return 0.02;
        return Math.Max(0, share);
    }

    /// <summary>
    /// Monsters' logs, ore, fibres and fish follow the drop curve (DropShare), so skilling is always the faster way. Any
    /// other skill's material stays under 75% of that skill's rate. Another skill's material is cargo (a scouting report
    /// doesn't roll it again). Kills an hour: Melee and Hitpoints at the monster's level, the smithed melee gear of that
    /// level (Equip best). LEMROV_SIDE_RATES=1 prints every rate.
    /// </summary>
    static void CombatSideRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        var basics = BasicMaterials();
        foreach (var m in content.MonsterList)
        {
            int level = Math.Max(1, m.CombatLevel);
            double kills = KillsPerHour(m);
            foreach (var d in m.Drops)
            {
                if (d.ItemId == ItemIds.Coins || d.OneOf != null || NoSideRule(d.ItemId)) continue;
                int opens;
                bool basic = basics.TryGetValue(d.ItemId, out opens);
                double home = basic ? SkillingRate(d.ItemId, Math.Max(level, opens)) : HomeRate(d.ItemId, "combat", level);
                if (home <= 0) continue;
                double share = kills * d.Chance * (d.Min + d.Max) / 2.0 / home;
                if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%}", m.Id, d.ItemId, share));
                Check(d.Cargo || HomeRate(d.ItemId, "combat", level) <= 0, m.Id + ": " + d.ItemId + " is another skill's material: Drop.AsCargo");
                if (!basic)
                {
                    Check(share <= 0.75, m.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                    continue;
                }
                double want = DropShare(opens, level);
                Check(want > 0 && Math.Abs(share - want) <= want * 0.1 + 0.002,
                    m.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of skilling, the drop curve says " + Math.Round(want * 100) + "%");
            }
        }
    }

    /// <summary>The first monsters' loot grows with their toughness: what an hour of each drops is worth more than the one
    /// before, and a chicken or a goblin doesn't bury you in stacks (kills an hour: as CombatSideRates).</summary>
    static void EarlyLootStaysSmall()
    {
        double last = 0;
        foreach (var id in new[] { "chicken", "field_cow", "goblin", "wild_ox" })
        {
            var m = content.Monster(id);
            double kills = KillsPerHour(m), value = 0, stacks = 0;
            foreach (var d in m.Drops)
            {
                stacks += d.Chance;
                value += kills * d.Chance * (d.Min + d.Max) / 2.0 * content.Item(d.ItemId).SellValue;
            }
            Check(value > last, id + ": " + Math.Round(value) + " coins of loot an hour, more than the easier one before (" + Math.Round(last) + ")");
            Check(stacks <= 3.25, id + ": " + stacks.ToString("0.00") + " stacks a kill (max 3.25)");
            last = value;
        }
    }

    /// <summary>Dungeon chests: another skill's material in one stays under 75% of that skill's rate at the dungeon's level,
    /// at the pace a well-geared player of that level clears runs.</summary>
    static void ChestSideRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        foreach (var dn in content.DungeonList)
            foreach (bool boss in new[] { true, false })
            {
                double seconds = 0;
                foreach (var id in dn.Fights) seconds += 3600 / KillsPerHour(content.Monster(id));
                if (boss) seconds += 3600 / KillsPerHour(content.Monster(dn.BossId));
                if (print) Console.WriteLine(string.Format("  {0,-22} {1:0.0} minutes a run{2}", dn.Id, seconds / 60, boss ? " with its boss" : ""));
                foreach (var d in boss ? dn.Chest : dn.SmallChest)
                {
                    if (d.ItemId == ItemIds.Coins || d.OneOf != null || NoSideRule(d.ItemId)) continue;
                    double home = HomeRate(d.ItemId, "combat", Dungeons.CombatLevel(content, dn));
                    if (home <= 0) continue;
                    double share = 3600 / seconds * d.Chance * (d.Min + d.Max) / 2.0 / home;
                    if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%}", dn.Id + " chest", d.ItemId, share));
                    Check(d.Cargo, dn.Id + " chest: " + d.ItemId + " is another skill's material: Drop.AsCargo");
                    Check(share <= 0.75, dn.Id + " chest: " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                }
            }
    }

    /// <summary>
    /// Every other skill's own nodes (Woodcutting's bird nests, Fishing's and Foraging's sapphires, Foraging's
    /// silverbark): another skill's material stays at most at 75% of that skill's rate at the node's level, and at
    /// least 50% when it is the node's main output (its first). Full speed and proficiency (no junk), no upgrades.
    /// Sailing, Thieving (SideSourceRates) and Combat (CombatSideRates) have their own tests.
    /// </summary>
    static void GatheringSideRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        foreach (var s in content.SkillList)
        {
            if (s.Id == "sailing" || s.Id == "thieving") continue;
            foreach (var n in s.Nodes)
            {
                if (n.Plot || n.Inputs.Count > 0) continue;
                if (n.Animal) // a full pen of it, harvested on the pens' clock (Game.Pens.cs), happy: under 75% too
                {
                    foreach (var d in n.Outputs)
                    {
                        if (NoSideRule(d.ItemId)) continue;
                        double home = HomeRate(d.ItemId, s.Id, n.LevelRequired);
                        if (home <= 0) continue;
                        double share = GameRules.PenSlotsPerTier * d.PerHarvest * 3600 / GameRules.PenHarvestSeconds / home;
                        if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%} (a full pen)", n.Id, d.ItemId, share));
                        Check(share <= 0.75, n.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                    }
                    continue;
                }
                for (int i = 0; i < n.Outputs.Count; i++)
                {
                    var d = n.Outputs[i];
                    if (d.ItemId == ItemIds.Coins || d.OneOf != null || NoSideRule(d.ItemId)) continue;
                    double home = HomeRate(d.ItemId, s.Id, n.LevelRequired);
                    if (home <= 0) continue;
                    double share = 3600 / n.ActionSeconds * d.Chance * (d.Min + d.Max) / 2.0 / home;
                    if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%}", n.Id, d.ItemId, share));
                    Check(share <= 0.75, n.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                    if (i == 0) Check(share >= 0.5, n.Id + ": its main output " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (min 50%)");
                }
            }
        }
    }

    /// <summary>
    /// What a node makes that is opened from the bank (Cartography's treasure maps): its contents count as made at the
    /// node's rate, and another skill's material in them stays under 75% of that skill's rate at the node's level.
    /// </summary>
    static void ContainerSideRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        int containers = 0;
        foreach (var s in content.SkillList)
            foreach (var n in s.Nodes)
                foreach (var o in n.Outputs)
                {
                    var box = content.Item(o.ItemId);
                    if (box == null || box.Contents == null || o.OneOf != null) continue;
                    containers++;
                    double boxes = 3600 / n.ActionSeconds * o.Chance * (o.Min + o.Max) / 2.0;
                    foreach (var d in box.Contents)
                    {
                        if (d.ItemId == ItemIds.Coins || d.OneOf != null || NoSideRule(d.ItemId)) continue;
                        double home = HomeRate(d.ItemId, s.Id, n.LevelRequired);
                        if (home <= 0) continue;
                        double share = boxes * d.Chance * (d.Min + d.Max) / 2.0 / home;
                        if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%}", n.Id, d.ItemId, share));
                        Check(share <= 0.75, n.Id + " (" + box.Id + "): " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
                    }
                }
        Check(containers >= 1, "a node makes something opened from the bank (treasure maps)");
    }

    /// <summary>Kills an hour of a monster at its own combat level: Melee and Hitpoints at that level, the smithed melee
    /// gear of the level (Equip best), respawn included.</summary>
    static double KillsPerHour(MonsterDef m)
    {
        int level = Math.Max(1, m.CombatLevel);
        var g = NewGame(1, false);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(level);
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(Math.Max(10, level));
        foreach (var it in content.ItemList)
        {
            if (it.Equip == null || it.Equip.Level > level) continue;
            if (it.Equip.Slot == EquipSlot.Weapon ? it.Equip.SkillId != SkillIds.Melee : content.Node("smithing", "smith_" + it.Id) == null) continue;
            g.State.Bank.Add(it.Id, 1);
        }
        g.EquipBest();
        return 3600 / CombatFormulas.SecondsPerKill(content, g.State, m);
    }

    /// <summary>
    /// Farming: its plots grow beside whatever you do, so all of a tier's plots together stay under 75% of another
    /// skill's rate for a crop it also makes (mint: Foraging).
    /// </summary>
    static void FarmingSideRates()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_SIDE_RATES") == "1";
        foreach (var n in content.Skill("farming").Nodes)
        {
            if (!n.Plot) continue;
            foreach (var d in n.Outputs)
            {
                if (d.OneOf != null) continue;
                double home = HomeRate(d.ItemId, "farming", n.LevelRequired);
                if (home <= 0) continue;
                double share = GameRules.FarmPlotsPerTier * (d.Min + d.Max) / 2.0 * d.Chance * 3600 / n.ActionSeconds / home;
                if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%} (all {3} plots)", n.Id, d.ItemId, share, GameRules.FarmPlotsPerTier));
                Check(share <= 0.75, n.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of its own skill's rate (max 75%)");
            }
        }
        // The other way round: another skill's side drop of a crop only Farming grows (Marsh Herb Beds' sage) stays
        // under 75% of all of that crop's tier of plots.
        foreach (var crop in content.Skill("farming").Nodes)
        {
            if (!crop.Plot || crop.Outputs.Count == 0 || crop.Outputs[0].OneOf != null) continue;
            var o = crop.Outputs[0];
            if (HomeRate(o.ItemId, "farming", XpTable.MaxLevel) > 0) continue; // another skill grows it as its main output too (mint)
            double plots = GameRules.FarmPlotsPerTier * (o.Min + o.Max) / 2.0 * o.Chance * 3600 / crop.ActionSeconds;
            foreach (var s in content.SkillList)
            {
                if (s.Id == "farming") continue;
                foreach (var n in s.Nodes)
                    for (int i = 1; i < n.Outputs.Count; i++)
                    {
                        var d = n.Outputs[i];
                        if (d.OneOf != null || d.ItemId != o.ItemId) continue;
                        double share = 3600 / n.ActionSeconds * d.Chance * (d.Min + d.Max) / 2.0 / plots;
                        if (print) Console.WriteLine(string.Format("  {0,-22} {1,-16} {2,4:0%} of Farming's plots", n.Id, d.ItemId, share));
                        Check(share <= 0.75, n.Id + ": " + d.ItemId + " at " + Math.Round(share * 100) + "% of Farming's plots (max 75%)");
                    }
            }
        }
    }

    /// <summary>Materials once only one skill gave: each has a second way in, so a player can skip training for it.</summary>
    static void SecondSources()
    {
        foreach (var pair in new[] { new[] { "bones", "farming" }, new[] { "ore_silver", "sailing" }, new[] { "ore_gold", "sailing" } })
        {
            bool found = false;
            foreach (var n in content.Skill(pair[1]).Nodes)
                foreach (var d in n.Outputs) if (d.ItemId == pair[0] && d.Chance > 0) found = true;
            Check(found, pair[0] + " comes from " + pair[1] + " too");
        }
    }

    /// <summary>Per hour of an item from the best node, open at this level, of a skill that makes it as a node's main
    /// output (its first, with no inputs: a tree, a rock, a gem rock), counting every node of that skill that drops it
    /// (Mining's geode gives sapphires too). 0 when no such skill has a node open (the side source is the only way then).</summary>
    /// <summary>Per hour of an item from the lowest-level node of a skill that makes it as a node's main output (for a side
    /// source open before that skill can make it). 0 if no other skill makes it.</summary>
    static double FirstHomeRate(string itemId, string notSkill)
    {
        int first = int.MaxValue;
        foreach (var s in content.SkillList)
        {
            if (s.Id == notSkill || s.Id == "sailing" || s.Id == "thieving") continue;
            foreach (var n in s.Nodes)
                if (!n.Plot && !n.Animal && n.Inputs.Count == 0 && n.Outputs.Count > 0 && n.Outputs[0].OneOf == null && n.Outputs[0].ItemId == itemId)
                    first = Math.Min(first, n.LevelRequired);
        }
        return first == int.MaxValue ? 0 : HomeRate(itemId, notSkill, first);
    }

    static double HomeRate(string itemId, string notSkill, int level)
    {
        double best = 0;
        foreach (var s in content.SkillList)
        {
            if (s.Id == notSkill || s.Id == "sailing" || s.Id == "thieving") continue;
            bool home = false;
            foreach (var n in s.Nodes)
                if (!n.Plot && !n.Animal && n.Inputs.Count == 0 && n.Outputs.Count > 0 && n.Outputs[0].OneOf == null && n.Outputs[0].ItemId == itemId) home = true;
            if (!home) continue;
            foreach (var n in s.Nodes)
            {
                if (n.Plot || n.Animal || n.Inputs.Count > 0 || n.LevelRequired > level) continue;
                foreach (var o in n.Outputs)
                    if (o.OneOf == null && o.ItemId == itemId)
                        best = Math.Max(best, 3600 / n.ActionSeconds * o.Chance * (o.Min + o.Max) / 2.0);
            }
        }
        return best;
    }
}

static partial class Tests
{
    /// <summary>Late-game coin sinks: Treatise, Crew drills and Abundance open once a line is finished and never cap.</summary>
    static void EndlessUpgrades()
    {
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 1000000000000);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(99);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(99);
        string why;

        // Treatise: locked until Encyclopedia 20, then +2% speed a level, price ×1.18 a level.
        var t = content.Upgrade("woodcutting_treatise");
        Check(t != null && t.Endless && t.Kind == UpgradeKind.Efficiency, "woodcutting has an endless treatise");
        g.State.Upgrades["woodcutting_knowhow"] = 19;
        Check(!g.CanBuyNow(t.Id) && g.CanBuy(t.Id).Contains("level 20"), "treatise locked below Encyclopedia 20: " + g.CanBuy(t.Id));
        g.State.Upgrades["woodcutting_knowhow"] = 20;
        double before = g.Boosts("woodcutting").SpeedMultiplier;
        long coins = g.State.Coins;
        for (int i = 0; i < 25; i++) Check(g.Buy(t.Id, out why), "treatise level " + (i + 1) + ": " + why);
        Check(g.State.UpgradeLevel(t.Id) == 25, "past any old cap");
        Check(Math.Abs(g.Boosts("woodcutting").EfficiencyBonus - (1.0 + 25 * GameRules.TreatiseSpeed)) < 1e-9, "+2% speed a level on top of Encyclopedia's");
        Check(g.Boosts("woodcutting").SpeedMultiplier > before, "faster");
        long spent = 0;
        for (int i = 0; i < 25; i++) spent += t.CostAt(i);
        Check(coins - g.State.Coins == spent && t.CostAt(0) == GameRules.TreatiseCost && t.CostAt(1) == 1180000, "priced 1M ×1.18");
        Check(content.Upgrade(SkillIds.Melee + "_treatise") != null, "combat styles get a treatise after Training");

        // Prices stop growing before a long overflows.
        Check(t.CostAt(GameRules.EndlessMaxLevel - 1) == (long)GameRules.MaxUpgradeCost, "price capped");

        // Crew drills: after the fifth worker, each hired worker makes 5% more a level; your XP per hour doesn't change.
        var d = content.Upgrade("woodcutting_drill");
        Check(d != null && d.Endless, "woodcutting has crew drills");
        Check(content.Upgrade("farming_drill") == null, "no drills where workers only tend plots");
        Check(!g.CanBuyNow(d.Id), "drills locked before the fifth worker");
        for (int n = 2; n <= 5; n++) g.State.Upgrades["woodcutting_worker" + n] = 1;
        Check(g.Buy(d.Id, out why) && g.Buy(d.Id, out why), "two drills: " + why);
        var b = g.Boosts("woodcutting");
        Check(Math.Abs(b.WorkerPower - (1 + 4 * 1.10)) < 1e-9, "4 hired × 1.10 + you: " + b.WorkerPower);
        var node = content.Skill("woodcutting").Node("tree_normal");
        Check(Math.Abs(g.XpShare(node) - 1 / b.WorkerPower) < 1e-9, "drilled workers bring items, not XP");

        // Abundance: Surplus past its cap, +1% double output a level. Thrift stays capped.
        var a = content.Upgrade("smithing_abundance");
        Check(a != null && a.Endless && a.Kind == UpgradeKind.Surplus, "smithing has abundance");
        Check(content.Upgrade("woodcutting_abundance") == null, "gathering has no abundance");
        Check(!g.CanBuyNow(a.Id), "abundance locked before Surplus 10");
        g.State.Upgrades["smithing_surplus"] = 10;
        for (int i = 0; i < 30; i++) Check(g.Buy(a.Id, out why), "abundance: " + why);
        Check(Math.Abs(g.Boosts("smithing").ExtraChance - (0.25 + 30 * GameRules.AbundanceChance)) < 1e-9, "25% + 30 × 1%");
        foreach (var u in content.UpgradeList) Check(!(u.Endless && u.Kind == UpgradeKind.Thrift), u.Id + ": thrift never endless");

        // Saved levels survive loading (no cap to cut them to).
        var h = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(h.State.UpgradeLevel(t.Id) == 25 && h.State.UpgradeLevel(a.Id) == 30 && h.State.UpgradeLevel(d.Id) == 2, "endless levels load as saved");
    }

    /// <summary>Drilled workers: the crew's items grow with the drills while your XP per hour stays the same.</summary>
    static void DrillsAddItemsNotXp()
    {
        Func<int, Game> run = drills =>
        {
            var g = NewGame();
            g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(90);
            for (int n = 2; n <= 5; n++) g.State.Upgrades["woodcutting_worker" + n] = 1;
            if (drills > 0) g.State.Upgrades["woodcutting_drill"] = drills;
            string why;
            Check(g.StartSkill("woodcutting", "tree_normal", out why), "start: " + why);
            g.Tick(3600);
            return g;
        };
        var plain = run(0);
        var drilled = run(10); // each hired worker ×1.5
        var node = content.Skill("woodcutting").Node("tree_normal");
        double xp0 = plain.State.Skill("woodcutting").Xp, xp1 = drilled.State.Skill("woodcutting").Xp;
        Check(Math.Abs(xp1 - xp0) <= node.Xp, "same XP per hour: " + xp0 + " vs " + xp1);
        long l0 = plain.State.Bank.Count("log_normal"), l1 = drilled.State.Bank.Count("log_normal");
        Check(l1 > l0 * 1.33, "about 7/5 the logs (5 → 7 workers' worth): " + l0 + " vs " + l1);
    }
}
