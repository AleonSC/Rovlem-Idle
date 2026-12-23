using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;

static partial class Tests
{
    /// <summary>A game at Devotion <paramref name="level"/> with <paramref name="god"/> as patron and plenty to burn.</summary>
    static Game DevotionGame(string god, int level = 99, int seed = 1)
    {
        var g = NewGame(seed);
        g.State.Skill(Devotion.SkillId).Xp = XpTable.XpForLevel(level);
        string why;
        if (god != null) Check(g.Worship(god, out why), "worship " + god + ": " + why);
        foreach (var n in content.Skill(Devotion.SkillId).Nodes) g.State.Bank.Add(n.Inputs[0].ItemId, 1000);
        return g;
    }

    static void DevotionPatron()
    {
        var g = DevotionGame(null, 1);
        string why;
        Check(Devotion.BackdropId(Devotion.Patron(content, g.State)) == "devotion", "no patron: the bare temple");
        Check(g.CanStartSkill(Devotion.SkillId, "pyre_normal") == "Choose a patron god first", "no patron, no pyre");
        Check(g.CanWorship("meridane") == "Needs Devotion level 10", "Meridane needs level 10: " + g.CanWorship("meridane"));
        Check(!g.Worship("nobody", out why) && why == "Unknown god", "unknown god");
        Check(g.Worship("solenne", out why) && g.State.Patron == "solenne", "Solenne at level 1");
        Check(g.CanWorship("solenne") != null, "already the patron");
        Check(Devotion.Patron(content, g.State).Id == "solenne", "patron looked up");
        Check(Devotion.BackdropId(Devotion.Patron(content, g.State)) == "devotion_solenne", "the temple dressed for the patron");
        // Gods unlock in level order; every one has a relic and offerings.
        int prev = 0;
        foreach (var god in content.GodList)
        {
            Check(god.Level >= prev && content.Item(god.RelicId) != null && god.Offerings.Count > 0, god.Id + " in order, with relic and offerings");
            prev = god.Level;
        }
        Check(content.GodList.Count == 7, "seven gods");
    }

    static void DevotionBurn()
    {
        var g = DevotionGame("solenne");
        var pyre = content.Node(Devotion.SkillId, "pyre_oak");
        string why;
        Check(g.CanStartSkill(Devotion.SkillId, "pyre_oak") == "Missing materials", "no offering in the bank: " + g.CanStartSkill(Devotion.SkillId, "pyre_oak"));
        g.State.Bank.Add("wheat", 10);
        g.State.Bank.Add("apple", 1);
        var god = content.God("solenne");
        Check(g.Offering(god).ItemId == "apple" && !g.OfferingPicked(god), "default: the best offering held");
        var inputs = g.Inputs(pyre);
        Check(inputs.Count == 2 && inputs[0].ItemId == "log_oak" && inputs[1].ItemId == "apple", "a pyre burns its log and the offering");
        Check(g.StartSkill(Devotion.SkillId, "pyre_oak", out why), "start: " + why);
        OneAction(g, pyre);
        Check(g.State.Bank.Count("apple") == 0 && g.State.Bank.Count("ash") >= 1, "the apple burnt, ash left");
        double expect = 5 * pyre.Pyre.Scale;
        double fade = Devotion.DecayPerHour * pyre.ActionSeconds / 3600 + 1e-6; // at most one burn's worth of fading
        double got = Devotion.Favor(g.State, "solenne");
        Check(got <= expect + 1e-6 && got >= expect - fade, "favor (less a moment's fading) = offering × scale: " + got + " vs " + expect);
        Check(g.State.Stats.Get(Stat.FavorGained) > 0, "favor counted");
        Check(g.Offering(god).ItemId == "wheat", "the apple's gone: wheat next");

        // Picking an offering; a pick that runs out stops the pyre rather than burning something else.
        Check(!g.SetOffering("solenne", "raw_shrimp") && !g.SetOffering("nobody", "wheat"), "only the god's own offerings");
        Check(g.SetOffering("solenne", "sunfruit") && g.Offering(god).ItemId == "sunfruit" && g.OfferingPicked(god), "pick sunfruit");
        Check(!g.HasInputs(pyre), "no sunfruit held: the pyre can't burn");
        Check(g.SetOffering("solenne", null) && g.Offering(god).ItemId == "wheat", "back to the best held");
        // The pyre burns for whoever is patron now.
        g.State.Bank.Add("raw_shrimp", 5);
        Check(g.Worship("meridane", out why), "switch: " + why);
        Check(g.Inputs(pyre)[1].ItemId == "raw_shrimp", "Meridane takes fish");
        double sol = Devotion.Favor(g.State, "solenne");
        g.StartSkill(Devotion.SkillId, "pyre_oak", out why);
        OneAction(g, pyre);
        Check(Devotion.Favor(g.State, "meridane") > 0 && Math.Abs(Devotion.Favor(g.State, "solenne") - sol) < fade + 0.01, "favor goes to the new patron; the old one keeps theirs");
    }

