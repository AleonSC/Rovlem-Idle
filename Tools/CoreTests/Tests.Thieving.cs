using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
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

    static void TheftLoot()
    {
        Check(Rarity.Of(1) == DropRarity.Always && Rarity.Of(0.25) == DropRarity.Common && Rarity.Of(0.2499) == DropRarity.Uncommon, "common from 25%");
        Check(Rarity.Of(0.05) == DropRarity.Uncommon && Rarity.Of(0.01) == DropRarity.Rare && Rarity.Of(0.005) == DropRarity.VeryRare, "rare from 1%");
        Check(Rarity.Name(DropRarity.VeryRare) == "Very rare" && Rarity.Key(DropRarity.VeryRare) == "veryrare", "names and keys");
        var drops = new List<Drop> { new Drop("a", 1, 1, 0.02), new Drop("a", 1, 1, 0.3), Drop.Random("Gems", 1, 1, 0.08, "g1", "g2", "g3", "g4") };
        Check(Rarity.OfItem(drops, "a") == DropRarity.Common && Rarity.OfItem(drops, "g2") == DropRarity.Rare && Rarity.OfItem(drops, "z") == null,
            "item rarity: likeliest entry, OneOf at its share, null when absent");
        Check(Rarity.IsRare(DropRarity.Rare) && Rarity.IsRare(DropRarity.VeryRare) && !Rarity.IsRare(DropRarity.Uncommon) && !Rarity.IsRare(null), "rare from Rare up");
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
        Check(text.Contains("|7–20 × Coins|100%"), "coins always");
    }

    static void TheftChance()
    {
        var farmer = content.Node("thieving", "npc_farmer");
        var noble = content.Node("thieving", "npc_noble");
        Check(farmer.Theft.Perception == Stealth.PerceptionFor(1) && noble.Theft.Perception == Stealth.PerceptionFor(50), "perception from the mark's level");
        Check(Math.Abs(TheftDef.Chance(farmer, 2) - 102.0 / (100 + farmer.Theft.Perception)) < 1e-9, "(100 + stealth) / (100 + perception)");
        Check(TheftDef.Chance(farmer, farmer.Theft.Perception) == 1.0 && TheftDef.Chance(farmer, 500) == 1.0, "100% once stealth reaches perception");
        Check(TheftDef.Chance(noble, 51) < 0.6 && TheftDef.Chance(noble, 51) > 0.45, "a new mark is risky: " + TheftDef.Chance(noble, 51));
        Check(TheftDef.Chance(noble, 75 + 50) < 1 && TheftDef.Chance(noble, 99 + 99) == 1.0, "mastering a mark takes it to 100%");

        // Stealth on a mark: level + proficiency of that mark + the stealth gear you wear.
        var g = NewGame();
        g.State.Skill("thieving").Xp = XpTable.XpForLevel(30);
        g.State.Skill("thieving").ProficiencyXp["npc_farmer"] = ProficiencyCurve.XpForLevel(20);
        Check(g.StealthOn(farmer) == 50 && g.StealthOn(noble) == 31, "level + this mark's proficiency: " + g.StealthOn(farmer) + ", " + g.StealthOn(noble));
        g.State.Bank.Add("burlap_hood", 1);
        g.State.Bank.Add("eelskin_gloves", 1);
        g.State.Bank.Add("decoy_purse", 1);
        Check(g.StealthOn(farmer) == 50, "stealth gear in the bank does nothing");
        g.State.Skill("thieving").Xp = XpTable.XpForLevel(35);
        string why;
        Check(g.Equip("burlap_hood", out why) && g.Equip("eelskin_gloves", out why), "equip from the bank: " + why);
        Check(g.State.GearSetWorn != "thieving" && g.GearSet("thieving").Presets[g.GearSet("thieving").Active].ContainsValue("burlap_hood"),
            "stealth gear goes in the Thieving set (held there while you wear another)");
        Check(g.Equip("decoy_purse", out why) && Gear.Worn(g.State, EquipSlot.Pocket) == "decoy_purse", "a stealth pocket item goes in a pocket: " + why);
        Check(g.StealthOn(farmer) == 61 && g.StealthOn(noble) == 42, "worn stealth gear counts on every mark: " + g.StealthOn(farmer) + ", " + g.StealthOn(noble));
        Check(Math.Abs(g.TheftChance(farmer) - TheftDef.Chance(farmer, 61)) < 1e-9, "Game.TheftChance uses your stealth");
        Check(Outfits.WrongSet(content, "burlap_hood", SkillIds.Melee) != null && Outfits.WrongSet(content, "decoy_purse", SkillIds.Melee) == null,
            "stealth gear only goes in the Thieving set; pocket items in any");
        Check(g.StartSkill("thieving", "npc_farmer", out why) && Gear.Worn(g.State, EquipSlot.Head) == "burlap_hood" && g.StealthOn(farmer) == 61,
            "thieving puts the stealth gear on: " + why);
        g.StopAction();
        g.State.Skill("thieving").Xp = XpTable.XpForLevel(1);
        Check(Gear.CanWear(content, g.State, "felt_slippers") != null, "stealth gear needs the Thieving level of its job");

        // Every mark is beatable: level 99 + proficiency 99 + every stealth item; the top marks need some items.
        int all = Stealth.MaxFromItems(content);
        var heist = content.Node("thieving", "heist_royal_treasury");
        foreach (var n in content.Skill("thieving").Nodes)
            Check(TheftDef.Chance(n, 99 + 99 + all) == 1.0, n.Id + " reaches 100%");
        Check(TheftDef.Chance(heist, 99 + 99) < 1, "the top marks need stealth gear for 100%");

        // The stealth curve: a job needs a little gear early and nearly the full set at the top.
        Check(Stealth.GearNeeded(1) <= 2 && Stealth.GearNeeded(95) >= all - 5 && Stealth.GearNeeded(95) <= all,
            "gear needed: a little early, nearly the full set at the top: " + Stealth.GearNeeded(1) + " .. " + Stealth.GearNeeded(95) + " of " + all);
        int prevNeed = 0;
        for (int l = 1; l <= 95; l++) { Check(Stealth.GearNeeded(l) >= prevNeed, "gear needed rises with level"); prevNeed = Stealth.GearNeeded(l); }
        // Only ever doing the first mark, with no gear: level + proficiency alone take it to 100% well before 99.
        Check(TheftDef.Chance(farmer, 60 + 60) == 1.0, "the Farmer reaches 100% with no gear by level 60 + proficiency 60");
        foreach (var n in content.Skill("thieving").Nodes)
        {
            if (n.LevelRequired <= 65) Check(TheftDef.Chance(n, 99 + 99) == 1.0, n.Id + ": up to level 65, 99/99 with no gear is 100%");
            if (n.LevelRequired >= 78) Check(TheftDef.Chance(n, 99 + 99) < 1, n.Id + ": the endgame needs gear even at 99/99");
            // The gear it needs can be found by then: the best piece per slot from jobs up to its level.
            int have = 0, p1 = 0, p2 = 0;
            var best = new Dictionary<EquipSlot, int>();
            foreach (var it in content.StealthItemList)
            {
                if (it.Equip.Level > n.LevelRequired) continue;
                if (it.Equip.Slot == EquipSlot.Pocket) { if (it.Stealth > p1) { p2 = p1; p1 = it.Stealth; } else if (it.Stealth > p2) p2 = it.Stealth; }
                else if (!best.ContainsKey(it.Equip.Slot) || best[it.Equip.Slot] < it.Stealth) best[it.Equip.Slot] = it.Stealth;
            }
            foreach (var v in best.Values) have += v;
            have += p1 + p2;
            Check(have >= Stealth.GearNeeded(n.LevelRequired), n.Id + ": its gear can be found by then (" + have + " >= " + Stealth.GearNeeded(n.LevelRequired) + ")");
        }
    }

    /// <summary>Stealth items: one per pickpocket mark, unique, dropped more often with more stealth; stealth over
    /// perception doubles loot; Sell all keeps them.</summary>
    static void StealthItems()
    {
        Check(content.StealthItemList.Count >= 12, "stealth gear for every slot");
        int prev = 0;
        var slots = new HashSet<EquipSlot>();
        foreach (var it in content.StealthItemList)
        {
            Check(it.Unique && it.Stealth >= prev && it.Equip != null, it.Id + ": unique gear, stealth rising up the chain");
            prev = it.Stealth;
            slots.Add(it.Equip.Slot);
        }
        foreach (var sl in Gear.Slots) Check(sl == EquipSlot.Pocket2 || slots.Contains(sl), "stealth gear for the " + sl + " slot");
        Check(Stealth.ItemOf(content, content.Node("thieving", "breakin_warehouse")).Id == "shadowweave_vest", "jobs drop stealth gear too");
        var farmer = content.Node("thieving", "npc_farmer");
        var hood = Stealth.ItemOf(content, farmer);
        Check(hood != null && hood.Id == "burlap_hood", "the farmer drops the Burlap Hood");

        var g = NewGame();
        Check(Math.Abs(Stealth.ItemFactor(farmer, g.StealthOn(farmer)) - 1) < 1e-9, "no boost below perception");
        Check(Stealth.DoubleBonus(farmer, 50) == 0 && Math.Abs(Stealth.DoubleBonus(farmer, farmer.Theft.Perception + 10) - 10 * GameRules.StealthDoublePerPoint) < 1e-9
            && Stealth.DoubleBonus(farmer, 10000) == GameRules.StealthDoubleMax, "double chance from stealth over perception, capped");
        var boosted = Stealth.BoostItems(content, farmer.Outputs, 2);
        double before = 0, after = 0;
        for (int i = 0; i < farmer.Outputs.Count; i++)
        {
            if (farmer.Outputs[i].ItemId == "burlap_hood") { before = farmer.Outputs[i].Chance; after = boosted[i].Chance; }
            else Check(boosted[i].Chance == farmer.Outputs[i].Chance, "other loot unchanged");
        }
        Check(Math.Abs(after - 2 * before) < 1e-12, "stealth item chance multiplied");

        // A farmer run with a mastered mark: finds the hood once, never a second.
        g.State.Skill("thieving").Xp = XpTable.XpForLevel(99);
        g.State.Skill("thieving").ProficiencyXp["npc_farmer"] = ProficiencyCurve.XpForLevel(99);
        string why;
        Check(g.StartSkill("thieving", "npc_farmer", out why), "start: " + why);
        Check(g.TheftChance(farmer) == 1.0, "mastered farmer never fails");
        g.Tick(20 * 3600);
        Check(g.State.Bank.Count("burlap_hood") == 1, "found the hood, one at most: " + g.State.Bank.Count("burlap_hood"));
        Check(g.State.Stats.Get(Stat.SkillFails("thieving")) == 0, "no fails at 100%");
        Check(g.ExtraChance(farmer) > Proficiency.ExtraChance(99), "stealth over perception adds double chance");
        g.SellAllUnlocked();
        Check(g.State.Bank.Count("burlap_hood") == 1, "Sell all keeps stealth gear");
        Check(g.Equip("burlap_hood", out why) && g.State.Bank.Count("burlap_hood") == 0, "wear the hood: " + why);
        g.GainItem("burlap_hood", 1);
        Check(g.OwnedCount("burlap_hood") == 1 && g.State.Bank.Count("burlap_hood") == 0, "a worn unique item isn't found again");
    }

    static void TheftHitRange()
    {
        var t = content.Node("thieving", "npc_farmer").Theft;
        Check(t.MinHit == 2 && t.MaxHit == 10, "farmer hits 2-10");
        foreach (int m in new[] { 1, 50, 99 })
        {
            Check(t.RollHit(0, m) == t.MinHit && t.RollHit(0.999999, m) == t.MaxHit, "roll covers min..max at proficiency " + m);
            int prev = 0;
            for (double u = 0; u < 1; u += 0.01) { int h = t.RollHit(u, m); Check(h >= prev && h >= t.MinHit && h <= t.MaxHit, "monotonic, in range"); prev = h; }
        }
        Check(t.RollHit(0.5, 1) > t.RollHit(0.5, 50) && t.RollHit(0.5, 50) > t.RollHit(0.5, 99), "same roll hits lower with proficiency");
        double a1 = t.AverageHit(1), a50 = t.AverageHit(50), a99 = t.AverageHit(99);
        Check(a1 > a50 && a50 > a99, "average falls with proficiency: " + a1 + " " + a50 + " " + a99);
        Check(Math.Abs(a50 - 6) < 0.2, "mid proficiency is about even: " + a50);
        // Average matches sampling.
        double sum = 0; int n = 100000;
        for (int i = 0; i < n; i++) sum += t.RollHit((i + 0.5) / n, 99);
        Check(Math.Abs(sum / n - a99) < 0.01, "AverageHit matches the roll: " + sum / n + " vs " + a99);
        foreach (var node in content.Skill("thieving").Nodes)
            if (!node.Theft.Unguarded) Check(node.Theft.MinHit >= 1 && node.Theft.MinHit < node.Theft.MaxHit, node.Id + ": real range");
    }

    static void TheftPlay()
    {
        // Always succeed: coins and XP every 2.5 s.
        var rng = new FixedRng { Value = 0.45 }; // under the 48% chance, over the double-loot and pet rolls
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        string why;
        Check(g.StartSkill("thieving", "npc_farmer", out why), "start: " + why);
        g.Tick(10);
        Check(g.State.Coins >= 4 * 1 && g.State.Skill("thieving").Xp == 4 * 6, "4 successes: coins and xp");

        // Always fail (roll 0.999 at proficiency 1): no loot, damage 10 (max), stunned 3 s, so 2.5 + 3 s per attempt.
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

    static void CrewOwnSwings()
    {
        // Each crew member swings on their own: a click pushes only yours.
        var g = NewGame();
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(70);
        string why;
        Check(g.Buy("woodcutting_worker2", out why) && g.Buy("woodcutting_worker3", out why), "hire two: " + why);
        g.StartSkill("woodcutting", "tree_normal", out why);
        var sa = (SkillAction)g.CurrentAction;
        g.Tick(0.1);
        Check(sa.CrewSize == 3, "you and two workers: " + sa.CrewSize);
        double w = sa.MemberProgress01(1), left = sa.MemberSecondsLeft(1);
        Check(Math.Abs(left - (sa.Duration * 3 - 0.1)) < 1e-9 && sa.MemberSecondsLeft(3) == 0, "seconds left on a worker's swing: " + left);
        g.ActiveClick();
        Check(sa.MemberSecondsLeft(0) < left && Math.Abs(sa.MemberSecondsLeft(1) - left) < 1e-9, "your click shortens only yours");
        Check(Math.Abs(sa.MemberProgress01(0) - w - GameRules.ActiveClickFraction) < 1e-9, "a click pushes your swing 15%");
        Check(Math.Abs(sa.MemberProgress01(1) - w) < 1e-12 && Math.Abs(sa.MemberProgress01(2) - w) < 1e-12, "the workers' swings don't move");

        // Together they keep the crew's rate (one action per Duration), a third of it each.
        int done = 0, mine = 0;
        g.ActionCompleted += i => { done++; if (i.Member == 0) mine++; };
        double dur = sa.Duration;
        g.Tick(30);
        Check(Math.Abs(done - 30 / dur) <= 3 && Math.Abs(done - 3 * mine) <= 3, "crew rate kept: " + done + ", yours " + mine);

        // Their swings survive a save.
        g.Tick(0.7);
        g.SyncState();
        var sa2 = (SkillAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State))).CurrentAction;
        Check(sa2.CrewSize == 3 && Math.Abs(sa2.MemberProgress01(0) - sa.MemberProgress01(0)) < 1e-6
            && Math.Abs(sa2.MemberProgress01(2) - sa.MemberProgress01(2)) < 1e-6, "crew swings kept in the save");

        // Thieving: whoever is caught is stunned alone (always fail; a click puts you ahead of the workers).
        g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 });
        g.DevOpenAllAreas();
        AllMasters(g);
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        g.State.Skill("thieving").Xp = XpTable.XpForLevel(70);
        Check(g.Buy("thieving_worker2", out why), "hire a thief: " + why);
        g.StartSkill("thieving", "npc_farmer", out why);
        sa = (SkillAction)g.CurrentAction;
        double swing = sa.Duration * 2; // one person's swing
        g.Tick(0.01);
        g.ActiveClick();
        g.Tick(swing * 0.85);
        Check(sa.MemberStunLeft(0) > 0 && sa.MemberStunLeft(1) == 0 && sa.MemberProgress01(1) > 0.8, "you're caught, the worker keeps going");
        Check(Math.Abs(sa.MemberSecondsLeft(0) - swing) < 1e-9, "stunned: a whole swing still to go");
        double mineLeft = sa.StunLeft, yoursBefore = PlayerStature.Current(g.State);
        g.Tick(swing * 0.2);
        Check(sa.MemberStunLeft(1) > 0 && Math.Abs(sa.StunLeft - (mineLeft - swing * 0.2)) < 1e-9, "the worker is caught on their own swing");

        // Each worker has their own hidden Stature: the worker's hit came off theirs, not yours (and yours didn't regenerate).
        double max = PlayerStature.Max(g.State), theirs = PlayerStature.WorkerCurrent(g.State, 0);
        Check(theirs < max && Math.Abs(PlayerStature.Current(g.State) - yoursBefore) < 1e-9,
            "the worker lost their own Stature, not yours: worker " + theirs);
        g.SyncState();
        var g2 = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Math.Abs(PlayerStature.WorkerCurrent(g2.State, 0) - theirs) < 1e-9, "the worker's Stature is saved");
        g.State.WorkerStature[0] = 1; // one more catch knocks the worker out
        // Knocked out alone: the worker drops to 0 and gets the long stun; you don't.
        int kos = 0;
        g.ActionCompleted += i => { if (i.KnockedOut && i.Member == 1) kos++; };
        for (int k = 0; k < 400 && kos == 0; k++) { g.State.PlayerStature = max; g.Tick(0.5); }
        Check(kos == 1 && sa.MemberKnockedOut(1) && PlayerStature.WorkerCurrent(g.State, 0) == max && g.State.Stats.Get(Stat.KnockedOut) == 0,
            "the worker is knocked out alone, their Stature refilled");
    }

    /// <summary>A thief at level 60 with the best tea, hired workers and a real or a fixed roll.</summary>
    static Game Thief(int hired, IRng rng)
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        g.DevOpenAllAreas();
        AllMasters(g);
        g.DevSetLevel("thieving", 60);
        for (int w = 2; w < 2 + hired; w++) g.State.Upgrades["thieving_worker" + w] = 1;
        g.InvalidateStats();
        ItemDef tea = null;
        foreach (var it in content.ItemList) if (it.Stature > 0 && (tea == null || it.Stature > tea.Stature)) tea = it;
        g.DevGive(tea.Id, 1000000);
        g.SetTea(tea.Id);
        return g;
    }

    /// <summary>Workers getting caught and knocked out cost items, never your XP; queue estimates match what a crew takes.</summary>
    static void CrewThievesXpAndQueue()
    {
        string why;
        // Everyone is always caught: the same XP alone and with four workers in the same time.
        double[] xp = new double[2];
        for (int k = 0; k < 2; k++)
        {
            var g = Thief(k * 4, new FixedRng { Value = 0.999 });
            double was = g.State.Skill("thieving").Xp;
            Check(g.StartSkill("thieving", "npc_banker", out why), "rob the banker: " + why);
            g.Tick(3600);
            xp[k] = g.State.Skill("thieving").Xp - was;
        }
        double one = content.Node("thieving", "npc_banker").Xp * GameRules.TheftFailXp;
        Check(xp[0] > 0 && Math.Abs(xp[0] - xp[1]) <= one * 1.5, "knocked-out workers don't cost you XP: " + xp[0] + " alone, " + xp[1] + " with four");

        // The estimate for 2000 attempts against running them, at a fixed level: alone, with a crew, and alone without tea.
        foreach (int hired in new[] { 0, 1, 4, -1 })
        {
            var g = Thief(Math.Max(0, hired), new SystemRng(7));
            if (hired < 0) g.SetTea(null);
            var e = QueueEntry.Skill("thieving", "npc_banker", 60, QueueLimit.Actions, 2000);
            double est = g.QueueStopSeconds(e), t = 0, start = g.State.Skill("thieving").Xp;
            int done = 0;
            g.ActionCompleted += i => done++;
            Check(g.StartSkill("thieving", "npc_banker", out why), "rob the banker: " + why);
            for (; done < 2000 && t < 100 * 3600; t += 5)
            {
                g.Tick(5);
                g.State.Skill("thieving").Xp = start;
                g.State.Skill("thieving").ProficiencyXp.Clear();
            }
            Check(Math.Abs(t / est - 1) < 0.08, (hired < 0 ? "no tea" : hired + " hired") + ": the queue says " + (int)(est / 60) + " min for 2000 attempts, it took " + (int)(t / 60));
        }

        // A level goal goes by your own pace: a crew doesn't bring it closer or push it away.
        var level = QueueEntry.Skill("thieving", "npc_banker", 60, QueueLimit.Level, 70);
        double alone = Thief(0, new SystemRng(7)).QueueStopSeconds(level), crew = Thief(4, new SystemRng(7)).QueueStopSeconds(level);
        Check(alone > 0 && Math.Abs(crew / alone - 1) < 1e-6, "level 70 takes as long with a crew: " + alone + " vs " + crew);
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
        Check(teas == 11, "eleven teas (six from foraged plants, five from farmed herbs): " + teas);

        // The tea button's hint: due once you've been caught, gone for good once clicked (and saved).
        var h = NewGame();
        Check(!h.TeaHintDue, "hint: not before being caught");
        h.State.Stats.Add(Stat.TheftDamage, 5);
        Check(h.TeaHintDue, "hint: due once caught");
        h.SeeTeaHint();
        Check(!h.TeaHintDue, "hint: gone once clicked");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(h.State)).TeaHintDone, "hint: clicked survives a save");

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

    /// <summary>The three ranks' jobs: Cutpurse pickpockets and chests, Thief adds break-ins, Gang Boss heists and the
    /// top job of every kind. Every chest takes one lockpick that Smithing makes.</summary>
    static void TheftKinds()
    {
        var sk = content.Skill("thieving");
        Check(sk.Ranks[0].Name == "Cutpurse" && sk.Ranks[1].Name == "Thief" && sk.Ranks[2].Name == "Gang Boss", "Cutpurse, Thief, Gang Boss");
        Check(sk.Ranks[1].WorkplaceId == "crowbar" && content.Node("smithing", "smith_crowbar") != null, "the Thief rank takes a smithed Crowbar");
        var kinds = new[] { new HashSet<TheftKind>(), new HashSet<TheftKind>(), new HashSet<TheftKind>() };
        foreach (var n in sk.Nodes)
        {
            kinds[n.Rank].Add(n.Theft.Kind);
            Check(n.Group == TheftDef.Group(n.Theft.Kind), n.Id + " is filed under its kind");
            Check(n.Rank == (n.LevelRequired >= Ranks.MasterLevel ? Ranks.Master : n.LevelRequired >= Ranks.PractitionerLevel ? Ranks.Practitioner : 0), n.Id + ": rank follows its level");
            if (n.Theft.Kind == TheftKind.Heist) Check(n.Rank == Ranks.Master, n.Id + ": heists are a Gang Boss's");
            if (n.Theft.Kind == TheftKind.Chest)
            {
                string pick = n.Inputs[0].ItemId;
                bool smithed = false;
                foreach (var r in content.Skill("smithing").Nodes) if (r.Outputs[0].ItemId == pick) smithed = true;
                Check(n.Inputs.Count == 1 && n.Inputs[0].Count == 1 && smithed && pick.StartsWith("lockpick", StringComparison.Ordinal), n.Id + ": one smithed lockpick per attempt");
            }
            else Check(n.Inputs.Count == 0, n.Id + ": only chests take inputs");
        }
        Check(kinds[0].SetEquals(new[] { TheftKind.Pickpocket, TheftKind.Chest }), "Cutpurse: pickpockets and chests");
        Check(kinds[1].SetEquals(new[] { TheftKind.Pickpocket, TheftKind.Chest, TheftKind.BreakIn }), "Thief: break-ins too");
        Check(kinds[2].SetEquals(new[] { TheftKind.Pickpocket, TheftKind.Chest, TheftKind.BreakIn, TheftKind.Heist }), "Gang Boss: heists and every other kind");

        // A Thief at level 99 still can't rob the Knight: that takes the Gang Boss rank.
        var g = NewGame();
        g.DevSetLevel("thieving", 99);
        g.State.Ranks["thieving"] = Ranks.Practitioner;
        var knight = content.Node("thieving", "npc_knight");
        Check(Ranks.NodeLock(content, g.State, knight).StartsWith("Needs Gang Boss rank: claim it with "), "knight needs Gang Boss: " + Ranks.NodeLock(content, g.State, knight));
        Check(Ranks.NodeLock(content, g.State, content.Node("thieving", "breakin_jeweller")) == null, "a Thief can break in");
        g.State.Ranks["thieving"] = Ranks.Master;
        Check(Ranks.NodeLock(content, g.State, knight) == null, "a Gang Boss can");

        // The scene and wiki speak of each kind in its own words.
        Check(TheftDef.Phrase(TheftKind.Chest) == "pick the lock of the " && TheftDef.Noun(TheftKind.Heist) == "heist", "wording per kind");
        var w = new Wiki(content);
        string text = TipText(w.Page(w.Find(WikiKind.Node, "chest_farmhouse"), g));
        Check(text.Contains("Loot (per chest opened)|") && text.Contains("Needs|Copper Lockpick|1 per action"), "chest wiki: " + text);
    }

    /// <summary>A chest uses up one lockpick per attempt, caught or not, and stops when they run out.</summary>
    static void ChestPicks()
    {
        foreach (bool caught in new[] { false, true })
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = caught ? 0.999 : 0.1 });
            g.DevSetLevel("thieving", 10);
            g.State.Bank.Add("lockpick_copper", 3);
            int tries = 0, fails = 0;
            g.ActionCompleted += i => { tries++; if (i.Failed) fails++; };
            string why;
            Check(g.StartSkill("thieving", "chest_farmhouse", out why), "start: " + why);
            g.Tick(3.0);
            Check(tries == 1 && g.State.Bank.Count("lockpick_copper") == 2 && fails == (caught ? 1 : 0), (caught ? "caught" : "opened") + ": one pick gone");
            for (int k = 0; k < 100 && g.CurrentAction != null; k++) g.Tick(1);
            Check(tries == 3 && g.State.Bank.Count("lockpick_copper") == 0 && g.CurrentAction == null, (caught ? "caught" : "opened") + ": three picks, three tries, then it stops");
            Check(caught ? g.State.Stats.Get(Stat.ItemGained(ItemIds.Coins)) == 0 : g.State.Coins >= 3 * 2, "loot only when opened");
        }
        var g2 = NewGame();
        g2.DevSetLevel("thieving", 10);
        string why2;
        Check(!g2.StartSkill("thieving", "chest_farmhouse", out why2), "no lockpick, no start");
    }
}
