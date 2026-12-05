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

    static int Main()
    {
        Run("XpTable", XpCurve);
        Run("Bank", BankBasics);
        Run("Json round trip", JsonRoundTrip);
        Run("Content validates", ContentValidates);
        Run("Woodcutting gathers into bank", Woodcutting);
        Run("Level requirement blocks node", LevelRequirement);
        Run("Smithing uses mining output and stops when out", SmithingChain);
        Run("Mastery speeds up actions", MasterySpeed);
        Run("Active click speeds up an action", ActiveClick);
        Run("Combat kills, loots and trains", CombatIdle);
        Run("Combat death stops the fight", CombatDeath);
        Run("Save round trip", SaveRoundTrip);
        Run("Newer save version is refused", NewerVersion);
        Run("Profiles: create/list/load/delete", Profiles);
        Run("Profiles: slot limit", ProfileLimit);
        Run("Profiles: corrupt save falls back to backup", CorruptFallback);
        Run("Profiles: missing index is rebuilt", IndexRebuild);
        Run("Offline progress via save/load", OfflineViaSave);
        Run("Offline time is capped and clamped", OfflineCap);
        Run("Offline smithing stops when ores run out", OfflineRunsOut);
        Run("File storage keeps a backup", FileStorage);
        Run("Format helpers", FormatHelpers);
        Run("Selling items", Selling);
        Run("All content has art", ContentArt);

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

    static Game NewGame(int seed = 1)
    {
        return new Game(content, GameState.CreateNew("p1", "Test", T0), new SystemRng(seed));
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
        Check(g.StartCombat("chicken", out why), "start combat");
        g.Tick(600);
        Check(kills > 10, "kills in 10 min: " + kills);
        Check(g.State.Bank.Count("feather") >= kills * 5 && g.State.Bank.Count("bones") == kills, "loot per kill");
        Check(g.State.Skill(SkillIds.Attack).Xp > 0, "attack xp (style)");
        Check(g.State.Skill(SkillIds.Strength).Xp == 0, "no strength xp on attack style");
        Check(g.State.Skill(SkillIds.Hitpoints).Xp > XpTable.XpForLevel(10), "hitpoints xp");
        Check(!g.IsIdle, "still fighting chickens");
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
        g.State.CombatStyle = CombatStyle.Defence;
        g.State.FoodItemId = "shrimp";
        g.State.PlayTimeSeconds = 123.5;
        g.SyncState();
        var json = SaveSerializer.ToJson(g.State);
        var s = SaveSerializer.FromJson(json);
        Check(s.ProfileId == "p1" && s.ProfileName == "Test" && s.CreatedUtc == T0, "header");
        Check(s.Bank.Count("log_normal") == g.State.Bank.Count("log_normal"), "bank");
        Check(s.Skill("woodcutting").Xp == 100 && s.Skill("woodcutting").GetMasteryXp("tree_normal") == g.State.Skill("woodcutting").GetMasteryXp("tree_normal"), "skills + mastery");
        Check(s.Level(SkillIds.Hitpoints) == 10, "hitpoints level kept");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "tree_normal" && Math.Abs(s.CurrentAction.Timer - 1) < 1e-9, "action + timer");
        Check(s.CombatStyle == CombatStyle.Defence && s.FoodItemId == "shrimp" && s.PlayTimeSeconds == 123.5, "settings");
        var g2 = new Game(content, s);
        Check(!g2.IsIdle && g2.CurrentAction.Describe == "Woodcutting: Normal Tree", "action resumes");
    }

    static void NewerVersion()
    {
        var json = SaveSerializer.ToJson(GameState.CreateNew("x", "X", T0)).Replace("\"version\": 1", "\"version\": 999");
        bool threw = false;
        try { SaveSerializer.FromJson(json); } catch (FormatException) { threw = true; }
        Check(threw, "refuses version 999");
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

    static void ProfileLimit()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0), 2);
        pm.Create("a");
        pm.Create("b");
        bool threw = false;
        try { pm.Create("c"); } catch (InvalidOperationException) { threw = true; }
        Check(!pm.CanCreate && threw, "third profile refused");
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
        Check(pm.Load(s.ProfileId).Bank.Count("coins") == 7, "loaded backup");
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
        Check(r.SecondsSimulated < 3600, "stopped simulating early");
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
        }
        finally { Directory.Delete(dir, true); }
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
        // Skills with a work scene (a background strip) need every clip for every node.
        foreach (var sk in content.SkillList)
        {
            if (!File.Exists(art + "Anim/bg_" + sk.Id + ".png")) continue;
            foreach (var n in sk.Nodes)
                foreach (var clip in new[] { "idle", "chop", "fall", "stump", "grow" })
                    if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
        }
        foreach (var id in new[] { "Skills/bank", "Skills/combat", "Characters/player", "Anim/player_chop", "Anim/player_idle" })
            if (!File.Exists(art + id + ".png")) missing.Add(id);
        Check(missing.Count == 0, "missing sprites: " + string.Join(", ", missing.ToArray()));
    }
}