    static void DevotionBlessings()
    {
        var g = DevotionGame("solenne");
        var crop = content.Node("foraging", "berry_bush");
        var rock = content.Node("mining", "rock_copper");
        double baseCrop = g.ExtraChance(crop), baseRock = g.ExtraChance(rock);
        Check(Devotion.Tier(0) == 0 && Devotion.Tier(2500) == 1 && Devotion.Tier(5000) == 2 && Devotion.Tier(Devotion.MaxFavor) == 3, "tiers at 25/50/100%");
        g.DevSetFavor("solenne", 5000);
        Check(Math.Abs(g.ExtraChance(crop) - baseCrop - 0.05) < 1e-9, "Solenne Tier II: +5% double Foraging: " + (g.ExtraChance(crop) - baseCrop));
        Check(g.ExtraChance(rock) == baseRock, "but not Mining");
        g.DevSetFavor("solenne", Devotion.MaxFavor);
        Check(Math.Abs(g.ExtraChance(crop) - baseCrop - 0.10) < 1e-9, "Tier III: +10%");
        g.State.Bank.Add("relic_sun_disc", 1);
        g.InvalidateStats();
        Check(Math.Abs(g.ExtraChance(crop) - baseCrop - 0.125) < 1e-9, "the Sun Disc: 25% stronger");

        // Speed: Meridane makes Fishing faster, and only while she is patron.
        var spot = content.Node("fishing", "spot_shrimp");
        double before = g.ActionSeconds(spot);
        string why;
        g.DevSetFavor("meridane", Devotion.MaxFavor);
        Check(g.ActionSeconds(spot) == before, "not patron: no blessing");
        Check(g.Worship("meridane", out why), "worship Meridane: " + why);
        Check(Math.Abs(before / g.ActionSeconds(spot) - 1.08) < 1e-9, "+8% Fishing speed: " + before / g.ActionSeconds(spot));
        Check(Math.Abs(g.ExtraChance(crop) - baseCrop) < 1e-9, "Solenne's blessing is gone");

        // Combat blessings.
        g.DevSetFavor("korrath", Devotion.MaxFavor);
        Check(g.Worship("korrath", out why), "worship Korrath: " + why);
        Check(Devotion.Bonus(content, g.State, BlessingKind.Damage, null) == 0.06, "Korrath +6% damage");
        Check(Devotion.Bonus(content, g.State, BlessingKind.Loot, null) == 0, "no loot blessing from Korrath");
        foreach (var god in content.GodList)
            Check(!string.IsNullOrEmpty(Devotion.Describe(content, god, god.Value)), god.Id + " blessing described");
        Check(Devotion.Describe(content, content.God("solenne"), 0.1) == "+10% extra resource chance in Farming & Foraging & Hunter", Devotion.Describe(content, content.God("solenne"), 0.1));
    }

