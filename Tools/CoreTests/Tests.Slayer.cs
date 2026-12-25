using System;
using System.Collections.Generic;
using System.Linq;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

// Slayer's posters, points and shop (Slayer.cs, Game.Slayer.cs) and dungeon runs (Dungeons.cs, Game.Dungeons.cs).
static partial class Tests
{
    const string Cave = "troll_cave";

    /// <summary>A well-armed fighter with plenty of food, the cave open and the poster given.</summary>
    static Game Hunter(int level, int tier, string target = null, int amount = 10, int slayer = 1)
    {
        var g = Fighter(level, tier);
        g.State.Bank.Add("sea_bass", 100000);
        g.SetFood("sea_bass");
        g.DevOpenDungeons();
        if (slayer > 1) g.DevSetLevel(SkillIds.Slayer, slayer);
        if (target != null) SetTask(g, target, amount);
        return g;
    }

    static void SetTask(Game g, string target, int amount)
    {
        bool dungeon = content.Dungeon(target) != null;
        g.State.Slayer.Board.RemoveAll(t => t.TargetId == target);
        g.State.Slayer.Current = new SlayerTask { MonsterId = dungeon ? null : target, DungeonId = dungeon ? target : null, Amount = amount };
    }

    static void Near(double a, double b, double within, string what) { Check(Math.Abs(a - b) <= within, what + ": " + a + ", want " + b); }

    static void SlayerBoard()
    {
        // Nothing to hunt until the first area with something to hunt opens; then a task and a board.
        var g = new Game(content, GameState.CreateNew("p1", "Test", T0), new SystemRng(1));
        string why;
        Check(g.State.Slayer.Current == null && g.State.Slayer.Board.Count == 0, "a fresh profile has no posters");
        Check(!g.StartSlayer(out why) && why.Contains("Training Yard"), "and says what opens Slayer: " + why);
        g.SkipTutorial();
        Check(!Tutorial.Reached(content, g.State, SkillIds.Slayer), "so its page stays away");
        g.State.Stats.Add(Stat.Kills("straw_dummy"), 20);
        g.StartCombat("straw_dummy", out why);
        for (int i = 0; i < 600 && g.State.Slayer.Current == null; i++) g.Tick(1);
        Check(g.State.Slayer.Current != null && Tutorial.Reached(content, g.State, SkillIds.Slayer), "the Outskirts open: a first poster, and the page");

        // Everything open at a level: posters within reach, never the dummies, never two of one, sizes in tens.
        foreach (int level in new[] { 5, 34, 60, 99 })
        {
            g = Fighter(level, 1, level);
            var st = g.State.Slayer;
            st.Current = null; st.Board.Clear();
            g.DevGiveSlayerPoints(1000);
            for (int roll = 0; roll < 40; roll++)
            {
                Check(st.Current != null || roll == 0, "level " + level + ": something to hunt");
                g.SlayerCheck();
                var seen = new HashSet<string> { st.Current.TargetId };
                int within = 0;
                foreach (var t in st.Board)
                {
                    Check(seen.Add(t.TargetId), "level " + level + ": no target twice");
                    var m = content.Monster(t.MonsterId);
                    Check(m != null && m.TaskKills > 0 && m.CombatLevel <= level + GameRules.SlayerLevelsAbove, "level " + level + ": " + t.TargetId + " is within reach");
                    Check(t.Amount % 10 == 0 && t.Amount >= m.TaskKills * (1 - GameRules.SlayerAmountSpread) - 5 && t.Amount <= m.TaskKills * (1 + GameRules.SlayerAmountSpread) + 5, t.TargetId + ": " + t.Amount + " kills");
                    if (m.CombatLevel <= level) within++;
                }
                Check(level < 34 || st.Board.Count == GameRules.SlayerPosters, "level " + level + ": a full board (" + st.Board.Count + ")");
                Check(level < 34 || within > 0, "level " + level + ": at least one at or below you");
                if (level >= 34) Check(g.FreshPosters() == null, "fresh posters: " + g.CanFreshPosters());
            }
        }
        // The first task is the toughest you're a match for.
        g = Fighter(34, 1);
        g.State.Slayer.Current = null; g.State.Slayer.Board.Clear();
        g.SlayerCheck();
        Check(g.State.Slayer.Current.MonsterId == "troll", "level 34 starts on trolls, not " + g.State.Slayer.Current.TargetId);

        // Dungeons join from Slayer 20, once found.
        Check(!Slayer.Targets(content, g.State).Contains(Cave), "no dungeon posters before they're found");
        g = Hunter(45, 4);
        Check(!Slayer.Targets(content, g.State).Contains(Cave), "nor below Slayer " + GameRules.SlayerDungeonLevel);
        g.DevSetLevel(SkillIds.Slayer, GameRules.SlayerDungeonLevel);
        Check(Slayer.Targets(content, g.State).Contains(Cave), "then the cave can be posted");
        Check(!Slayer.Targets(content, Hunter(20, 2, null, 0, 50).State).Contains(Cave), "but not far above your combat level");
    }

