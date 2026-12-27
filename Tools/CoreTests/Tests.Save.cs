using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void WordSearchFindsWordStarts()
    {
        const string text = "Sound audio Volume  Music \"Sell all\" pop-ups";
        Check(WordSearch.Matches(text, "") && WordSearch.Matches(text, null) && WordSearch.Matches(text, "  "), "no query matches everything");
        Check(WordSearch.Matches(text, "mus vol") && WordSearch.Matches(text, "SOUND"), "any order, any case, words half typed");
        Check(WordSearch.Matches(text, "sell all") && WordSearch.Matches(text, "ups") && WordSearch.Matches(text, "pop-up"), "quotes and dashes start a word");
        Check(!WordSearch.Matches(text, "music level"), "every word has to be there");
        Check(!WordSearch.Matches("Small", "all") && WordSearch.Matches("Small all", "all"), "the middle of a word doesn't count, a later word does");
        Check(!WordSearch.Matches(null, "a") && !WordSearch.Matches("", "a") && !WordSearch.Matches("ba", "a"), "nothing to find it in");
    }

    static void PlayerTextStripsTags()
    {
        Check(Format.PlayerText("<size=200>Bob</size>") == "size=200Bob/size", "tags lose their brackets");
        Check(Format.PlayerText("Plain name") == "Plain name" && Format.PlayerText(null) == null, "plain text and null untouched");
        Check(Game.CleanBankTabName(" <b>Ores ", 1, false) == "bOres", "bank tab names stripped");
        Check(Game.CleanBankTabName("<>", 3, false) == "Tab 3", "all-bracket tab name falls back");
        // Saves written before the rule still load clean.
        var st = GameState.CreateNew("x", "X", T0);
        st.ProfileName = "<color=red>Al";
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(st)).ProfileName == "color=redAl", "loaded profile name stripped");
    }

    static void SkillBarFits()
    {
        // 1166: the room for entries on a 16:9 screen at normal text size.
        var f = SkillBarFit.For(1166, 9, 7);
        Check(f.Lines == 1 && f.Columns == 7 && f.Width == 162, "one line while the fullest section fits, filling the room");
        Check(SkillBarFit.For(1166, 9, 2).Width == SkillBarFit.Max, "a few entries don't stretch across the screen");
        f = SkillBarFit.For(1166, 10, 7);
        Check(f.Lines == 2, "one entry too many in any section gives every section two lines, so the bar keeps its height");
        Check(f.Columns == 5 && f.Total <= 1166, "the second line starts under the first");
        f = SkillBarFit.For(1166, 30, 30);
        Check(f.Lines == 2 && f.Columns == 15 && f.Width == SkillBarFit.MinRow && f.Total > 1166, "past two lines it scrolls instead of shrinking");
        for (int n = 1; n <= 40; n++)
            for (int view = 600; view <= 1700; view += 37)
            {
                f = SkillBarFit.For(view, n, n);
                if (f.Columns * f.Lines < n || f.Width < SkillBarFit.MinCard || f.Width > SkillBarFit.Max)
                    Check(false, n + " entries in " + view + " px: " + f.Lines + " x " + f.Columns + " x " + f.Width);
            }
        f = SkillBarFit.For(1166, 0, 0);
        Check(f.Lines == 1 && f.Columns == 1, "nothing opened yet");
    }

    static void TextSizeCanvas()
    {
        var c = UiScale.For(1920, 1080, UiScale.Normal);
        Check(!c.Portrait && c.Side == 900 && !c.Narrow && !c.Short, "16:9 at normal size is 900 px tall");
        c = UiScale.For(1024, 768, UiScale.Normal);
        Check(c.Side == 900 && c.Narrow, "4:3 at normal size keeps 900 px and slims the top bar");
        c = UiScale.For(1080, 2340, UiScale.Normal);
        Check(c.Portrait && c.Side == 480 && !c.Short, "an upright phone is 480 px wide");
        Check(UiScale.For(1536, 2048, UiScale.Normal).Short, "an upright 3:4 tablet is short");

        Check(UiScale.For(1920, 1080, 2).Side < 900 && UiScale.For(1920, 1080, 0).Side > 900, "Large shrinks the canvas, Small grows it");
        Check(UiScale.For(1080, 2340, 2).Side == 436 && UiScale.For(1080, 2340, 0).Side == 533, "upright too");
        c = UiScale.For(1024, 768, 2);
        Check(c.Side < 900 && c.Side * 1024 / 768 >= UiScale.MinWidth - 1, "Large on 4:3 stops at the narrowest landscape canvas");
        Check(UiScale.For(1000, 990, 2).Side == 900, "Large never ends up smaller than Normal");
        Check(UiScale.For(1920, 1080, 9).Side == UiScale.For(1920, 1080, 2).Side, "an unknown size is clamped");
        Check(UiScale.For(0, 0, 1).Side == 900, "no screen yet: the normal canvas");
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

    static void SaveRoundTrip()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(content.Node("woodcutting", "tree_normal").ActionSeconds * 10 + 1); // 10 chops and 1s into the next
        g.State.FoodItemId = "shrimp";
        g.State.PlayTimeSeconds = 123.5;
        g.SyncState();
        var json = SaveSerializer.ToJson(g.State);
        var s = SaveSerializer.FromJson(json);
        Check(s.ProfileId == "p1" && s.ProfileName == "Test" && s.CreatedUtc == T0, "header");
        Check(s.Bank.Count("log_normal") == g.State.Bank.Count("log_normal"), "bank");
        Check(Math.Abs(s.Skill("woodcutting").Xp - content.Node("woodcutting", "tree_normal").Xp * 10) < 1e-6 && s.Skill("woodcutting").GetProficiencyXp("tree_normal") == g.State.Skill("woodcutting").GetProficiencyXp("tree_normal"), "skills + proficiency");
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

        // The title screen's scene matches the skill panel's: the tool's metal, the crew, a pen animal's care kind.
        Check(pm3.List()[0].ActivityTool == null && pm3.List()[0].ActivityCrew == 1 && pm3.List()[0].ActivityCare == -1, "no tool, crew of one, no care");
        var tool = content.UpgradesForSkill("woodcutting").Find(u => u.Kind == UpgradeKind.Tool);
        s.Upgrades[tool.Id] = 1;
        pm3.Save(s);
        Check(pm3.List()[0].ActivityTool == tool.Material, "the best tool's metal");
        var hen = content.Node("husbandry", "hen");
        s.CurrentAction = new ActionSave { Kind = ActionSave.KindSkill, SkillId = "husbandry", NodeId = hen.Id, PenSlot = 0, Care = (int)CareKind.Groom };
        pm3.Save(s);
        Check(pm3.List()[0].ActivityCare == (int)CareKind.Groom, "tending: the care kind");
        var pm4 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm4.List()[0].ActivityCare == (int)CareKind.Groom && pm4.List()[0].ActivityCrew == 1, "care and crew persisted in index");

        // An index from before care, tool and crew were stored is filled in from the profile file.
        store.Files["profiles"] = store.Files["profiles"].Replace("\"acrew\"", "\"old_acrew\"").Replace("\"acare\"", "\"old_acare\"");
        var pm5 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm5.List()[0].ActivityCare == (int)CareKind.Groom, "old index: care read from the profile");

        // Devotion: the patron and what their pyre burns, so the title screen shows their shrine; an older index is filled in.
        s.CurrentAction = new ActionSave { Kind = ActionSave.KindSkill, SkillId = Devotion.SkillId, NodeId = "pyre_normal" };
        pm5.Save(s);
        Check(pm5.List()[0].ActivityGod == null && pm5.List()[0].ActivityOffering == null, "no patron: no shrine");
        s.Patron = "korrath";
        s.Bank.Add("iron_sword", 1);
        pm5.Save(s);
        Check(pm5.List()[0].ActivityGod == "korrath" && pm5.List()[0].ActivityOffering == "iron_sword", "the patron and the best offering held");
        store.Files["profiles"] = store.Files["profiles"].Replace("\"agod\"", "\"old_agod\"").Replace("\"aoffer\"", "\"old_aoffer\"");
        var pm6 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm6.List()[0].ActivityGod == "korrath" && pm6.List()[0].ActivityOffering == "iron_sword", "old index: the god read from the profile");
        pm6.Save(s);
        Check(new ProfileManager(store, content, new FakeClock(T0)).List()[0].ActivityOffering == "iron_sword", "god and offering persisted in index");

        // Construction: the skill's level, so the title screen's yard has the house as far as it has got; an older index is filled in.
        s.CurrentAction = new ActionSave { Kind = ActionSave.KindSkill, SkillId = Home.SkillId, NodeId = "build_plank" };
        s.Skill(Home.SkillId).Xp = XpTable.XpForLevel(35);
        pm6.Save(s);
        Check(pm6.List()[0].ActivityLevel == 35 && Home.BuildStage(35) == 3, "the house's stage for the title screen");
        store.Files["profiles"] = store.Files["profiles"].Replace("\"alevel\"", "\"old_alevel\"");
        Check(new ProfileManager(store, content, new FakeClock(T0)).List()[0].ActivityLevel == 35, "old index: the level read from the profile");
        pm6.Save(s);
        Check(new ProfileManager(store, content, new FakeClock(T0)).List()[0].ActivityLevel == 35, "the level persisted in index");
        Check(Home.BuildStage(1) == 0 && Home.BuildStage(9) == 0 && Home.BuildStage(10) == 1 && Home.BuildStage(98) == 6 && Home.BuildStage(99) == 7, "the house's stages by level");
    }

    static void ProfileLooks()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        Check(pm.List()[0].Look.Signature() == new CharacterLook().Signature(), "new profile: default look");
        s.Look.Outfit = "wizard";
        s.Look.Weapon = "none";
        s.Look.Picked[LookPart.Tunic] = "navy";
        pm.Save(s);
        var sig = s.Look.Signature();
        Check(pm.List()[0].Look.Signature() == sig, "the summary carries the look");
        s.Look.Outfit = "robe";
        Check(pm.List()[0].Look.OutfitWorn().Id == "wizard", "the summary has its own copy");
        s.Look.Outfit = "wizard";

        var pm2 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm2.List()[0].Look.Signature() == sig, "persisted in index");

        // An index from before looks were stored is filled in from the profile file.
        store.Files["profiles"] = store.Files["profiles"].Replace("\"look\"", "\"old_look\"");
        var pm3 = new ProfileManager(store, content, new FakeClock(T0));
        Check(pm3.List().Count == 1 && pm3.List()[0].Look.Signature() == sig, "old index upgraded");

        var bad = CharacterLook.FromJson(new Dictionary<string, object> { { "parts", "x" }, { "outfit", 5L } });
        Check(bad.OutfitWorn() == CharacterLooks.Outfits[0] && bad.Picked.Count == 0, "malformed look reads as the default");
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
        tmp = pm.Import(ProfileManager.OldNamePrefix + code.Substring(ProfileManager.ExportPrefix.Length)).ProfileId;
        Check(pm.Load(tmp).Bank.Count("coins") == 1234, "old-name (ROVLEM2) code imports");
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

    static void FileStorage()
    {
        var dir = Path.Combine(Path.GetTempPath(), "lemrov_test_" + Guid.NewGuid().ToString("N"));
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

    // Tools/CoreTests/Saves/v1.json to v4.json were written by the game at those versions (built from the
    // commits before 671eb8b and 3bc54d0, v3 from the one before Melee replaced Attack/Strength/Defence, v4 from the one before 623d484). Never regenerate them with today's code.
    static void RealOldSaves()
    {
        var v1 = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v1.json"));
        Check(v1.ProfileId == "v1sample" && v1.ProfileName == "Old Timer", "v1: profile");
        Check(v1.Bank.Count("coins") == 1234 && v1.Bank.Count("log_normal") == 101, "v1: bank");
        Check(Math.Abs(v1.Skill("woodcutting").Xp - 1000) < 1e-9 && Math.Abs(v1.Skill("woodcutting").GetProficiencyXp("tree_normal") - 900 * (GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond)) < 1e-6, "v1: skill xp and proficiency (scaled by v26)");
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
        Check(!g4.IsIdle && g4.CurrentAction is CombatAction && PlayerHealth.Current(content, v4) <= PlayerHealth.Max(content, v4), "v4: fight resumes, hp within the new maximum");
        // And they save at the current version.
        Check(SaveSerializer.ToJson(v2).Contains("\"version\": " + SaveSerializer.CurrentVersion), "re-saved at current version");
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

    static void SaveStatsPets()
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        g.Now = () => T0;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(content.Node("woodcutting", "tree_normal").ActionSeconds * 3); // 3 chops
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
        // The Crafting node that searched nests is gone: actions, queue steps and proficiency on it are dropped.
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
        Check(!s.Skill("crafting").ProficiencyXp.ContainsKey("search_bird_nest") && s.Skill("crafting").ProficiencyXp.ContainsKey("craft_totem_normal") && s.Skill("crafting").Xp == 500,
            "its proficiency goes, Crafting XP stays");
    }

    static void MigrateV17Proficiency()
    {
        // Mastery was renamed Proficiency: the save key, two achievements and a talent move to their new names.
        var d = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("old", "Old", T0)));
        d["version"] = 17L;
        Json.GetObject(d, "skills")["woodcutting"] = new Dictionary<string, object> { { "xp", 0.0 },
            { "mastery", new Dictionary<string, object> { { "tree_normal", 900.0 } } } };
        d["achievements"] = new Dictionary<string, object> { { "mastery_50", "2024-01-01T00:00:00Z" } };
        d["talents"] = new Dictionary<string, object> { { "melee_weapon_mastery", 3L } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(Math.Abs(s.Skill("woodcutting").GetProficiencyXp("tree_normal") - 900 * (GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond)) < 1e-6, "proficiency XP kept (scaled by v26)");
        Check(s.Achievements.ContainsKey("proficiency_50") && !s.Achievements.ContainsKey("mastery_50"), "achievement renamed");
        Check(s.Talents.ContainsKey("melee_weapon_proficiency") && s.Talents["melee_weapon_proficiency"] == 3 && !s.Talents.ContainsKey("melee_weapon_mastery"), "talent renamed");
    }

    static void MigrateV18Geode()
    {
        // The Sapphire Geode is gone: an action, queue step, foreman, daily task, proficiency and node stats on it are
        // dropped; Mining XP, other nodes and the coal and sapphires it gave stay.
        var st = GameState.CreateNew("old", "Old", T0);
        st.Skill("mining").Xp = 9000;
        st.Bank.Add("sapphire", 3);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 18L;
        Func<string, Dictionary<string, object>> step = node => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", "mining" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "mining" }, { "node", "rock_geode" }, { "timer", 0.5 } };
        d["queueActive"] = step("rock_geode");
        d["queue"] = new List<object> { step("rock_geode"), step("rock_coal") };
        d["foremen"] = new Dictionary<string, object> { { "mining", new Dictionary<string, object> { { "node", "rock_geode" }, { "timer", 1.0 } } } };
        Json.GetObject(Json.GetObject(d, "skills"), "mining")["proficiency"] = new Dictionary<string, object> { { "rock_geode", 100.0 }, { "rock_coal", 50.0 } };
        Json.GetObject(d, "stats")["node.actions.rock_geode"] = 40.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.CurrentAction == null && s.QueueActive == null && s.Foremen.Count == 0, "action, running step and foreman dropped");
        Check(s.Queue.Count == 1 && s.Queue[0].NodeId == "rock_coal", "other steps kept");
        Check(!s.Skill("mining").ProficiencyXp.ContainsKey("rock_geode") && s.Skill("mining").ProficiencyXp.ContainsKey("rock_coal") && s.Skill("mining").Xp == 9000,
            "its proficiency goes, Mining XP stays");
        Check(s.Stats.Get(Stat.NodeActions("rock_geode")) == 0 && s.Bank.Count("sapphire") == 3, "its node stats go, its sapphires stay");
    }

    static void MigrateV19Rams()
    {
        // The Golden Ram is the Sheep's rare now: a bought ram becomes a Bison, a Sun Ram a White Bison, a Cloud Sheep
        // the Golden Ram; the ram's meat, dish and recipes become the bison's. Pens, bank and stats follow.
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 19L;
        d["bank"] = new List<object> {
            new Dictionary<string, object> { { "id", "golden_ram" }, { "n", 2L } }, new Dictionary<string, object> { { "id", "cloud_sheep" }, { "n", 1L } },
            new Dictionary<string, object> { { "id", "sun_ram" }, { "n", 1L } }, new Dictionary<string, object> { { "id", "golden_roast" }, { "n", 5L } } };
        var slots = Json.GetArray(Json.GetObject(d, "pens"), "slots");
        ((Dictionary<string, object>)slots[0])["animal"] = "cloud_sheep";
        ((Dictionary<string, object>)slots[1])["animal"] = "golden_ram";
        Json.GetObject(d, "stats")["item.gained.golden_ram"] = 3.0;
        Json.GetObject(d, "stats")["node.actions.butcher_golden_ram"] = 4.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Bank.Count("bison") == 2 && s.Bank.Count("golden_ram") == 1 && s.Bank.Count("white_bison") == 1 && s.Bank.Count("bison_roast") == 5,
            "bank: rams become bison, the cloud sheep the golden ram");
        Check(s.Bank.Count("cloud_sheep") == 0 && s.Bank.Count("sun_ram") == 0 && s.Bank.Count("golden_roast") == 0, "old ids gone");
        Check(s.Pens[0].AnimalId == "golden_ram" && s.Pens[1].AnimalId == "bison", "pens follow");
        Check(s.Stats.Get(Stat.ItemGained("bison")) == 3 && s.Stats.Get(Stat.NodeActions("butcher_bison")) == 4, "stats follow");
    }

    static void MigrateV29Leather()
    {
        // The leather tiers were reordered: each piece becomes the one worn at the same level now, in one pass, wherever it is
        // named. Hides stay what they are but the Tanned Hide, now the Fox Pelt. Work follows its hide where the set still exists.
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 29L;
        Func<string, long, object> stack = (id, n) => new Dictionary<string, object> { { "id", id }, { "n", n } };
        d["bank"] = new List<object> { stack("studded_body", 1), stack("hardleather_body", 2), stack("bogleather_coif", 3), stack("scaleleather_chaps", 4), stack("frostfur_body", 5),
            stack("trollhide_body", 6), stack("hide_tanned", 7), stack("hide_hard", 8), stack("hide_bog", 9), stack("hide_scale", 10), stack("hide_frost", 11) };
        d["bankOrder"] = new List<object> { "studded_body", "hardleather_body", "frostfur_body" };
        d["equipment"] = new Dictionary<string, object> { { "Head", "hardleather_coif" }, { "Legs", "frostfur_chaps" } };
        Func<string, object> step = node => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", "crafting" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_hardleather_body" }, { "timer", 0.5 } };
        d["lastAction"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_frostfur_body" } };
        d["queue"] = new List<object> { step("craft_studded_coif"), step("craft_frostfur_coif"), step("craft_bogleather_body"), step("craft_thread") };
        Json.GetObject(d, "skills")["crafting"] = new Dictionary<string, object> { { "xp", 500000.0 },
            { "proficiency", new Dictionary<string, object> { { "craft_studded_body", 10.0 }, { "craft_hardleather_body", 20.0 }, { "craft_frostfur_body", 30.0 } } } };
        Json.GetObject(d, "stats")["item.gained.hardleather_body"] = 3.0;
        Json.GetObject(d, "stats")["node.actions.craft_studded_body"] = 4.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Bank.Count("hardleather_body") == 1 && s.Bank.Count("snakeskin_body") == 2 && s.Bank.Count("pigskin_coif") == 3 && s.Bank.Count("frostfur_chaps") == 4
            && s.Bank.Count("shadowhide_body") == 5 && s.Bank.Count("crocskin_body") == 6 && s.Bank.Count("frostfur_body") == 0, "bank: each piece is its tier's now");
        Check(s.Bank.Count("hide_fox") == 7 && s.Bank.Count("hide_hard") == 8 && s.Bank.Count("hide_bog") == 9 && s.Bank.Count("hide_stone") == 10 && s.Bank.Count("hide_frost") == 11, "hides stay, the tanned one a Fox Pelt (and the scales a later tier's hide)");
        Check(Gear.Worn(s, EquipSlot.Head) == "snakeskin_coif" && Gear.Worn(s, EquipSlot.Legs) == "shadowhide_chaps", "worn pieces follow");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "craft_hardleather_body", "crafting Hard Leather goes on with its Thick Hides");
        Check(s.LastAction != null && s.LastAction.NodeId == "craft_frostfur_body", "and what you did last");
        Check(s.Queue.Count == 4 && s.Queue[0].NodeId == "craft_hardleather_coif" && s.Queue[1].NodeId == "craft_frostfur_coif" && s.Queue[2].NodeId == "craft_pigskin_body" && s.Queue[3].NodeId == "craft_thread", "so does the queue");
        var prof = s.Skill("crafting").ProficiencyXp;
        Check(prof["craft_hardleather_body"] == 10 && prof["craft_snakeskin_body"] == 20 && prof["craft_shadowhide_body"] == 30 && !prof.ContainsKey("craft_frostfur_body"), "proficiency follows the tier");
        Check(s.Stats.Get(Stat.ItemGained("snakeskin_body")) == 3 && s.Stats.Get(Stat.NodeActions("craft_hardleather_body")) == 4, "stats follow");
        // Nobody's gear gets weaker: the same level and tier as before, for every set.
        foreach (var t in new[] { new { To = "hardleather", Tier = 2 }, new { To = "snakeskin", Tier = 3 }, new { To = "pigskin", Tier = 4 }, new { To = "frostfur", Tier = 6 }, new { To = "shadowhide", Tier = 8 } })
            Check(content.Item(t.To + "_body").Equip.ArmourTier == t.Tier, t.To + " is tier " + t.Tier);
    }

    static void MigrateV30Robes()
    {
        // Sorcery's robes took their fabric's name: each piece becomes the one worn at the same level, wherever it is named (v31 -> v32 renamed some again).
        var names = new[] { new[] { "apprentice", "linen" }, new[] { "initiate", "cotton" }, new[] { "adept", "wool" }, new[] { "scholar", "thistledown" }, new[] { "mystic", "lotus" },
            new[] { "sage", "seasilk" }, new[] { "arcane", "mothsilk" }, new[] { "archmage", "nightbloom" }, new[] { "void", "emberweave" }, new[] { "astral", "astral" } };
        var pieces = new[] { "_hat", "_robe_bottom", "_robe_top" };
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 30L;
        Func<string, long, object> stack = (id, n) => new Dictionary<string, object> { { "id", id }, { "n", n } };
        var bank = new List<object> { stack("cloth", 70), stack("wool", 71), stack("glyph_void", 72) };
        for (int i = 0; i < names.Length; i++) for (int k = 0; k < 3; k++) bank.Add(stack(names[i][0] + pieces[k], 1 + i * 3 + k));
        d["bank"] = bank;
        d["equipment"] = new Dictionary<string, object> { { "Head", "adept_hat" }, { "Body", "void_robe_top" } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_sage_hat" }, { "timer", 0.5 } };
        Json.GetObject(d, "skills")["crafting"] = new Dictionary<string, object> { { "xp", 500000.0 }, { "proficiency", new Dictionary<string, object> { { "craft_mystic_hat", 10.0 }, { "craft_cloth", 20.0 } } } };
        Json.GetObject(d, "stats")["item.gained.archmage_robe_top"] = 3.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        for (int i = 0; i < names.Length; i++)
            for (int k = 0; k < 3; k++)
            {
                string to = names[i][1] + pieces[k];
                Check(s.Bank.Count(to) == 1 + i * 3 + k, names[i][0] + pieces[k] + " is " + to + " now: " + s.Bank.Count(to));
                Check(content.Item(to).Equip.ArmourTier == i + 1, to + " is still tier " + (i + 1));
            }
        Check(s.Bank.Count("cloth") == 70 && s.Bank.Count("wool") == 71 && s.Bank.Count("glyph_void") == 72, "cloth, wool and glyphs stay");
        Check(Gear.Worn(s, EquipSlot.Head) == "wool_hat" && Gear.Worn(s, EquipSlot.Body) == "emberweave_robe_top", "worn pieces follow");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "craft_seasilk_hat", "so does what you were making");
        var prof = s.Skill("crafting").ProficiencyXp;
        Check(prof["craft_lotus_hat"] == 10 && prof["craft_cloth"] == 20 && s.Stats.Get(Stat.ItemGained("nightbloom_robe_top")) == 3, "and proficiency and statistics");
    }

    static void MigrateV31Sets()
    {
        // Every basic set is made from something you gather: each replaced piece becomes the one worn at the same level, in one pass (Shroud is
        // Wool while Wool is Thistledown), and the materials that made only a set that's gone become its tier's new one.
        var names = new[] { new[] { "trollhide", "crocskin", "5" }, new[] { "wyvernhide", "stonehide", "7" }, new[] { "drakehide", "mammoth", "9" }, new[] { "shroud", "wool", "3" }, new[] { "wool", "thistledown", "4" },
            new[] { "spidersilk", "lotus", "5" }, new[] { "harpy", "seasilk", "6" }, new[] { "wispweave", "nightbloom", "8" }, new[] { "phoenix", "emberweave", "9" } };
        var stuff = new[] { new[] { "cloth_spider", "cloth_lotus" }, new[] { "cloth_harpy", "cloth_seasilk" }, new[] { "cloth_wisp", "cloth_nightbloom" }, new[] { "cloth_phoenix", "cloth_ember" }, new[] { "hide_scale", "hide_stone" },
            new[] { "hide_troll", "hide_troll" }, new[] { "hide_wyvern", "hide_wyvern" }, new[] { "hide_drake", "hide_drake" }, new[] { "cloth_moth", "cloth_moth" }, new[] { "wool", "wool" } };
        Func<int, string[]> pieces = i => i < 3 ? new[] { "_coif", "_chaps", "_body" } : new[] { "_hat", "_robe_bottom", "_robe_top" };
        var d = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("old", "Old", T0)));
        d["version"] = 31L;
        Func<string, long, object> stack = (id, n) => new Dictionary<string, object> { { "id", id }, { "n", n } };
        var bank = new List<object> { stack("cloth_wool", 40), stack("cloth_shroud", 2) };
        for (int i = 0; i < names.Length; i++) for (int k = 0; k < 3; k++) bank.Add(stack(names[i][0] + pieces(i)[k], 1 + i * 3 + k));
        for (int i = 0; i < stuff.Length; i++) bank.Add(stack(stuff[i][0], 50 + i));
        d["bank"] = bank;
        d["equipment"] = new Dictionary<string, object> { { "Head", "shroud_hat" }, { "Body", "wool_robe_top" }, { "Legs", "wyvernhide_chaps" } };
        Func<string, object> step = node => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", "crafting" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_wool_hat" }, { "timer", 0.5 } };
        d["queue"] = new List<object> { step("craft_shroud_hat"), step("craft_spidersilk_hat"), step("craft_wool_robe_top"), step("craft_wyvernhide_body") };
        Json.GetObject(d, "skills")["crafting"] = new Dictionary<string, object> { { "xp", 500000.0 }, { "proficiency", new Dictionary<string, object> { { "craft_shroud_hat", 10.0 }, { "craft_wool_hat", 20.0 }, { "craft_cloth_wool", 30.0 } } } };
        Json.GetObject(d, "stats")["item.gained.phoenix_robe_top"] = 3.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        for (int i = 0; i < names.Length; i++)
            for (int k = 0; k < 3; k++)
            {
                string to = names[i][1] + pieces(i)[k];
                Check(s.Bank.Count(to) == 1 + i * 3 + k, names[i][0] + pieces(i)[k] + " is " + to + " now: " + s.Bank.Count(to));
                Check(content.Item(to).Equip.ArmourTier.ToString() == names[i][2], to + " is still tier " + names[i][2]);
            }
        for (int i = 0; i < stuff.Length; i++) Check(s.Bank.Count(stuff[i][1]) == 50 + i, stuff[i][0] + " is " + stuff[i][1] + ": " + s.Bank.Count(stuff[i][1]));
        Check(s.Bank.Count("cloth_wool") == 42, "Shroud joins the Wool Cloth: " + s.Bank.Count("cloth_wool"));
        Check(Gear.Worn(s, EquipSlot.Head) == "wool_hat" && Gear.Worn(s, EquipSlot.Body) == "thistledown_robe_top" && Gear.Worn(s, EquipSlot.Legs) == "stonehide_chaps", "worn pieces follow");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "craft_wool_hat", "sewing Wool goes on with its cloth");
        Check(s.Queue.Count == 4 && s.Queue[0].NodeId == "craft_wool_hat" && s.Queue[1].NodeId == "craft_lotus_hat" && s.Queue[2].NodeId == "craft_wool_robe_top" && s.Queue[3].NodeId == "craft_stonehide_body", "so does the queue");
        var prof = s.Skill("crafting").ProficiencyXp;
        Check(prof["craft_wool_hat"] == 10 && prof["craft_thistledown_hat"] == 20 && prof["craft_cloth_wool"] == 30 && s.Stats.Get(Stat.ItemGained("emberweave_robe_top")) == 3, "proficiency and statistics follow the tier");
    }

    static void MigrateV32Mirecroc()
    {
        // The Crocskin set has boots of its own: Hunter's pair, and what you were making of it, is the Mirecroc Boots now.
        var d = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("old", "Old", T0)));
        d["version"] = 32L;
        d["bank"] = new List<object> { new Dictionary<string, object> { { "id", "crocskin_boots" }, { "n", 2L } }, new Dictionary<string, object> { { "id", "crocskin_body" }, { "n", 1L } } };
        d["equipment"] = new Dictionary<string, object> { { "Boots", "crocskin_boots" }, { "Head", "crocskin_coif" } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_crocskin_boots" }, { "timer", 0.5 } };
        Json.GetObject(d, "skills")["crafting"] = new Dictionary<string, object> { { "xp", 500000.0 }, { "proficiency", new Dictionary<string, object> { { "craft_crocskin_boots", 10.0 } } } };
        Json.GetObject(d, "stats")["item.gained.crocskin_boots"] = 3.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Bank.Count("mirecroc_boots") == 2 && s.Bank.Count("crocskin_boots") == 0 && s.Bank.Count("crocskin_body") == 1, "bank: the boots alone are renamed");
        Check(Gear.Worn(s, EquipSlot.Boots) == "mirecroc_boots" && Gear.Worn(s, EquipSlot.Head) == "crocskin_coif", "worn: too");
        Check(content.Item("mirecroc_boots").Equip.Effect == GearEffect.Shelter && content.Item("crocskin_boots").Equip.Effect == GearEffect.None, "and it still does what it did");
        Check(s.CurrentAction != null && s.CurrentAction.NodeId == "craft_mirecroc_boots", "the work goes on");
        Check(s.Skill("crafting").ProficiencyXp["craft_mirecroc_boots"] == 10 && s.Stats.Get(Stat.ItemGained("mirecroc_boots")) == 3, "proficiency and statistics follow");
    }

    static void MigrateV34Parchment()
    {
        // Parchment is Cartography's now: proficiency, the picked bark and statistics follow it. Work on it goes on from Cartography
        // 25; below that it's dropped, and everything else in the queue stays.
        const string from = "inscribe_parchment", to = "draw_parchment";
        foreach (int level in new[] { 24, 25 })
        {
            var st = GameState.CreateNew("old", "Old", T0);
            st.Skill("inscription").Xp = XpTable.XpForLevel(27);
            st.Skill("cartography").Xp = XpTable.XpForLevel(level);
            st.Bank.Add("parchment", 12);
            var d = Json.ParseObject(SaveSerializer.ToJson(st));
            d["version"] = 34L;
            Func<string, Dictionary<string, object>> step = node => new Dictionary<string, object> {
                { "kind", "skill" }, { "skill", "inscription" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
            d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "inscription" }, { "node", from }, { "timer", 0.5 } };
            d["queueActive"] = step(from);
            d["queue"] = new List<object> { step(from), step("inscribe_fire") };
            Json.GetObject(Json.GetObject(d, "skills"), "inscription")["proficiency"] = new Dictionary<string, object> { { from, 40.0 }, { "inscribe_fire", 50.0 } };
            d["materials"] = new Dictionary<string, object> { { from, "bark_inscription" }, { "inscribe_fire", "bark_inscription" } };
            var stats = Json.GetObject(d, "stats");
            stats[Stat.NodeActions(from)] = 7.0;
            stats[Stat.NodeActions("inscribe_fire")] = 3.0;

            var s = SaveSerializer.FromJson(Json.Write(d));
            string at = "Cartography " + level + ": ";
            Check(s.Bank.Count("parchment") == 12 && XpTable.LevelForXp(s.Skill("inscription").Xp) == 27, at + "the parchment and the XP stay");
            Check(s.Skill("cartography").ProficiencyXp[to] == 40 && !s.Skill("inscription").ProficiencyXp.ContainsKey(from), at + "its proficiency moves");
            Check(s.Skill("inscription").ProficiencyXp["inscribe_fire"] == 50 && s.NodeMaterials["inscribe_fire"] == "bark_inscription", at + "the other recipes keep theirs");
            Check(s.NodeMaterials[to] == "bark_inscription" && !s.NodeMaterials.ContainsKey(from), at + "the picked bark moves");
            Check(s.Stats.Get(Stat.NodeActions(to)) == 7 && s.Stats.Get(Stat.NodeActions(from)) == 0 && s.Stats.Get(Stat.NodeActions("inscribe_fire")) == 3, at + "its statistics move");
            bool open = level >= 25;
            Check(open ? s.CurrentAction != null && s.CurrentAction.SkillId == "cartography" && s.CurrentAction.NodeId == to : s.CurrentAction == null, at + "the work on it " + (open ? "goes on" : "stops"));
            Check(s.Queue.Count == (open ? 2 : 1) && s.Queue[s.Queue.Count - 1].NodeId == "inscribe_fire", at + "its queue steps too: " + s.Queue.Count);
            Check(!open || s.Queue[0].SkillId == "cartography" && s.Queue[0].NodeId == to, at + "a step on it is Cartography's");
            var g = new Game(content, s, new SystemRng(1));
            g.Tick(1);
        }
    }

    static void MigrateV33RankItems()
    {
        // The 20 things a rank was claimed with are no items any more: they pay out what they sold for, and work on their
        // recipes is dropped. The ranks themselves go too (v36).
        var st = GameState.CreateNew("old", "Old", T0);
        foreach (var x in new[] { new { S = "mining", L = 45 }, new { S = "fishing", L = 12 }, new { S = "cooking", L = 50 }, new { S = "sailing", L = 61 }, new { S = "thieving", L = 70 }, new { S = "farming", L = 65 } })
            st.Skill(x.S).Xp = XpTable.XpForLevel(x.L);
        st.Bank.Add(ItemIds.Coins, 100);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 33L;
        Func<string, long, object> have = (id, n) => new Dictionary<string, object> { { "id", id }, { "n", n } };
        Json.GetArray(d, "bank").AddRange(new[] { have("mine_cart", 3), have("rowboat", 2), have("iron_stove", 1), have("skiff", 1), have("ship", 1), have("wheelbarrow", 2), have("log_oak", 9) });
        d["locked"] = new List<object> { "mine_cart", "log_oak" };
        d["bankOrder"] = new List<object> { "rowboat", "log_oak", "ship" };
        d["bankSeen"] = new List<object> { "skiff" };
        d["bankTabs"] = new List<object> { new Dictionary<string, object> { { "name", "Boats" }, { "icon", "ship" }, { "items", new List<object> { "ship", "log_oak" } } } };
        Func<string, string, Dictionary<string, object>> step = (skill, node) => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", skill }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "smithing" }, { "node", "smith_mine_cart" }, { "timer", 0.5 } };
        d["lastAction"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "smithing" }, { "node", "smith_mine_cart" } };
        d["queueActive"] = step("smithing", "smith_mine_cart");
        d["queue"] = new List<object> { step("crafting", "craft_altar"), step("mining", "rock_coal") };
        Json.GetObject(d, "skills")["crafting"] = new Dictionary<string, object> { { "xp", 5000.0 }, { "proficiency", new Dictionary<string, object> { { "craft_rowboat", 40.0 }, { "craft_thread", 50.0 } } } };
        Json.GetObject(d, "daily")["tasks"] = new List<object> { new Dictionary<string, object> { { "kind", "DoNode" }, { "skill", "crafting" }, { "target", "craft_skiff" }, { "amount", 5L } } };
        var stats = Json.GetObject(d, "stats");
        stats["item.gained.mine_cart"] = 3.0;
        stats["node.actions.smith_mine_cart"] = 3.0;
        stats["node.actions.craft_thread"] = 7.0;

        var s = SaveSerializer.FromJson(Json.Write(d));
        // Three carts (200), two rowboats (200), the stove (160), the skiff (400), the ship (2,500) and two wheelbarrows (140).
        Check(s.Coins == 100 + 600 + 400 + 160 + 400 + 2500 + 280, "they pay out: " + s.Coins);
        Check(!SaveSerializer.ToJson(s).Contains("\"ranks\""), "no ranks are kept");
        foreach (var id in new[] { "mine_cart", "rowboat", "iron_stove", "skiff", "ship", "wheelbarrow" }) Check(s.Bank.Count(id) == 0, id + " is out of the bank");
        Check(s.Bank.Count("log_oak") == 9 && s.LockedItems.Contains("log_oak") && s.LockedItems.Count == 1, "the rest stays, locks too");
        Check(string.Join(",", s.BankOrder.ToArray()) == "log_oak" && !s.BankSeen.Contains("skiff"), "bank order and marks");
        Check(s.BankTabs.Count == 1 && s.BankTabs[0].IconId == null && s.BankTabs[0].Items.Count == 1 && s.BankTabs[0].Items[0] == "log_oak", "a bank tab keeps what's left");
        Check(s.CurrentAction == null && s.LastAction == null && s.QueueActive == null && s.Queue.Count == 1 && s.Queue[0].NodeId == "rock_coal", "work on their recipes is dropped");
        Check(s.Daily.Tasks.Count == 0, "and a daily task for one");
        Check(!s.Skill("crafting").ProficiencyXp.ContainsKey("craft_rowboat") && s.Skill("crafting").ProficiencyXp.ContainsKey("craft_thread") && s.Skill("crafting").Xp == 5000, "proficiency goes, XP stays");
        Check(s.Stats.Get(Stat.ItemGained("mine_cart")) == 0 && s.Stats.Get(Stat.NodeActions("smith_mine_cart")) == 0 && s.Stats.Get(Stat.NodeActions("craft_thread")) == 7, "statistics");
    }

    static void MigrateV35Ranks()
    {
        // Ranks are gone. Every node they locked needs its level anyway: what was open stays open, a rank not bought yet stops
        // mattering, hired workers and open plots stay. A thing kept for a rank not reached yet (since v34) pays out.
        var st = GameState.CreateNew("old", "Old", T0);
        foreach (var x in new[] { new { S = "mining", L = 45 }, new { S = "woodcutting", L = 62 }, new { S = "farming", L = 41 }, new { S = "fishing", L = 12 } })
            st.Skill(x.S).Xp = XpTable.XpForLevel(x.L);
        st.Upgrades["woodcutting_worker2"] = 1;
        st.FarmPlots[5].Open = true;
        st.Bank.Add(ItemIds.Coins, 100);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 35L;
        d["ranks"] = new Dictionary<string, object> { { "woodcutting", 2L }, { "farming", 1L } };
        d["rankThings"] = new List<object> { "rowboat", "hunting_blind", "log_oak" };
        d["seedRanks"] = true;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Coins == 100 + 200 + 180, "the rowboat and the hunting blind pay out, nothing else: " + s.Coins);
        var json = SaveSerializer.ToJson(s);
        foreach (var key in new[] { "ranks", "rankThings", "seedRanks" }) Check(!json.Contains("\"" + key + "\""), key + " is gone from the save");
        Check(SaveSerializer.FromJson(json).Coins == s.Coins, "paid once");
        var g = new Game(content, s, new SystemRng(1));
        Check(g.NodeLockReason(content.Node("mining", "rock_titanium")) == null, "Mining 45 without its rank: open now");
        Check(g.Boosts("woodcutting").Hired == 1 && g.PlotUnlocked(5), "the worker and the herb planter stay");
        string why;
        Check(g.StartSkill("woodcutting", "tree_maple", out why), "maples as before: " + why);
    }

    static void MigrateV20Nails()
    {
        // Nails are smithed now: an action, queue step or daily task on a Construction nail recipe follows it to Smithing,
        // with its proficiency and node stats. Construction XP and its other recipes stay.
        var st = GameState.CreateNew("old", "Old", T0);
        st.Skill("construction").Xp = 5000;
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 20L;
        Func<string, Dictionary<string, object>> step = node => new Dictionary<string, object> {
            { "kind", "skill" }, { "skill", "construction" }, { "node", node }, { "limit", "UntilStops" }, { "amount", 0L }, { "done", 0.0 }, { "minutes", 60L }, { "elapsed", 0.0 } };
        d["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "construction" }, { "node", "build_nails_iron" }, { "timer", 0.5 } };
        d["queue"] = new List<object> { step("build_nails_bronze"), step("build_plank") };
        Json.GetObject(Json.GetObject(d, "skills"), "construction")["proficiency"] = new Dictionary<string, object> { { "build_nails_iron", 100.0 }, { "build_plank", 50.0 } };
        Json.GetObject(d, "stats")["node.actions.build_nails_iron"] = 40.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.CurrentAction != null && s.CurrentAction.SkillId == "smithing" && s.CurrentAction.NodeId == "smith_nails_iron", "action follows to Smithing");
        Check(s.Queue.Count == 2 && s.Queue[0].SkillId == "smithing" && s.Queue[0].NodeId == "smith_nails_bronze" && s.Queue[1].SkillId == "construction",
            "queue step follows, others stay");
        Check(s.Skill("smithing").ProficiencyXp.ContainsKey("smith_nails_iron") && !s.Skill("construction").ProficiencyXp.ContainsKey("build_nails_iron")
            && s.Skill("construction").ProficiencyXp.ContainsKey("build_plank") && s.Skill("construction").Xp == 5000, "proficiency moves, Construction XP stays");
        Check(s.Stats.Get(Stat.NodeActions("smith_nails_iron")) == 40, "node stats follow");
        Check(content.Node("smithing", "smith_nails_bronze") != null, "the recipe is Smithing's");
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
}