    /// <summary>Aurel: a second level 1 god, Woodcutting & Mining yield, and a second blessing: more coins when selling.</summary>
    static void DevotionCoins()
    {
        var g = DevotionGame(null, 1);
        string why;
        Check(g.Worship("aurel", out why), "Aurel at level 1: " + why);
        var aurel = content.God("aurel");
        Check(aurel.SecondaryKind == BlessingKind.Coins, "Aurel's second blessing is coins");
        var rock = content.Node("mining", "rock_copper");
        double baseRock = g.ExtraChance(rock);
        g.State.Bank.Add("ore_copper", 100);
        long plain = 100 * content.Item("ore_copper").SellValue;
        Check(g.SellPrice("ore_copper", 100) == plain, "no favor: base price");

        g.DevSetFavor("aurel", 5000);
        Check(Math.Abs(g.ExtraChance(rock) - baseRock - 0.04) < 1e-9, "Tier II: +4% Mining yield: " + (g.ExtraChance(rock) - baseRock));
        Check(Math.Abs(Devotion.Bonus(content, g.State, BlessingKind.Coins, null) - 0.05) < 1e-9, "Tier II: +5% coins");
        long expect = (long)Math.Floor(plain * 1.05 + 1e-6);
        Check(g.SellPrice("ore_copper", 100) == expect, "sell price +5%: " + g.SellPrice("ore_copper", 100) + " vs " + expect);
        Check(g.ValueOfSellAll(ItemCategory.Resource) >= expect, "Sell all's value uses the blessed price");
        long coins = g.State.Bank.Count(ItemIds.Coins);
        Check(g.SellItem("ore_copper", 100) == expect && g.State.Bank.Count(ItemIds.Coins) - coins == expect, "selling pays the blessed price");

        g.DevSetFavor("aurel", Devotion.MaxFavor);
        g.State.Bank.Add("relic_gilded_coin", 1);
        g.InvalidateStats();
        Check(Math.Abs(Devotion.Bonus(content, g.State, BlessingKind.Coins, null) - 0.125) < 1e-9, "Tier III with the Gilded Coin: +12.5% coins");
        Check(Devotion.DescribeSecondary(content, aurel, 0.1) == "+10% coins when selling items", Devotion.DescribeSecondary(content, aurel, 0.1));
        Check(Devotion.DescribeSecondary(content, content.God("solenne"), 0.1) == null, "Solenne has no second blessing");

        Check(g.Worship("solenne", out why), "back to Solenne: " + why);
        Check(Devotion.Bonus(content, g.State, BlessingKind.Coins, null) == 0, "not patron: no coin blessing");
        g.State.Bank.Add("ore_copper", 100);
        Check(g.SellPrice("ore_copper", 100) == plain, "base price again");
    }

    static void DevotionDecay()
    {
        var g = DevotionGame("solenne");
        g.DevSetFavor("solenne", Devotion.MaxFavor);
        g.DevSetFavor("varkhul", 300);
        int tierChanges = 0;
        g.FavorTierChanged += (god, t) => tierChanges++;
        g.Tick(10 * 3600);
        Check(Math.Abs(Devotion.Favor(g.State, "solenne") - Devotion.MaxFavor * 0.9) < 1e-6, "1% an hour: 10h -> 90%: " + Devotion.Favor(g.State, "solenne"));
        Check(Devotion.Favor(g.State, "varkhul") == 0 && !g.State.Favor.ContainsKey("varkhul"), "fades for every god, never below 0");
        Check(tierChanges == 1, "Solenne III -> II; Varkhul had no tier to lose: " + tierChanges);
        g.State.Bank.Add("relic_sun_disc", 1);
        g.Tick(10 * 3600);
        Check(Math.Abs(Devotion.Favor(g.State, "solenne") - Devotion.MaxFavor * 0.85) < 1e-6, "with the relic: half as fast");

        // Offline uses the same code: one big tick = many small ones.
        var a = DevotionGame("solenne");
        var b = DevotionGame("solenne");
        a.DevSetFavor("solenne", 7000);
        b.DevSetFavor("solenne", 7000);
        a.Tick(36000);
        for (int i = 0; i < 360; i++) b.Tick(100);
        Check(Math.Abs(Devotion.Favor(a.State, "solenne") - Devotion.Favor(b.State, "solenne")) < 1e-6, "decay is the same in one tick or many");
    }

    static void DevotionRelics()
    {
        var g = DevotionGame("solenne");
        var god = content.God("solenne");
        Check(Game.RelicChance(Devotion.RelicAverageHours * 3600) == 1, "relic chance by real time");
        ItemDef found = null;
        g.RelicFound += (gd, it) => found = it;
        Check(g.RollRelic(god, Devotion.RelicAverageHours * 3600) != null && found != null && found.Id == "relic_sun_disc", "the Sun Disc turns up");
        Check(g.RollRelic(god, Devotion.RelicAverageHours * 3600) == null && g.State.Bank.Count("relic_sun_disc") == 1, "only one");
        Check(content.Item("relic_sun_disc").Unique && content.IsMaterial("relic_sun_disc"), "unique, kept by Sell all");
        Check(Completion.Sources(content, "relic_sun_disc").Count == 1, "completion log knows where it comes from");
        Check(g.State.Stats.Get(Stat.RelicsFound) == 1, "counted");

        // Burning finds it in time (one per ~20h on average): a long offline session at the Kindling Pyre.
        var b = DevotionGame("solenne", 99, 7);
        b.State.Bank.Add("wheat", 1000000);
        b.State.Bank.Add("log_normal", 1000000);
        string why;
        Check(b.StartSkill(Devotion.SkillId, "pyre_normal", out why), "burn: " + why);
        OfflineProgress.Apply(b, 200 * 3600, 200 * 3600); // past the usual 24h cap
        Check(b.State.Bank.Count("relic_sun_disc") == 1, "200 hours of burning finds the relic");
    }