    static void SlayerTasks()
    {
        // On the task: XP by its hitpoints, whoever started the fight. Off it: nothing.
        var g = Hunter(50, 5, "troll", 3);
        string why;
        Check(g.StartCombat("goblin", out why), why);
        g.Tick(120);
        Check(g.State.Skill(SkillIds.Slayer).Xp == 0 && g.State.Slayer.Current.Done == 0 && !g.OnSlayerTask, "a goblin isn't what it wants");
        SlayerTask done = null;
        int paid = 0;
        g.SlayerTaskDone += (t, p) => { done = t; paid = p; };
        Check(g.StartCombat("troll", out why) && g.OnSlayerTask, why);
        while (g.State.Stats.Get(Stat.Kills("troll")) < 2) g.Tick(1);
        Check(g.State.Slayer.Current.Done == 2 && done == null, "two of three");
        Near(g.State.Skill(SkillIds.Slayer).Xp, 2 * 400 * GameRules.SlayerXpPerHp, 1e-6, "xp by hitpoints");
        Check(g.State.Stats.Get(Stat.SkillSeconds(SkillIds.Slayer)) > 0 && g.State.Stats.Get(Stat.SkillActions(SkillIds.Slayer)) > 0, "time and actions count");
        Check(RecordBook.OwnSeconds(g.State, SkillIds.Slayer) == 0, "but it is the same time as the style's");
        while (g.State.Stats.Get(Stat.Kills("troll")) < 3) g.Tick(1);
        Check(done != null && done.MonsterId == "troll" && paid == GameRules.SlayerPointsMonster && g.State.Slayer.Points == paid, "three: done and paid");
        Check(g.State.Slayer.Current != null && g.State.Slayer.Current.MonsterId != "troll" && g.State.Slayer.Board.Count == GameRules.SlayerPosters, "the next poster is up, with a new board");
        Check(g.State.Stats.Get(Stat.SlayerTasks) == 1 && g.State.Stats.Get(Stat.SlayerPoints) == paid && g.State.Stats.Get(Stat.SlayerKills) == 3, "counted");
        g.Tick(60);
        Check(((CombatAction)g.CurrentAction).Monster.Id == "troll", "a fight you started yourself stays where it is");

        // Started from the Slayer page, the fight goes on to the next poster, the picked one if there is a pick.
        g = Hunter(50, 5, "troll", 2);
        Check(g.StartSlayer(out why) && ((CombatAction)g.CurrentAction).ForSlayer, "hunt: " + why);
        var pick = g.State.Slayer.Board.Find(t => t != g.SlayerNext());
        Check(g.PickPoster(pick.TargetId) == null && g.SlayerNext() == pick, "picked");
        while (g.State.Stats.Get(Stat.SlayerTasks) < 1) g.Tick(1);
        Check(g.State.Slayer.Current == pick && g.State.Slayer.Picked == null, "the pick is up");
        var fight = (CombatAction)g.CurrentAction;
        Check(fight.Monster.Id == pick.MonsterId && fight.ForSlayer && !fight.MonsterAlive, "and the hunt goes after it, after the usual wait");
        g.Tick(GameRules.MonsterRespawnSeconds + 0.1);
        Check(fight.MonsterAlive && fight.MonsterHp > 0 && g.OnSlayerTask, "there it is");
        // Not into a fight you'd lose: it stays where it is.
        g = Hunter(50, 5, "troll", 1);
        g.State.Slayer.Board.Clear();
        g.State.Slayer.Board.Add(new SlayerTask { MonsterId = "astral_titan", Amount = 10 });
        g.PickPoster("astral_titan");
        g.StartSlayer(out why);
        while (g.State.Stats.Get(Stat.SlayerTasks) < 1) g.Tick(1);
        g.Tick(30);
        Check(g.State.Slayer.Current.MonsterId == "astral_titan" && ((CombatAction)g.CurrentAction).Monster.Id == "troll", "a Deadly poster isn't walked into by itself");
        Check(g.SlayerNext() != null && Slayer.ThreatOf(content, g.State, g.SlayerNext()) != Threat.Deadly, "and never comes next unpicked");

        // Swap: the current poster goes up in its place with what you've done on it, and stays through a new board.
        g = Hunter(50, 5, "troll", 20);
        g.State.Slayer.Current.Done = 7;
        var other = g.State.Slayer.Board[1];
        Check(g.SwapPoster(other.TargetId) == null && g.State.Slayer.Current == other && g.State.Slayer.Board[1].MonsterId == "troll" && g.State.Slayer.Board[1].Done == 7, "swapped, nothing lost");
        g.DevGiveSlayerPoints(GameRules.SlayerRerollPoints);
        Check(g.FreshPosters() == null && g.State.Slayer.Points == 0 && g.State.Slayer.Board.Exists(t => t.MonsterId == "troll" && t.Done == 7), "fresh posters leave the one you've started on");
        Check(g.FreshPosters() != null && g.SwapPoster("nothing") != null && g.PickPoster("nothing") != null, "no points, no such poster");

        // Offline: a hunt works through posters while you're away.
        g = Hunter(60, 6);
        g.StartSlayer(out why);
        var r = OfflineProgress.Apply(g, 10 * 3600);
        Check(g.State.Stats.Get(Stat.SlayerTasks) >= 4 && g.State.Stats.Get(Stat.Deaths) == 0 && ((CombatAction)g.CurrentAction).ForSlayer,
            "ten hours away: " + g.State.Stats.Get(Stat.SlayerTasks) + " tasks, still hunting");
        Check(r.Xp.ContainsKey(SkillIds.Slayer) && g.State.Slayer.Points == g.State.Stats.Get(Stat.SlayerPoints) && g.State.Slayer.Points >= GameRules.SlayerPointsMonster * g.State.Stats.Get(Stat.SlayerTasks), "xp in the report, points in the purse");
        Check(r.SlayerTasks == g.State.Stats.Get(Stat.SlayerTasks) && r.SlayerPoints == g.State.Slayer.Points && r.DungeonRuns == g.State.Stats.Get(Stat.DungeonRunsTotal), "the welcome-back report counts tasks, points and runs");

        // A task is about an hour for a fighter of its level in its tier's gear.
        foreach (var m in content.MonsterList)
        {
            if (m.TaskKills == 0) continue;
            var f = Fighter(m.CombatLevel, Math.Max(1, m.ArmourTier));
            double hours = m.TaskKills * CombatFormulas.SecondsPerKill(content, f.State, m) / 3600;
            Check(hours > 0.3 && hours < 1.6, m.Id + ": a task is about an hour: " + hours.ToString("0.00"));
        }
    }