static partial class Tests
{
    static int SnapCount(ProfileManager pm, string id, string tag)
    {
        int n = 0;
        foreach (var s in pm.Snapshots(id)) if (s.Tag == tag) n++;
        return n;
    }

    static void SnapshotsKeptAndPruned()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var s = pm.Create("A");
        Check(SnapCount(pm, s.ProfileId, ProfileManager.SnapAuto) == 1, "first save makes a snapshot");
        clock.Advance(TimeSpan.FromMinutes(30));
        pm.Save(s);
        Check(SnapCount(pm, s.ProfileId, ProfileManager.SnapAuto) == 1, "at most one an hour");
        // Save every 30 minutes for 20 days.
        for (int i = 0; i < 20 * 48; i++) { clock.Advance(TimeSpan.FromMinutes(30)); s.Bank.Add("coins", 1); pm.Save(s); }
        var snaps = pm.Snapshots(s.ProfileId);
        Check(snaps.Count == ProfileManager.RecentSnapshots + ProfileManager.DailySnapshots, "recent + daily kept, the rest pruned: " + snaps.Count);
        Check(clock.UtcNow - snaps[0].TimeUtc < TimeSpan.FromHours(1), "newest is recent");
        Check(clock.UtcNow - snaps[snaps.Count - 1].TimeUtc > TimeSpan.FromDays(6), "oldest reaches back about a week");
        Check(!store.Files.ContainsKey("snap_" + s.ProfileId) && pm.List().Count == 1, "snapshots aren't profiles");
        Check(new ProfileManager(store, content, clock).List().Count == 1, "a rebuilt index ignores snapshots");