    static void DevotionGlovesAndSave()
    {
        // The Acolyte's Gloves spare some offerings.
        var g = DevotionGame("solenne");
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        var gl = Gloves.For(content, Devotion.SkillId);
        string why;
        Check(gl != null && gl.Glove.Perk == GlovePerk.Devout, "Devotion's gloves: Devout");
        Check(g.BuyGloves(gl.Id, out why) && g.Equip(gl.Id, out why), "buy and wear: " + why);
        g.State.Bank.Add("wheat", 2000);
        var pyre = content.Node(Devotion.SkillId, "pyre_normal");
        Check(g.StartSkill(Devotion.SkillId, "pyre_normal", out why), "burn: " + why);
        g.Tick(g.ActionSeconds(pyre) * 1000);
        long burnt = 2000 - g.State.Bank.Count("wheat");
        long burns = (long)g.State.Stats.Get(Stat.NodeActions("pyre_normal"));
        Check(burns > 500 && burnt < burns * 0.85, "some offerings spared: " + burnt + " of " + burns);

        // Save round trip.
        g.SetOffering("solenne", "wheat");
        g.SyncState();
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Patron == "solenne" && back.Offerings["solenne"] == "wheat", "patron and offering saved");
        Check(Math.Abs(Devotion.Favor(back, "solenne") - Devotion.Favor(g.State, "solenne")) < 1e-6 && Devotion.Favor(back, "solenne") > 0, "favor saved");
        var fresh = SaveSerializer.FromJson(SaveSerializer.ToJson(GameState.CreateNew("p2", "New", T0)));
        Check(fresh.Patron == null && fresh.Favor.Count == 0, "a new profile has no patron");
    }

    static void DevotionIncense()
    {
        var g = DevotionGame("solenne");
        g.State.Bank.Add("wheat", 100000);
        var pyre = content.Node(Devotion.SkillId, "pyre_normal");
        string why;
        // Made in Devotion from herbs and Ash.
        var make = content.Node(Devotion.SkillId, "make_incense_sage");
        Check(make != null && make.Group == "Incense" && g.HasInputs(make), "Sage Incense is a Devotion recipe");
        long sage = g.State.Bank.Count("incense_sage");
        Check(g.StartSkill(Devotion.SkillId, "make_incense_sage", out why), "make: " + why);
        OneAction(g, make);
        Check(g.State.Bank.Count("incense_sage") > sage, "a stick made");

        // Ready (the icon's glow): nothing lit and a stick in the bank.
        Check(Incense.Ready(content, g.State), "ready: a stick in the bank, nothing lit");

        // Lighting: one from the bank; can't relight the same; an untouched stick comes back when replaced.
        g.State.Bank.Add("incense_ash", 3);
        g.State.Bank.Add("incense_thyme", 1);
        Check(g.CanLightIncense("wheat") == "Not incense" && g.CanLightIncense("incense_moonleaf") == "None in your bank", "checks");
        Check(g.LightIncense("incense_ash", out why) && g.State.Bank.Count("incense_ash") == 2 && g.State.Censer.Actions == 25, "lit: " + why);
        Check(g.CanLightIncense("incense_ash") == "Already burning", "already lit");
        Check(g.LightIncense("incense_thyme", out why) && g.State.Bank.Count("incense_ash") == 3, "an untouched stick goes back");
        var plainGame = DevotionGame("solenne");
        Check(!Incense.Ready(content, plainGame.State), "no incense in the bank: not ready");
        Check(Math.Abs(plainGame.ActionSeconds(pyre) / g.ActionSeconds(pyre) - 1.10) < 1e-6, "thyme: pyres burn 10% faster");
        g.PutOutIncense();
        Check(g.State.Censer.ItemId == null && g.State.Bank.Count("incense_thyme") == 1, "put out: untouched thyme back");

        // Ash Cone: +10% favor per burn, one burn used per pyre action, Auto-light lights the next.
        double plain = g.FavorPerBurn(pyre);
        g.LightIncense("incense_ash", out why);
        Check(Math.Abs(g.FavorPerBurn(pyre) - plain * 1.10) < 1e-9, "+10% favor per burn");
        Check(g.StartSkill(Devotion.SkillId, "pyre_normal", out why), "burn: " + why);
        OneAction(g, pyre);
        Check(g.State.Censer.Actions == 24 && g.State.Stats.Get(Stat.IncenseActions) == 1, "an action used: " + g.State.Censer.Actions);
        g.State.Censer.Actions = 1;
        OneAction(g, pyre);
        Check(g.State.Censer.Actions == 25 && g.State.Bank.Count("incense_ash") == 1, "auto-light: the next stick lit");
        g.SetIncenseAuto(false);
        g.State.Censer.Actions = 1;
        OneAction(g, pyre);
        Check(g.State.Censer.Actions == 0 && Incense.Lit(content, g.State) == null && g.State.Bank.Count("incense_ash") == 1, "auto off: burns out");
        Check(Math.Abs(g.FavorPerBurn(pyre) - plain) < 1e-9, "the bonus ends");
        Check(Incense.Ready(content, g.State), "burnt out with sticks in the bank: ready");
        g.LightIncense("incense_ash", out why);
        Check(!Incense.Ready(content, g.State), "lit: not ready");
        // Auto back on: a stick in the bank is lit before the next burn.
        g.SetIncenseAuto(true);
        OneAction(g, pyre);
        Check(g.State.Censer.Actions == 24 && g.State.Bank.Count("incense_ash") == 0, "auto-light relights before a burn");
        // Making incense doesn't use a charge (other Devotion actions do).
        Check(g.StartSkill(Devotion.SkillId, "make_incense_sage", out why), "make again: " + why);
        OneAction(g, make);
        Check(g.State.Censer.Actions == 24 && g.State.Stats.Get(Stat.IncenseActions) == 4, "making incense uses no charge: " + g.State.Censer.Actions);
        Check(Incense.UsesCharge(Devotion.SkillId, pyre) && !Incense.UsesCharge(Devotion.SkillId, make) && !Incense.UsesCharge("cooking", pyre), "which actions use a charge");

        // Sage spares offerings.
        var s = DevotionGame("solenne", 99, 3);
        s.State.Bank.Add("wheat", 3000);
        s.State.Bank.Add("incense_sage", 1000);
        s.LightIncense("incense_sage", out why);
        Check(Math.Abs(s.SpareOfferingChance(pyre) - 0.20) < 1e-9, "sage: 20% spare");
        s.StartSkill(Devotion.SkillId, "pyre_normal", out why);
        s.Tick(s.ActionSeconds(pyre) * 1000);
        long burnt = 3000 - s.State.Bank.Count("wheat");
        long burns = (long)s.State.Stats.Get(Stat.NodeActions("pyre_normal"));
        Check(burns > 500 && burnt < burns * 0.9 && burnt > burns * 0.7, "some offerings spared: " + burnt + " of " + burns);

        // Glowcap shares favor with every god you could worship (not locked ones).
        var gc = DevotionGame("solenne", 60);
        gc.State.Bank.Add("wheat", 100);
        gc.State.Bank.Add("incense_glowcap", 1);
        gc.LightIncense("incense_glowcap", out why);
        gc.StartSkill(Devotion.SkillId, "pyre_normal", out why);
        OneAction(gc, pyre);
        // Wheat is 2 favor on a Kindling Pyre; five other gods are open at level 60 (Aurel to Korrath), 10% each.
        double total = gc.State.Stats.Get(Stat.FavorGained);
        Check(Math.Abs(total - 2 * 1.5) < 1e-9 && Devotion.Favor(gc.State, "aurel") > 0, "a 10% share for each open god: " + total);
        Check(Devotion.Favor(gc.State, "morvaine") == 0, "locked Morvaine (70) gets none");

        // Saved, and checked against the content on load.
        g.SyncState();
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Censer.ItemId == "incense_ash" && back.Censer.Actions == 24 && back.Censer.Auto, "censer saved");
        back.Censer.ItemId = "no_such_item";
        Incense.Normalize(content, back);
        Check(back.Censer.ItemId == null && back.Censer.Actions == 0, "unknown incense dropped");
        var fresh = SaveSerializer.FromJson(SaveSerializer.ToJson(GameState.CreateNew("p3", "New", T0)));
        Check(fresh.Censer.ItemId == null && fresh.Censer.Auto, "a new profile: empty censer, auto on");
    }

    static void DevotionAltar()
    {
        var g = DevotionGame("solenne", 10);
        string why;
        g.State.Bank.Add("hen", 2);
        g.State.Bank.Add("bison", 1);
        Check(g.CanDedicate("wheat") == "Only animals can be dedicated", "only animals");
        Check(g.CanDedicate("hen") == "Needs Devotion level " + Devotion.AltarLevel, "altar locked below its level");
        g = DevotionGame(null, 40);
        g.State.Bank.Add("hen", 2);
        g.State.Bank.Add("bison", 1);
        Check(g.CanDedicate("hen") == "Choose a patron god first", "needs a patron");
        Check(g.Worship("solenne", out why), why);
        Check(g.CanDedicate("cow") == "None in your bank", "needs one in the bank");

        // Every animal has a dedication, growing with its price.
        double prevFavor = 0;
        foreach (var n in content.Skill("husbandry").Nodes)
        {
            if (!n.Animal) continue;
            var d = content.Item(n.Stock).Dedication;
            if (n.RareOf != null)
            {
                var p = content.Item(n.RareOf).Dedication;
                Check(d != null && d.Favor >= p.Favor && d.RiteHours >= p.RiteHours && (d.Favor > p.Favor || d.RiteHours > p.RiteHours), n.Stock + ": a rare variant is worth more than its plain kind");
                continue;
            }
            Check(d != null && d.Favor > prevFavor, n.Stock + " can be dedicated, worth more than the one before");
            if (d != null) prevFavor = d.Favor;
        }

        // A hen: favor, XP, a 15 minute Rite with the blessing at Tier III.
        var sol = content.God("solenne");
        double xp = g.State.Skill(Devotion.SkillId).Xp;
        double plain = Devotion.Bonus(content, g.State, BlessingKind.Yield, "farming");
        Check(plain == 0, "no favor, no blessing");
        Check(g.Dedicate("hen", out why), "dedicate: " + why);
        Check(g.State.Bank.Count("hen") == 1 && Math.Abs(Devotion.Favor(g.State, "solenne") - 250) < 1e-6, "hen used, +250 favor");
        Check(Math.Abs(g.State.Skill(Devotion.SkillId).Xp - xp - 250 * Devotion.DedicationXpPerFavor) < 1e-6, "Devotion XP");
        Check(Devotion.RiteOn(g.State, "solenne") && Math.Abs(g.State.RiteSeconds - 900) < 1e-6, "15 minute Rite");
        Check(Devotion.BlessingTier(g.State, "solenne") == 3 && Math.Abs(Devotion.Bonus(content, g.State, BlessingKind.Yield, "farming") - sol.Value) < 1e-9, "Tier III during the Rite");
        Check(g.State.Stats.Get(Stat.AnimalsDedicated) == 1, "counted");

        // More time adds up to the cap; the bison overflows the favor bar.
        Check(g.Dedicate("bison", out why) && Math.Abs(g.State.RiteSeconds - (900 + 8 * 3600)) < 1e-6, "Rite time adds");
        Check(Math.Abs(g.RiteAfter(content.Item("bison")) - Devotion.RiteMaxSeconds) < 1e-6, "capped at 12h");
        Check(Math.Abs(Devotion.Favor(g.State, "solenne") - 7750) < 1e-6, "favor adds");
        g.State.Bank.Add("bison", 1);
        g.Dedicate("bison", out why);
        Check(Devotion.Favor(g.State, "solenne") == Devotion.MaxFavor && g.State.RiteSeconds == Devotion.RiteMaxSeconds, "full bar and 12h cap");

        // The Rite only counts while its god is your patron, and runs down (offline too).
        g.DevSetFavor("meridane", 0);
        Check(g.Worship("meridane", out why), why);
        Check(Devotion.Bonus(content, g.State, BlessingKind.Speed, "fishing") == 0 && Devotion.RiteOn(g.State, "solenne"), "Meridane gets no Rite blessing");
        Check(g.Dedicate("hen", out why) && g.State.RiteGod == "meridane" && Math.Abs(g.State.RiteSeconds - 900) < 1e-6, "a Rite for another god replaces the old one");
        g.Tick(600);
        Check(Math.Abs(g.State.RiteSeconds - 300) < 1e-6, "runs down");
        g.SyncState();
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.RiteGod == "meridane" && Math.Abs(back.RiteSeconds - 300) < 1e-6, "Rite saved");
        OfflineProgress.Apply(g, 3600);
        Check(g.State.RiteGod == null && g.State.RiteSeconds == 0 && Devotion.BlessingTier(g.State, "meridane") == Devotion.Tier(g.State, "meridane"), "ends offline");
        Check(Math.Abs(g.State.Stats.Get(Stat.RiteSeconds) - 900) < 1e-6, "Rite time counted");
    }
}