    static void SlayerShop()
    {
        var g = Hunter(50, 5, "troll", 50);
        var st = g.State.Slayer;
        foreach (var why in new[] { g.CanBuySlayerCharm(), g.CanBuySlayerOutfit(), g.CanFreshPosters(), g.CanTearDown(st.Board[0].TargetId) })
            Check(why != null && why.Contains("points"), "no points: " + why);
        g.DevGiveSlayerPoints(1000);
        // Torn down: gone, replaced, never posted again; three at most; free to put back.
        long points = st.Points;
        for (int i = 0; i < GameRules.SlayerTornMax; i++)
        {
            string id = st.Board[0].TargetId;
            string why = g.TearDown(id);
            if (why != null) { Check(Slayer.Targets(content, g.State).Count <= GameRules.SlayerPosters && i > 0, "too few left to tear down: " + why); break; }
            points -= GameRules.SlayerTearPoints;
            Check(st.Points == points && st.Torn.Contains(id) && !st.Board.Exists(t => t.TargetId == id), id + " torn down");
            for (int k = 0; k < 20; k++) { if (g.FreshPosters() == null) points -= GameRules.SlayerRerollPoints; Check(!st.Board.Exists(t => t.TargetId == id), id + " never comes back"); }
        }
        Check(st.Torn.Count > 0 && Slayer.Targets(content, g.State).Count >= GameRules.SlayerPosters, "the board never runs dry");
        string back = st.Torn.OrderByDescending(id => Slayer.LevelOf(content, id)).First(); // the toughest: a weak one from an old board may be under the pool
        g.PutBackUp(back);
        Check(!st.Torn.Contains(back) && Slayer.Targets(content, g.State).Contains(back), "put back up");

        // The charm: only against what the poster wants, from a pocket.
        g = Hunter(50, 5, "troll", 50);
        g.DevGiveSlayerPoints(GameRules.SlayerCharmPoints);
        var lo = CombatLoadout.Of(content, g.State);
        var troll = content.Monster("troll");
        var goblin = content.Monster("goblin");
        int before = CombatFormulas.PlayerMaxHit(content, g.State, lo, troll), other = CombatFormulas.PlayerMaxHit(content, g.State, lo, goblin);
        Check(g.BuySlayerCharm() == null && g.State.Slayer.Points == 0 && g.State.Bank.Has(Slayer.Charm), "bought");
        Check(g.BuySlayerCharm() == "Already yours", "one is enough");
        Check(CombatFormulas.PlayerMaxHit(content, g.State, lo, troll) == before, "no use in the bank");
        Check(g.Equip(Slayer.Charm), "into a pocket");
        int with = CombatFormulas.PlayerMaxHit(content, g.State, CombatLoadout.Of(content, g.State), troll);
        Check(with >= Math.Floor(before * (1 + GameRules.SlayerCharmDamage)) - 1 && with > before, "hits what it wants harder: " + before + " to " + with);
        Check(CombatFormulas.PlayerMaxHit(content, g.State, CombatLoadout.Of(content, g.State), goblin) == other, "and nothing else");
        Check(Gear.Describe(content.Item(Slayer.Charm).Equip).Contains("10%"), "its line says so: " + Gear.Describe(content.Item(Slayer.Charm).Equip));

        // The outfit: points only.
        string cosmetic = CosmeticDef.OutfitPrefix + Slayer.HunterOutfit;
        g.State.Bank.Add(ItemIds.Coins, 10000000);
        Check(!g.OwnsSlayerOutfit && g.CanBuyCosmetic(cosmetic) == "Bought with Slayer bounty points" && !g.SetOutfit(Slayer.HunterOutfit), "not for coins");
        g.DevGiveSlayerPoints(GameRules.SlayerOutfitPoints);
        Check(g.BuySlayerOutfit() == null && g.OwnsSlayerOutfit && g.State.Slayer.Points == 0 && g.SetOutfit(Slayer.HunterOutfit), "bought and worn");
        Check(g.BuySlayerOutfit() == "Already yours", "once");
        Check(g.State.Stats.Get(Stat.SlayerPointsSpent) == GameRules.SlayerCharmPoints + GameRules.SlayerOutfitPoints, "points spent counted");
    }