        pm.Delete(s.ProfileId);
        Check(store.Files.Count == 1 && store.Files.ContainsKey("profiles"), "deleting a profile removes its snapshots");

        // Ids that are prefixes of each other keep separate snapshots.
        var a = GameState.CreateNew("a", "A", T0);
        var b = GameState.CreateNew("a_1", "B", T0);
        pm.Save(a); pm.Save(b);
        Check(pm.Snapshots("a").Count == 1 && pm.Snapshots("a_1").Count == 1, "snapshot ids don't mix");
    }

    static void SnapshotRescuesAndRestores()
    {
        var store = new MemorySaveStorage();
        var clock = new FakeClock(T0);
        var pm = new ProfileManager(store, content, clock);
        var s = pm.Create("A");
        s.Bank.Add("coins", 100);
        clock.Advance(TimeSpan.FromHours(2));
        pm.Save(s); // snapshot with 100 coins
        s.Bank.Add("coins", 5);
        pm.Save(s);
        // Main and backup both ruined: the snapshot still opens the profile.
        store.Files["profile_" + s.ProfileId] = "{ broken";
        store.Backups["profile_" + s.ProfileId] = "also broken";
        var loaded = pm.Load(s.ProfileId);
        Check(loaded.Bank.Count("coins") == 100 && pm.LoadWarning != null && pm.LoadWarning.Contains("automatic backup"), "loaded from a snapshot");
        Check(new ProfileManager(store, content, clock).List().Count == 1, "still listed when only snapshots read");
        pm.Save(loaded);

        // A logic bug wiped the bank: restore an older snapshot, then undo the restore.
        clock.Advance(TimeSpan.FromHours(2));
        loaded.Bank.Add("coins", 1);
        pm.Save(loaded); // 101 coins, new snapshot
        var good = pm.Snapshots(s.ProfileId)[0];
        var wiped = pm.Load(s.ProfileId);
        wiped.Bank.TryRemove("coins", wiped.Bank.Count("coins"));
        pm.Save(wiped);
        Check(pm.PeekSnapshot(good).Bank.Count("coins") == 101, "snapshot readable for the list");
        clock.Advance(TimeSpan.FromHours(5));
        var restored = pm.Restore(s.ProfileId, good.Key);
        Check(restored.Bank.Count("coins") == 101 && pm.Load(s.ProfileId).Bank.Count("coins") == 101, "restored");
        Check(restored.LastSavedUtc == clock.UtcNow, "no offline time for the gap");
        Check(SnapCount(pm, s.ProfileId, ProfileManager.SnapRestore) == 1, "what was replaced is kept");
        var undo = pm.Snapshots(s.ProfileId).Find(x => x.Tag == ProfileManager.SnapRestore);
        Check(pm.Restore(s.ProfileId, undo.Key).Bank.Count("coins") == 0, "a restore can be undone");
    }

    static void SnapshotBeforeUpdate()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var old = File.ReadAllText("Tools/CoreTests/Saves/v4.json");
        var id = SaveSerializer.FromJson(old).ProfileId;
        store.Files["profile_" + id] = old;
        pm = new ProfileManager(store, content, new FakeClock(T0));
        var cur = pm.Load(id);
        var snaps = pm.Snapshots(id);
        Check(snaps.Count == 1 && snaps[0].Tag == ProfileManager.SnapUpdate && store.Files[snaps[0].Key] == old, "old-version save kept untouched before migrating");
        pm.Save(cur);
        pm.Load(id);
        Check(SnapCount(pm, id, ProfileManager.SnapUpdate) == 1, "current-version saves aren't copied on load");
    }

    static void SaveConflictRefused()
    {
        var store = new MemorySaveStorage();
        var pm = new ProfileManager(store, content, new FakeClock(T0));
        var s = pm.Create("A");
        var windowA = pm.Load(s.ProfileId);
        var windowB = pm.Load(s.ProfileId);
        windowB.Bank.Add("coins", 50);
        pm.Save(windowB);
        windowA.Bank.Add("coins", 1);
        bool threw = false;
        try { pm.Save(windowA); } catch (SaveConflictException) { threw = true; }
        Check(threw, "the stale window can't overwrite");
        Check(pm.Load(s.ProfileId).Bank.Count("coins") == 50, "newer progress kept");
        pm.Save(windowB);
        pm.Save(windowB);
        Check(windowB.SaveSerial >= 3, "serial counts saves");
        // Saves from before the serial existed (0) still save.
        var legacy = pm.Load(s.ProfileId);
        store.Files["profile_" + s.ProfileId] = store.Files["profile_" + s.ProfileId].Replace("\"saveSerial\"", "\"old\"");
        legacy.SaveSerial = 0;
        pm.Save(legacy);
        Check(SaveSerializer.PeekSerial(store.Files["profile_" + s.ProfileId]) == 1, "legacy save gets a serial");
        Check(SaveSerializer.PeekSerial(SaveSerializer.ToJson(legacy, null, false)) == legacy.SaveSerial, "peek works on compact json");
    }

    static void ImportRawSaveFile()
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0));
        var s = GameState.CreateNew("raw", "Raw", T0);
        s.Bank.Add("coins", 9);
        var imp = pm.Import("\n " + SaveSerializer.ToJson(s) + "\n");
        Check(imp.Bank.Count("coins") == 9 && imp.ProfileId != "raw", "a raw save file imports as a new profile");
        bool threw = false;
        try { pm.Import("{ nope"); } catch (InvalidOperationException) { threw = true; }
        Check(threw, "broken json is refused with a message");
    }

    static void BackupReminder()
    {
        var s = GameState.CreateNew("x", "X", T0);
        Check(!Backups.ShouldRemind(s, T0), "new profile: no nag");
        s.PlayTimeSeconds = Backups.RemindAfterPlaySeconds;
        Check(Backups.ShouldRemind(s, T0), "never exported");
        s.LastExportUtc = T0;
        Check(!Backups.ShouldRemind(s, T0.AddDays(1)), "exported recently");
        Check(Backups.ShouldRemind(s, T0 + Backups.RemindEvery), "exported long ago");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.LastExportUtc == T0, "export time saved");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(GameState.CreateNew("y", "Y", T0))).LastExportUtc == DateTime.MinValue, "never exported round trips");
    }
}

