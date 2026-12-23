using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void FarmFarmhands()
    {
        Func<Game> make = () =>
        {
            var g = NewGame();
            g.State.Skill("farming").Xp = XpTable.XpForLevel(99);
            g.State.Ranks["farming"] = 2;
            g.State.Upgrades["farming_worker2"] = 1;
            for (int i = 0; i < GameRules.FarmPlotsPerTier; i++) g.State.FarmPlots[i].Open = true; // the vegetable beds
            foreach (var n in content.Skill("farming").Nodes) g.DevGive(n.Seed, 1000);
            string why;
            g.Plant(0, "potato_patch", out why);
            g.Plant(4, "starwheat_field", out why);
            return g;
        };
        var starwheat = content.Node("farming", "starwheat_field");
        var a = make();
        Check(a.Boosts("farming").Hired == 1, "one farmhand hired: " + a.Boosts("farming").Hired);
        Check(a.FarmhandAt(4) == 0 && a.FarmhandAt(3) == -1 && a.FarmhandAt(0) == -1, "the first farmhand takes the last open plot");
        Check(a.ActionSeconds(starwheat) == make().ActionSeconds(starwheat), "hiring doesn't change grow time");
        double hours = 48 * 3600;
        a.Tick(hours);
        var b = make();
        for (int i = 0; i < 3600; i++) b.Tick(hours / 3600);
        double na = a.State.Stats.Get(Stat.NodeActions(starwheat.Id)), nb = b.State.Stats.Get(Stat.NodeActions(starwheat.Id));
        Check(na >= 15 && Math.Abs(na - nb) <= 1, "farmhand harvests: one big tick " + na + " vs small ticks " + nb);
        Check(a.State.Stats.Get(Stat.NodeActions("potato_patch")) == 0 && a.PlotRipe(0), "your own plot waits for you");
        Check(a.State.Bank.Count("starwheat") >= na * 3, "the farmhand's crop goes to the bank");
        var c = NewGame();
        c.State.Ranks["farming"] = 2;
        c.State.Upgrades["farming_worker2"] = 1;
        Check(c.FarmhandAt(0) == 0, "with one plot open the farmhand works it");
        c.DevGive("coins", 100000);
        c.State.Skill("farming").Xp = XpTable.XpForLevel(40);
        string why2;
        c.UnlockPlot(1, out why2);
        Check(c.FarmhandAt(1) == 0 && c.FarmhandAt(0) == -1, "a new plot at the end: the farmhand moves to it");
    }

    static void OfflineViaSave()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var g = new Game(content, pm.Create("A"), new SystemRng(1));
        g.SkipTutorial(); // First Day would stop the job at its 10 logs
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.SyncState();
        pm.Save(g.State);

        clock.Advance(TimeSpan.FromHours(1));
        var loaded = pm.Load(g.State.ProfileId);
        var g2 = new Game(content, loaded, new SystemRng(2));
        var report = OfflineProgress.Apply(g2, (clock.UtcNow - loaded.LastSavedUtc).TotalSeconds);
        Check(report.SecondsSimulated == 3600 && !report.Capped, "simulated 1h");
        Check(report.Items.ContainsKey("log_normal") && report.Items["log_normal"] >= 1000, "logs >= 1000: " + (report.Items.ContainsKey("log_normal") ? report.Items["log_normal"] : 0));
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

    static void OfflineProficiency()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        int before = g.State.Skill("woodcutting").ProficiencyLevel("tree_normal");
        var r = OfflineProgress.Apply(g, 4 * 3600);
        Check(r.Proficiency.Count == 1, "one node gained proficiency: " + r.Proficiency.Count);
        var p = r.Proficiency[0];
        Check(p.SkillId == "woodcutting" && p.NodeId == "tree_normal", "it is the tree you cut");
        Check(p.LevelBefore == before && p.LevelAfter == g.State.Skill("woodcutting").ProficiencyLevel("tree_normal") && p.LevelAfter > p.LevelBefore,
            "levels before → after: " + p.LevelBefore + " → " + p.LevelAfter);
        Check(p.XpGained > 0 && p.Progress >= 0 && p.Progress < 1, "xp gained and progress to the next level");
        var r2 = OfflineProgress.Apply(NewGame(), 3600);
        Check(r2.Proficiency.Count == 0, "idle: no proficiency");
    }

    static void OfflineRunsOut()
    {
        var g = NewGame();
        g.State.Bank.Add("ore_iron", 10);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(25);
        string why;
        Check(g.StartSkill("smithing", "smelt_iron", out why), "start: " + why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(r.StopReason == "Out of materials" && g.IsIdle && g.State.CurrentAction == null, "stopped while away");
        Check(r.Items["ore_iron"] == -10 && r.Items["bar_iron"] >= 10, "report shows ores used and bars made");
        Check(r.SecondsSimulated == 3600, "the rest of the time still runs (Exchange, history), idle");
        Check(r.StoppedAfterSeconds > 0 && r.StoppedAfterSeconds < 3600, "the report says when it stopped: " + r.StoppedAfterSeconds);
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
        DateTime when;
        Check(g.State.Achievements.TryGetValue("act_woodcutting_100", out when) && when <= T0.AddMinutes(1), "achievement dated when it happened: " + when);
        Check(g.Now() == now, "real clock restored");
        // A woodcutting task rolled at midnight only counts progress after midnight, not the whole absence.
        foreach (var t in d.Tasks)
            if (t.Kind == DailyKind.Gather && t.TargetId == "log_normal")
                Check(t.Baseline > 0, "baseline taken at midnight, not on load");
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
        // 300 s / (3.25 s / (2 x 1.10)) = 203 chops
        Check(s.Bank.Count("log_normal") - logs >= 195, "offline uses the boosts: " + (s.Bank.Count("log_normal") - logs));

        var d = Json.ParseObject(SaveSerializer.ToJson(g.State));
        d.Remove("upgrades");
        Check(SaveSerializer.FromJson(Json.Write(d)).Upgrades.Count == 0, "older saves load with no upgrades");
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

    static void LoopUses()
    {
        var cook = content.Node("cooking", "cook_shrimp");
        Check(cook.Inputs.Count == 1 && cook.Inputs[0].ItemId == "raw_shrimp", "cooking takes only raw food");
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
        Check(cost == 1500, "a shift costs 3% of the workers' hire price: " + cost);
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
        // Max: as many shifts as fit (7 more) and are paid for; with coins for only 2, it books 2.
        Check(g.OvertimeMaxShifts("woodcutting") == 7, "max fits 7 more: " + g.OvertimeMaxShifts("woodcutting"));
        var poor = make();
        poor.Buy("woodcutting_worker2", out why);
        poor.State.Bank.TryRemove(ItemIds.Coins, poor.State.Coins - 2 * cost - 10);
        Check(poor.OvertimeMaxShifts("woodcutting") == 2, "max is what you can pay: " + poor.OvertimeMaxShifts("woodcutting"));
        Check(poor.BuyOvertime("woodcutting", 5, out why) && poor.State.OvertimeLeft("woodcutting") == 2 * 3600, "books what it can: " + why);
        Check(poor.OvertimeMaxShifts("woodcutting") == 0 && !poor.BuyOvertime("woodcutting", 3, out why) && why.StartsWith("Need"), "none left: " + why);
        // Cap.
        Check(g.BuyOvertime("woodcutting", 7, out why), "book 7: " + why);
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

    static void TempWorkerRules()
    {
        Func<int, int, Game> make = (level, rank) =>
        {
            var x = NewGame();
            x.State.Bank.Add(ItemIds.Coins, 10000000);
            x.State.Skill("woodcutting").Xp = XpTable.XpForLevel(level);
            x.State.Ranks["woodcutting"] = rank;
            return x;
        };
        string why;
        // Opens at the Practitioner rank, not before; never for combat or farm plots.
        var early = make(39, Ranks.Apprentice);
        Check(!early.TempWorkerOpen("woodcutting") && early.CanBuyTempWorker("woodcutting").StartsWith("Needs Practitioner rank"), "apprentices can't: " + early.CanBuyTempWorker("woodcutting"));
        Check(!early.TempWorkerSkill("melee") && !early.TempWorkerSkill("farming") && early.TempWorkerSkill("smithing"), "skills that hire workers, not plots");
        var g = make(45, Ranks.Practitioner);
        Check(g.TempWorkerOpen("woodcutting"), "practitioners can");
        long cost = g.TempWorkerCost("woodcutting");
        Check(cost == 45 * GameRules.TempWorkerCostPerLevel, "an hour costs 15 per level: " + cost);
        long coins = g.State.Coins;
        Check(g.BuyTempWorker("woodcutting", out why), "book an hour: " + why);
        Check(g.State.Coins == coins - cost && g.State.Stats.Get(Stat.TempWorkerCoins) == cost && g.State.Stats.Get(Stat.TempWorkerHours) == 1, "paid and counted");
        var b = g.Boosts("woodcutting");
        Check(b.Temp && b.Hired == 0 && b.Crew == 2 && Math.Abs(b.SpeedMultiplier - 2) < 1e-9, "a temp worker is one more worker: x2");
        var node = content.Node("woodcutting", "tree_normal");
        Check(Math.Abs(g.XpShare(node) - 0.5) < 1e-9, "no XP from it: half per action, same per hour");
        Check(g.ActionSeconds(node, false) > g.ActionSeconds(node) * 1.9, "left out of day-long sizes (it runs out)");
        // Only runs down while training the skill.
        g.Tick(500);
        g.StartSkill("mining", "rock_copper", out why);
        g.Tick(500);
        Check(g.State.TempWorkerLeft("woodcutting") == 3600, "only runs down while woodcutting");
        // Cap and max.
        Check(g.TempWorkerMaxHours("woodcutting") == 7 && g.BuyTempWorker("woodcutting", 9, out why), "max fits 7 more: " + why);
        Check(g.State.TempWorkerLeft("woodcutting") == 8 * 3600 && g.CanBuyTempWorker("woodcutting").StartsWith("Up to"), "8h cap");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.TempWorkerLeft("woodcutting") == 8 * 3600 && Math.Abs(back.TempWorkersPaid["woodcutting"] - 8 * cost) < 1e-6, "saved with what it cost");

        // Runs out mid-tick at the exact moment: one big tick = many small ones.
        var big = make(45, Ranks.Practitioner);
        var small = make(45, Ranks.Practitioner);
        int ended = 0;
        big.TempWorkerEnded += id => ended++;
        foreach (var x in new[] { big, small })
        {
            x.BuyTempWorker("woodcutting", out why);
            x.StartSkill("woodcutting", "tree_normal", out why);
        }
        big.Tick(5000);
        for (int i = 0; i < 10000; i++) small.Tick(0.5);
        double nb = big.State.Stats.Get(Stat.SkillActions("woodcutting")), ns = small.State.Stats.Get(Stat.SkillActions("woodcutting"));
        var plain = make(45, Ranks.Practitioner);
        plain.StartSkill("woodcutting", "tree_normal", out why);
        plain.Tick(5000);
        double np = plain.State.Stats.Get(Stat.SkillActions("woodcutting"));
        Check(nb > np * 1.6 && nb < np * 1.8, "a temp worker for 3600 of 5000s gives ~+72% actions: " + nb + " vs " + np);
        Check(Math.Abs(nb - ns) <= 1, "small ticks match: " + ns);
        Check(big.State.TempWorkerLeft("woodcutting") == 0 && !big.State.TempWorkersPaid.ContainsKey("woodcutting") && ended == 1, "ran out once: " + ended);
        double xpTemp = big.State.Skill("woodcutting").Xp, xpPlain = plain.State.Skill("woodcutting").Xp;
        Check(Math.Abs(xpTemp - xpPlain) <= xpPlain * 0.01, "XP per hour unchanged: " + xpTemp + " vs " + xpPlain);

        // A hire replaces it and refunds what the time left cost (paid price, not today's).
        var h = make(60, Ranks.Practitioner);
        h.BuyTempWorker("woodcutting", 4, out why);
        long paid = 4 * h.TempWorkerCost("woodcutting");
        h.StartSkill("woodcutting", "tree_normal", out why);
        h.Tick(3600);
        h.StopAction();
        Check(Math.Abs(h.State.TempWorkersPaid["woodcutting"] - paid * 0.75) < 1, "an hour used: 3/4 of it is left to refund");
        Check(!h.Buy("woodcutting_worker2", out why), "still no hiring below Master: " + why);
        h.State.Ranks["woodcutting"] = Ranks.Master;
        long before = h.State.Coins;
        Check(h.Buy("woodcutting_worker2", out why), "hire: " + why);
        long worker = content.Upgrade("woodcutting_worker2").CostAt(0);
        Check(h.State.Coins == before - worker + (long)Math.Round(paid * 0.75), "refunded: " + (h.State.Coins - before + worker));
        var hb = h.Boosts("woodcutting");
        Check(h.State.TempWorkerLeft("woodcutting") == 0 && !hb.Temp && hb.Hired == 1 && hb.Crew == 2, "the hire took its place");
        Check(!h.TempWorkerOpen("woodcutting") && h.CanBuyTempWorker("woodcutting") == "You have hired workers", "no more temp workers once hired");
        Check(h.State.Stats.Get(Stat.TempWorkerCoins) == paid - (long)Math.Round(paid * 0.75), "the stat counts what it really cost");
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
            bool want = sk.Id == "woodcutting" || sk.Id == "mining" || sk.Id == "fishing" || sk.Id == "foraging" || sk.Id == Bait.SkillId || sk.Id == Omens.SkillId || sk.Id == "sailing" || sk.Id == "cartography";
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

        // Idle: 25% of what you'd chop yourself, no XP or proficiency.
        double xp = g.State.Skill("woodcutting").Xp;
        double trip = g.ForemanSeconds(content.Skill("woodcutting").Node("tree_normal"));
        g.Tick(trip / 2);
        Check(Math.Abs(g.ForemanProgress01("woodcutting") - 0.5) < 1e-9 && g.ForemanProgress01("mining") == 0, "trip progress for the scene");
        g.Tick(trip * 99.5 + 0.01);
        Check(g.State.Stats.Get(Stat.ForemanTrips("woodcutting")) == 100 && g.State.Stats.Get(Stat.ForemanTripsTotal) == 100, "100 trips: " + g.State.Stats.Get(Stat.ForemanTrips("woodcutting")));
        Check(g.State.Bank.Count("log_normal") >= 100, "100+ logs: " + g.State.Bank.Count("log_normal"));
        Check(g.State.Skill("woodcutting").Xp == xp && g.State.Skill("woodcutting").GetProficiencyXp("tree_normal") == 0, "no XP or proficiency");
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
        // 14400s at x2.5 and 5600s at x2: (14400*2.5 + 5600*2) / (3.25s / 0.25) = 3630 trips.
        Check(Math.Abs(nb - 3630) <= 1, "overtime trips: " + nb);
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
        Check(r.SecondsSimulated == 3600 && trips == 553 && r.Items["log_normal"] >= 553 && r.ActionDescription == null && r.HasAnything,
            "offline report: " + trips + " trips, " + r.SecondsSimulated + "s");
        Check(r.ForemanNodes["woodcutting"]["tree_normal"] == 553 && r.ForemanItems["woodcutting"]["log_normal"] == r.Items["log_normal"],
            "report says where the foreman worked and what they brought");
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

    static void OfflineFirstStop()
    {
        // Smelting runs out of ore (first stop), then a fight with no food is lost (second stop).
        var g = NewGame();
        g.State.Bank.Add("ore_copper", 20);
        g.State.Bank.Add("ore_tin", 20);
        MonsterDef boss = null;
        foreach (var m in content.MonsterList) if (!content.IsQuestBoss(m) && (boss == null || m.MaxHit > boss.MaxHit)) boss = m;
        g.Enqueue(QueueEntry.Skill("smithing", "smelt_copper", 60));
        g.Enqueue(QueueEntry.Combat(boss.Id, 600));
        g.StartQueue();
        var r = OfflineProgress.Apply(g, 8 * 3600);
        Check(g.State.Stats.Get(Stat.Deaths) == 1, "the fight was lost too");
        Check(r.StopReason == "Out of materials" && r.StoppedAfterSeconds <= Math.Ceiling(20 * content.Node("smithing", "smelt_copper").ActionSeconds / OfflineProgress.ChunkSeconds) * OfflineProgress.ChunkSeconds, "the first stop's reason and time: " + r.StopReason + " @" + r.StoppedAfterSeconds);
    }

    // ---------------- The Reaper ----------------

    static void ReaperSavedAndOffline()
    {
        var g = DeathGame();
        g.State.Bank.Add("copper_sword", 1);
        g.State.Bank.Add("copper_helmet", 1);
        g.Equip("copper_sword");
        string why;
        g.StartCombat("dragon", out why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(r.ReaperAwaits && r.HasAnything && Reaper.Awaits(g.State), "an offline death leaves him waiting");
        Check(g.State.Reaper.ArrivedUtc < DateTime.UtcNow.AddMinutes(-50), "arrived on the simulated clock (early in the absence)");
        g.GiveToReaper("copper_sword");
        g.State.Reaper.MarkSeconds = 123;
        g.State.Reaper.Offer.Add("copper_helmet");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Reaper.Offer.Count == 1 && back.Reaper.Offer[0] == "copper_helmet", "offer saved");
        Check(back.Reaper.Keep["copper_sword"] == 1 && Math.Abs(back.Reaper.MarkSeconds - 123) < 1e-9, "keep and Mark saved");
        Check(Math.Abs((back.Reaper.ArrivedUtc - g.State.Reaper.ArrivedUtc).TotalSeconds) < 1, "arrival saved");

        // No gear offline: the report says he left his Mark.
        var g2 = DeathGame();
        g2.StartCombat("dragon", out why);
        var r2 = OfflineProgress.Apply(g2, 3600);
        Check(!r2.ReaperAwaits && r2.ReaperMarks == 1, "the Mark is in the report");
    }

    /// <summary>The report's small news: the one line of a kind (fails if there are more), or null.</summary>
    static OfflineNote NoteOf(OfflineReport r, OfflineNoteKind kind)
    {
        var all = r.Notes.FindAll(n => n.Kind == kind);
        Check(all.Count <= 1, "one line about " + kind + ": " + all.Count);
        return all.Count == 0 ? null : all[0];
    }

    static void OfflineNotes()
    {
        // Overtime runs out (it only counts with a worker hired); the skill goes on.
        string why;
        var g = NewGame();
        g.State.Ranks["woodcutting"] = 2;
        g.State.Upgrades["woodcutting_worker2"] = 1;
        Check(g.Boosts("woodcutting").Hired == 1, "a worker is hired");
        g.State.Overtime["woodcutting"] = 200;
        g.StartSkill("woodcutting", "tree_normal", out why);
        var r = OfflineProgress.Apply(g, 3600);
        var n = NoteOf(r, OfflineNoteKind.Overtime);
        Check(n != null && n.Id == "woodcutting" && n.Text == "Woodcutting overtime is over", "overtime over: " + (n == null ? "none" : n.Text));
        Check(r.StopReason == null && r.Notes.Count == 1, "nothing else to say");
        Check(OfflineProgress.Apply(g, 3600).Notes.Count == 0, "and only once");

        // A temp worker's time runs out.
        g = NewGame();
        g.State.TempWorkers["woodcutting"] = 300;
        g.StartSkill("woodcutting", "tree_normal", out why);
        r = OfflineProgress.Apply(g, 3600);
        n = NoteOf(r, OfflineNoteKind.TempWorker);
        Check(n != null && n.Id == "woodcutting" && n.Text == "Woodcutting temp worker's time is up", "temp worker gone: " + (n == null ? "none" : n.Text));
        Check(r.Notes.Count == 1, "nothing else to say");

        // Blessings: the tier you left it at against the tier now.
        var god = content.GodList[0];
        g = NewGame();
        g.State.Favor[god.Id] = Devotion.TierFavor[1] + 1; // Tier II, fades within the hour
        r = OfflineProgress.Apply(g, 3600);
        n = NoteOf(r, OfflineNoteKind.Blessing);
        Check(n != null && n.Id == god.Id && n.Text == god.Name + "'s blessing fell to Tier I", "blessing fell: " + (n == null ? "none" : n.Text));
        Check(r.HasAnything, "that alone is worth a report");
        g.State.Favor[god.Id] = Devotion.TierFavor[0] + 1;
        n = NoteOf(OfflineProgress.Apply(g, 3600), OfflineNoteKind.Blessing);
        Check(n != null && n.Text == god.Name + "'s blessing faded away", "blessing gone: " + (n == null ? "none" : n.Text));
        g.State.Favor[god.Id] = Devotion.TierFavor[1] - 1;
        Check(NoteOf(OfflineProgress.Apply(g, 3600), OfflineNoteKind.Blessing) == null, "same tier: no line");

        // A quest step.
        g = QuestReady();
        g.StartQuest(Lantern);
        g.QuestTalk(Lantern);
        g.StartQuestNode(Lantern);
        n = NoteOf(OfflineProgress.Apply(g, 12 * 3600), OfflineNoteKind.Quest);
        Check(n != null && n.Id == Lantern && n.Text == "Quest step done: " + content.Quest(Lantern).Name, "quest step: " + (n == null ? "none" : n.Text));
    }

    static void OfflineSoulWard()
    {
        var g = DeathGame();
        OpenHall(g);
        g.State.Hall.Souls = 5000;
        Check(g.BuyFromHall(ReaperHall.Ward) == null, "buy the ward");
        string why;
        g.StartCombat("dragon", out why);
        var r = OfflineProgress.Apply(g, 3600);
        Check(!g.State.Hall.Ward && !Reaper.Marked(g.State), "the ward was used, no Mark");
        Check(!r.ReaperAwaits && r.ReaperMarks == 0, "so the report doesn't say he marked you");
        var n = NoteOf(r, OfflineNoteKind.SoulWard);
        Check(n != null && n.Text == "Your Soul Ward turned the Reaper away", "it says the ward held");
    }

    static void OfflineAbilities()
    {
        // Just under the first ability: an hour's fight unlocks it, and opens the first slot if that is on the way.
        var style = SkillIds.Melee;
        var first = content.AbilitiesFor(style)[0];
        foreach (var a in content.AbilitiesFor(style)) if (a.Proficiency > 1 && (first.Proficiency <= 1 || a.Proficiency < first.Proficiency)) first = a;
        var g = NewGame();
        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) g.DevSetLevel(sk, 99);
        g.State.StyleProficiency[style] = XpTable.XpForLevel(first.Proficiency) - 1;
        int before = Abilities.Level(g.State, style), slots = Abilities.Slots(g.State, style);
        Check(before == first.Proficiency - 1, "one level short: " + before);
        string why;
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        var r = OfflineProgress.Apply(g, 1800);
        int after = Abilities.Level(g.State, style);
        var got = r.Notes.FindAll(x => x.Kind == OfflineNoteKind.Ability);
        Check(got.Count > 0 && got.Exists(x => x.Id == first.Id && x.Text == "New ability: " + first.Name), "the new ability is in the report");
        foreach (var a in content.AbilitiesFor(style))
            Check(got.Exists(x => x.Id == a.Id) == (a.Proficiency > before && a.Proficiency <= after), a.Name + " listed only if it was unlocked now");
        int opened = Abilities.Slots(g.State, style) - slots;
        var slot = NoteOf(r, OfflineNoteKind.RotationSlot);
        Check((slot != null) == (opened > 0), "a slot line only when one opened: " + opened);

        // Across a slot's level.
        g.StopAction();
        int next = Abilities.SlotLevels[2];
        g.State.StyleProficiency[style] = XpTable.XpForLevel(next) - 1;
        g.StartCombat("chicken", out why);
        slot = NoteOf(OfflineProgress.Apply(g, 120), OfflineNoteKind.RotationSlot);
        Check(slot != null && slot.Id == style && slot.Text == content.Skill(style).Name + ": a new rotation slot", "slot line: " + (slot == null ? "none" : slot.Text));
    }

    static void OfflineShack()
    {
        var g = NewGame();
        var s = g.State;
        var shack = content.Poi(Shack.PoiId);
        s.PoisExplored.Remove(Shack.PoiId); // NewGame claims the shack
        s.ShackRepairs = 0;
        s.MapCharted.Add(shack.Tile);
        s.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(shack.Level);
        Check(g.SetSurveyTarget("survey_grassland", shack.Tile), "explore it");
        string why;
        Check(g.StartSkill(Cartography.SkillId, "survey_grassland", out why), "start: " + why);
        var r = OfflineProgress.Apply(g, 12 * 3600);
        Check(Shack.Learned(s) && r.ShackFound, "the shack found while away is in the report");
        Check(!OfflineProgress.Apply(g, 3600).ShackFound, "once");
    }
}