    static void SlayerWhy()
    {
        // About half the posters say why, now and then with a line that fits anyone; the words come from the saved key.
        var g = Hunter(50, 5, "troll", 50);
        int said = 0, any = 0, all = 0;
        var seen = new HashSet<string>();
        for (int i = 0; i < 400; i++)
        {
            g.DevGiveSlayerPoints(GameRules.SlayerRerollPoints);
            Check(g.FreshPosters() == null, "fresh posters");
            foreach (var t in g.State.Slayer.Board)
            {
                all++;
                string text = SlayerReasons.Text(t);
                Check((text != null) == (t.Why != null), t.TargetId + ": a reason that can't be read: " + t.Why);
                if (text == null) continue;
                said++;
                seen.Add(text);
                if (t.Why.StartsWith(SlayerReasons.Any + "/")) any++;
                else Check(t.Why.StartsWith(t.TargetId + "/"), "the target's own line: " + t.Why);
                Check(!t.IsDungeon || !t.Why.StartsWith(SlayerReasons.Any), "a dungeon has lines of its own only");
            }
        }
        Check(all == 1200 && Math.Abs(said / (double)all - GameRules.SlayerReasonChance) < 0.06, "how many say why: " + said + " of " + all);
        Check(any > 0 && any < said / 2 && seen.Count > 20, "lines for anyone " + any + ", different lines " + seen.Count);

        // It stays on the poster: over a save, when it's taken up and when it goes back on the board.
        var st = g.State.Slayer;
        st.Board[0].Why = st.Board[0].TargetId + "/1";
        string id = st.Board[0].TargetId, line = SlayerReasons.Of(id)[1];
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Slayer;
        Check(SlayerReasons.Text(back.Board[0]) == line && back.Current.Why == st.Current.Why, "kept in a save");
        Check(g.SwapPoster(id) == null && SlayerReasons.Text(st.Current) == line, "taken along with the poster");
        // Keys of a changed save: another target's line, no such line, nonsense.
        foreach (var bad in new[] { null, "", "chicken", "chicken/", "/1", "goblin/99", "goblin/-1", "goblin/x", "nothing/0", "chicken/0" })
            Check(SlayerReasons.Text(new SlayerTask { MonsterId = "goblin", Amount = 10, Why = bad }) == null, "no reason from " + bad);
    }