static partial class Tests
{
    static void MigrateV22Spyglass()
    {
        // Cartography's tool upgrades become spyglass items: the best in the Cartography set's weapon slot, the rest in
        // the bank; the upgrades go.
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 22L;
        Json.GetObject(d, "upgrades")["cartography_tool_bronze"] = 1L;
        Json.GetObject(d, "upgrades")["cartography_tool_iron"] = 1L;
        Json.GetObject(d, "upgrades")["mining_tool_bronze"] = 1L;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.UpgradeLevel("cartography_tool_bronze") == 0 && s.UpgradeLevel("cartography_tool_iron") == 0 && s.UpgradeLevel("mining_tool_bronze") == 1, "Cartography's tools go, others stay");
        GearSet set;
        Check(s.GearSets.TryGetValue("cartography", out set) && set.Presets[set.Active][EquipSlot.Weapon] == "spyglass_iron", "the best is in the Cartography set");
        Check(s.Bank.Count("spyglass_bronze") == 1 && s.Bank.Count("spyglass_iron") == 0, "the rest in the bank");
        var g = new Game(content, s, new SystemRng(1));
        Check(g.OwnedCount("spyglass_iron") == 1 && g.OwnedCount("spyglass_bronze") == 1, "each owned once");
        // Wearing the Cartography set: the best goes straight on.
        st = GameState.CreateNew("old2", "Old", T0);
        st.GearSetWorn = "cartography";
        d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 22L;
        Json.GetObject(d, "upgrades")["cartography_tool_steel"] = 1L;
        s = SaveSerializer.FromJson(Json.Write(d));
        Check(Gear.Worn(s, EquipSlot.Weapon) == "spyglass_steel" && s.Bank.Count("spyglass_steel") == 0, "worn when the set is on");
    }
}