    static void SlayerSave()
    {
        var g = Hunter(50, 5, Cave, 6, 40);
        var st = g.State.Slayer;
        g.DevGiveSlayerPoints(500);
        st.Current.Done = 2;
        g.PickPoster(st.Board[1].TargetId);
        g.TearDown(st.Board[0].TargetId);
        string json = SaveSerializer.ToJson(g.State);
        var back = SaveSerializer.FromJson(json).Slayer;
        Check(back.Current.DungeonId == Cave && back.Current.MonsterId == null && back.Current.Amount == 6 && back.Current.Done == 2, "the task");
        Check(back.Board.Count == st.Board.Count && back.Board[0].TargetId == st.Board[0].TargetId && back.Board[2].Amount == st.Board[2].Amount, "the board");
        Check(back.Picked == st.Picked && back.Points == st.Points && back.Torn.Count == 1 && back.Torn[0] == st.Torn[0], "pick, points, torn down");
        // A save from another version: unknown targets go, the rest stays, and a board is posted again.
        string odd = json.Replace("\"" + Cave + "\"", "\"no_such_cave\"").Replace("\"" + st.Torn[0] + "\"", "\"no_such_monster\"");
        var g2 = new Game(content, SaveSerializer.FromJson(odd), new SystemRng(1));
        Check(g2.State.Slayer.Current != null && g2.State.Slayer.Current.TargetId != "no_such_cave" && g2.State.Slayer.Board.Count == GameRules.SlayerPosters
            && g2.State.Slayer.Torn.Count == 0 && g2.State.Slayer.Points == st.Points, "unknown targets dropped, points kept");
        // An older save has no Slayer: a fresh board.
        var d = (Dictionary<string, object>)Json.Parse(json);
        d.Remove("slayer");
        var g3 = new Game(content, SaveSerializer.FromJson(Json.Write(d)), new SystemRng(1));
        Check(g3.State.Slayer.Current != null && g3.State.Slayer.Points == 0 && g3.State.Slayer.Board.Count == GameRules.SlayerPosters, "an older save gets a board");

        // The hunt itself comes back too, and is what Resume goes to.
        g = Hunter(50, 5, "troll", 50);
        string why;
        g.StartSlayer(out why);
        g.Tick(30);
        g.SyncState();
        var g4 = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(((CombatAction)g4.CurrentAction).ForSlayer && ((CombatAction)g4.CurrentAction).Monster.Id == "troll", "still hunting after a reload");
        g4.StopAction();
        SetTask(g4, "goblin", 10);
        Check(g4.ResumeLast(out why) && ((CombatAction)g4.CurrentAction).ForSlayer && ((CombatAction)g4.CurrentAction).Monster.Id == "goblin", "resuming a hunt goes after the poster up now: " + why);
    }

    static void DungeonRuns()
    {
        var cave = content.Dungeon(Cave);
        var g = Fighter(50, 5);
        string why;
        Check(!g.StartDungeon(Cave, out why) && why.Contains("Cartography"), "locked until it's found: " + why);
        Check(!g.StartCombat("cave_hound", out why) && why.Contains(": "), "and its monsters with it: " + why);
        // Exploring its place on the map opens it.
        g.State.PoisExplored.Add(cave.PoiId);
        Check(content.DungeonAt(cave.PoiId) == cave && Dungeons.IsOpen(g.State, cave), "found: open");
        Check(!g.StartCombat("cave_hound", out why) && why.Contains(": "), "its monsters are still only met inside: " + why);
        Check(!g.StartDungeon("no_such_cave", out why), "unknown dungeon");

        // A run below the boss's Slayer level: the ten fights in order, then the small chest, then again.
        g = Hunter(50, 5);
        var met = new List<string>();
        g.MonsterKilled += id => met.Add(id);
        var runs = new List<DungeonRun>();
        g.DungeonCleared += r => runs.Add(r);
        Check(g.StartDungeon(Cave, out why), why);
        var fight = (CombatAction)g.CurrentAction;
        Check(fight.Dungeon == cave && fight.Fight == 0 && fight.Describe == "Combat: Troll Cave" && Dungeons.FightsInRun(g.State, cave) == 10, "in the cave");
        while (runs.Count < 1) g.Tick(1);
        Check(string.Join(",", met.ToArray()) == string.Join(",", cave.Fights.ToArray()), "the fights in order: " + string.Join(",", met.ToArray()));
        Check(!runs[0].Boss && fight.Runs == 1 && fight.OpenedChest == runs[0] && fight.Fight == -1, "the small chest");
        foreach (var d in cave.SmallChest) Check(runs[0].Loot.Exists(l => l.ItemId == d.ItemId && l.Count >= d.Min && l.Count <= d.Max), "small chest: " + d.ItemId);
        while (fight.Fight < 0) g.Tick(0.1);
        Check(fight.Fight == 0 && fight.Monster.Id == cave.Fights[0] && fight.MonsterHp == fight.Monster.Hitpoints && fight.OpenedChest == null, "and round again");
        while (fight.Fight != 2) g.Tick(0.1);
        Check(fight.Monster.Id == "troll_digger" && fight.MonsterAttackSeconds == content.Monster("troll_digger").AttackSeconds, "each at its own pace");

        // At the boss's level: Old Mossback, then the full chest. Counted.
        g = Hunter(50, 5, null, 0, cave.BossSlayerLevel);
        runs.Clear();
        g.DungeonCleared += r => runs.Add(r);
        g.StartDungeon(Cave, out why);
        while (runs.Count < 2) g.Tick(1);
        Check(runs[0].Boss && g.State.Stats.Get(Stat.Kills(cave.BossId)) == 2, "with the boss");
        foreach (var d in cave.Chest) if (d.Chance >= 1) Check(runs[1].Loot.Exists(l => l.ItemId == d.ItemId && l.Count >= d.Min && l.Count <= d.Max), "chest: " + d.ItemId);
        Check(g.State.Stats.Get(Stat.DungeonRuns(Cave)) == 2 && g.State.Stats.Get(Stat.DungeonRunsTotal) == 2, "runs counted");
        // The level that opens the boss, reached mid-run, brings him into that run.
        g = Hunter(50, 5, Cave, 6, cave.BossSlayerLevel - 1);
        g.State.Skill(SkillIds.Slayer).Xp = XpTable.XpForLevel(cave.BossSlayerLevel) - 1;
        g.InvalidateStats();
        g.StartDungeon(Cave, out why);
        fight = (CombatAction)g.CurrentAction;
        while (fight.Runs < 1) g.Tick(1);
        Check(fight.OpenedChest != null && fight.OpenedChest.Boss, "level 35 mid-run: he's at the end of it");
        Check(g.State.Slayer.Current.Done == 1, "one run of the task");

        // Leaving, or falling, loses that run's chest.
        g = Hunter(50, 5);
        g.StartDungeon(Cave, out why);
        g.Tick(200);
        Check(((CombatAction)g.CurrentAction).Fight > 0, "some way in");
        g.StopAction();
        Check(g.State.Stats.Get(Stat.DungeonRunsTotal) == 0, "leaving: no chest");
        g = Fighter(42, ArmourTiers.None);
        g.DevOpenDungeons();
        g.StartDungeon(Cave, out why);
        for (int i = 0; i < 600 && !g.IsIdle; i++) g.Tick(1);
        Check(g.IsIdle && g.State.Stats.Get(Stat.Deaths) == 1 && g.State.Stats.Get(Stat.DungeonRunsTotal) == 0, "falling: out, no chest");
        Check(g.State.LastAction.DungeonId == Cave, "and Resume would go back in");
    }

    static void DungeonTaskAndSave()
    {
        // A dungeon poster: runs count, kills give XP, 15 points, and a hunt moves on at the run's end.
        var g = Hunter(50, 5, Cave, 2, 40);
        string why;
        Check(Slayer.Describe(content, g.State.Slayer.Current) == "clear the Troll Cave 2 times", Slayer.Describe(content, g.State.Slayer.Current));
        Check(g.StartSlayer(out why), why);
        double xp = g.State.Skill(SkillIds.Slayer).Xp, whole = Slayer.Xp(content, g.State, g.State.Slayer.Current);
        while (g.State.Stats.Get(Stat.DungeonRunsTotal) < 2) g.Tick(1);
        Near(g.State.Skill(SkillIds.Slayer).Xp - xp, whole, 1e-3, "the xp the poster said");
        Check(g.State.Slayer.Points == GameRules.SlayerPointsDungeon && g.State.Slayer.Current.MonsterId != null, "paid, and the next is a monster");
        Check(((CombatAction)g.CurrentAction).Dungeon == null && ((CombatAction)g.CurrentAction).Monster.Id == g.State.Slayer.Current.MonsterId, "the hunt leaves the cave for it");

        // Saved mid-run: the same fight of the same run, timers and all.
        g = Hunter(50, 5, null, 0, 40);
        g.StartDungeon(Cave, out why);
        while (((CombatAction)g.CurrentAction).Fight < 4 || !((CombatAction)g.CurrentAction).MonsterAlive) g.Tick(0.7);
        g.SyncState();
        var g2 = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        var a = (CombatAction)g.CurrentAction;
        var b = (CombatAction)g2.CurrentAction;
        Check(b.Dungeon == a.Dungeon && b.Fight == a.Fight && b.Monster == a.Monster && b.MonsterHp == a.MonsterHp, "back at fight " + b.Fight);
        // Saved while the chest is open: the next run starts from the top.
        while (a.OpenedChest == null) g.Tick(0.1);
        g.SyncState();
        g2 = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        b = (CombatAction)g2.CurrentAction;
        Check(b.Fight == -1 && !b.MonsterAlive, "between two runs");
        g2.Tick(GameRules.MonsterRespawnSeconds + 0.1);
        Check(b.Fight == 0 && b.MonsterAlive && b.Monster.Id == a.Dungeon.Fights[0], "a new run");
        // A run that changed since (or a fight out of range) starts over; a dungeon that's gone goes idle.
        g.SyncState();
        g.State.CurrentAction.Fight = 99;
        Check(((CombatAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1)).CurrentAction).Fight == 0, "from the first fight");
        g.State.CurrentAction.DungeonId = "no_such_cave";
        Check(new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1)).IsIdle, "a dungeon that's gone: idle");

        // Offline runs are the same runs: one big tick or many small ones.
        var one = Hunter(50, 5, null, 0, 40);
        var many = Hunter(50, 5, null, 0, 40);
        one.StartDungeon(Cave, out why);
        many.StartDungeon(Cave, out why);
        one.Tick(3600);
        for (int i = 0; i < 3600; i++) many.Tick(1);
        Check(one.State.Stats.Get(Stat.DungeonRunsTotal) == many.State.Stats.Get(Stat.DungeonRunsTotal) && one.State.Coins == many.State.Coins && one.State.Coins > 0, "an hour in one tick or many: the same chests");
        // The estimate is about right, and a run is about ten minutes at its level.
        double runSeconds = Dungeons.RunSeconds(content, one.State, content.Dungeon(Cave));
        double real = 3600 / Math.Max(1, one.State.Stats.Get(Stat.DungeonRunsTotal));
        Check(Math.Abs(runSeconds - real) < real * 0.35, "a run's estimate: " + runSeconds + " against " + real);
        var at = Fighter(Dungeons.CombatLevel(content, content.Dungeon(Cave)), 4);
        at.DevSetLevel(SkillIds.Slayer, 35);
        double minutes = Dungeons.RunSeconds(content, at.State, content.Dungeon(Cave)) / 60;
        Check(minutes > 6 && minutes < 14, "a run at its level: " + minutes.ToString("0.0") + " minutes");
    }

    static void DungeonQueue()
    {
        var g = Hunter(50, 5, null, 0, 40);
        var e = QueueEntry.DefaultFor(content.Dungeon(Cave));
        Check(e.What(content) == "Clear the Troll Cave" && e.LimitText(content) == "1h or 5 runs", e.What(content) + ", " + e.LimitText(content));
        e.StepAmount(-1);
        Check(e.Amount == 4, "runs step by one");
        e.SetAmount(2);
        e.Minutes = 120;
        double sec = g.QueueStopSeconds(e);
        Check(sec > 300 && sec < 3000, "two runs take a while: " + sec);
        Check(g.QueueFindChance(new QueueEntry { Kind = ActionSave.KindCombat, DungeonId = Cave, Limit = QueueLimit.Found, ItemId = "mossback_tusk", Amount = 1 }) > 0.016, "the tusk can be a goal");
        Check(g.Enqueue(e), "queued");
        g.Enqueue(QueueEntry.Combat("goblin", 60));
        g.StartQueue();
        Check(((CombatAction)g.CurrentAction).Dungeon != null, "in the cave");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.QueueActive.DungeonId == Cave && back.QueueActive.Amount == 2, "saved");
        while (((CombatAction)g.CurrentAction).Dungeon != null) g.Tick(5);
        Check(g.State.Stats.Get(Stat.DungeonRunsTotal) == 2 && ((CombatAction)g.CurrentAction).Monster.Id == "goblin", "two runs, then goblins");
        // Locked: the queue says so.
        var fresh = Fighter(50, 5);
        Check(fresh.QueueProblem(QueueEntry.DefaultFor(content.Dungeon(Cave))) != null, "a locked dungeon is a problem");
    }

    /// <summary>An hour in each dungeon at its level: its tier's plate lives (with the boss at his level), no armour dies.</summary>
    static void DungeonHour()
    {
        foreach (var d in content.DungeonList)
            foreach (bool boss in new[] { false, true })
            {
                string what = d.Id + (boss ? " with its boss" : "");
                var on = DungeonHourRun(d, boss, d.ArmourTier, 1);
                Check(on.State.Stats.Get(Stat.Deaths) == 0 && on.State.Stats.Get(Stat.DungeonRuns(d.Id)) > 0, what + ": an hour in its tier's plate, no deaths");
                // Dying bare is likely, not certain: most of a few runs, so other dice (any change to drops) can't flip it.
                int died = 0;
                for (int seed = 1; seed <= 5; seed++)
                    if (DungeonHourRun(d, boss, ArmourTiers.None, seed).State.Stats.Get(Stat.Deaths) > 0) died++;
                Check(died >= 3, what + ": no armour dies within the hour (" + died + " of 5 runs)");
            }
    }

    static Game DungeonHourRun(DungeonDef d, bool boss, int tier, int seed)
    {
        var g = Fighter(boss ? content.Monster(d.BossId).CombatLevel : Dungeons.CombatLevel(content, d), tier, seed);
        g.State.Bank.Add("pike", 100000);
        g.SetFood("pike");
        g.DevOpenDungeons();
        if (boss) g.DevSetLevel(SkillIds.Slayer, d.BossSlayerLevel);
        string why;
        Check(g.StartDungeon(d.Id, out why), why);
        for (int min = 0; min < 60 && g.State.Stats.Get(Stat.Deaths) == 0; min++) g.Tick(60);
        return g;
    }
}
