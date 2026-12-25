using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void XpCurve()
    {
        Check(XpTable.LevelForXp(0) == 1, "0 xp = level 1");
        Check(XpTable.XpForLevel(2) == 83, "level 2 = 83 xp");
        Check(XpTable.XpForLevel(10) == 1154, "level 10 = 1154 xp");
        Check(XpTable.LevelForXp(1153) == 9 && XpTable.LevelForXp(1154) == 10, "boundary at level 10");
        Check(XpTable.LevelForXp(1e12) == 99, "cap at 99");
        Check(Math.Abs(XpTable.XpForLevel(99) - 13034431) < 1, "level 99 = 13,034,431 xp");
    }

    static void LevelTiers()
    {
        Check(LevelTier.For(1) == LevelTier.Apprentice && LevelTier.For(39) == LevelTier.Apprentice, "1-39 apprentice");
        Check(LevelTier.For(40) == LevelTier.Journeyman && LevelTier.For(79) == LevelTier.Journeyman, "40-79 journeyman");
        Check(LevelTier.For(80) == LevelTier.Master && LevelTier.For(XpTable.MaxLevel) == LevelTier.Master, "80+ master");
        Check(LevelTier.Names[LevelTier.Master] == "Master", "names by tier");
    }

    static void ContentValidates()
    {
        var errors = content.Validate();
        Check(errors.Count == 0, "content errors: " + string.Join("; ", errors.ToArray()));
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
        int logSlot = g.BankAllSlots().IndexOf("log_normal");
        g.MoveBankItemOnto("bar_bronze", "log_normal");
        Check(g.BankTabOf("bar_bronze") == -1 && g.BankAllSlots().IndexOf("bar_bronze") == logSlot, "dropped from a tab onto a later item in All: takes exactly that slot");

        // Queue steps: what would be skipped.
        var hard = content.Skill("woodcutting").Nodes[content.Skill("woodcutting").Nodes.Count - 1];
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = hard.Id }).Contains("level " + hard.LevelRequired), "queue problem: level");
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = "tree_normal" }) == null, "queue problem: fine");
        Check(g.QueueProblem(new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = "nope" }) != null
            && g.QueueProblem(new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = "nope" }) != null
            && g.QueueProblem(new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = "chicken" }) == null, "queue problem: unknown node or monster");
        var mid = content.Skill("woodcutting").Nodes.Find(n => n.LevelRequired > 1 && n.RequiresQuest == null && Ranks.Needed(content, n) == null);
        var later = new QueueEntry { Kind = ActionSave.KindSkill, SkillId = "woodcutting", NodeId = mid.Id, Minutes = 60 };
        g.State.Queue.Add(later);
        Check(g.QueueProblem(later) != null, "queue problem: level too low with no earlier goal");
        g.State.Queue.Insert(0, QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Level, mid.LevelRequired));
        Check(g.QueueProblem(later) == null, "queue problem: an earlier 'until level' step reaches the level, so no skip warning");
        g.State.Queue[0].Amount = mid.LevelRequired - 1;
        Check(g.QueueProblem(later) != null, "queue problem: an earlier goal below the level still warns");
        g.State.Queue.Clear();

        // HP text rounds up, so it never reads 0 while alive.
        PlayerHealth.Ensure(g.Content, g.State);
        g.State.PlayerHp = 9.4;
        Check(PlayerHealth.Shown(g.Content, g.State) == 10, "9.4 hp shows as 10");
        g.State.PlayerHp = 0.01;
        Check(PlayerHealth.Shown(g.Content, g.State) == 1, "0.01 hp shows as 1");
        g.State.PlayerHp = 0;
        Check(PlayerHealth.Shown(g.Content, g.State) == 0, "0 hp shows as 0");

        Check(Proficiency.WorthAnnouncing(10) && Proficiency.WorthAnnouncing(25) && Proficiency.WorthAnnouncing(75) && Proficiency.WorthAnnouncing(99)
            && !Proficiency.WorthAnnouncing(11) && !Proficiency.WorthAnnouncing(98), "proficiency levels worth a toast");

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

    static void FormatHelpers()
    {
        Check(Format.Compact(9999) == "9,999", "9,999: " + Format.Compact(9999));
        Check(Format.Compact(12345) == "12.3K", "12.3K: " + Format.Compact(12345));
        Check(Format.Compact(999999) == "999K", "999K: " + Format.Compact(999999));
        Check(Format.Compact(4567000) == "4.56M", "4.56M: " + Format.Compact(4567000));
        Check(Format.Compact(-20000) == "-20K", "-20K: " + Format.Compact(-20000));
        Check(Format.Short(999) == "999" && Format.Short(1500) == "1.5K" && Format.Short(8000) == "8K" && Format.Short(14999) == "14K"
            && Format.Short(125000) == "125K" && Format.Short(4567000) == "4.5M", "short: " + Format.Short(1500) + " " + Format.Short(14999));
        Check(Format.Duration(11520) == "3h 12m" && Format.Duration(303) == "5m 3s" && Format.Duration(183600) == "2d 3h", "durations");
        Check(Format.Ago(T0, T0.AddMinutes(5)) == "5m ago" && Format.Ago(T0, T0) == "just now", "ago");
        Check(Format.Tenths(20) == "2.0s" && Format.Tenths(7) == "0.7s" && Format.Tenths(0) == "0.0s", "countdown: " + Format.Tenths(20));
        Check(Format.Seconds(2.7) == "2.7s" && Format.Seconds(3) == "3.0s", "seconds: " + Format.Seconds(3));
        Check(Format.Article("Iron Stove") == "an Iron Stove" && Format.Article("Logging Camp") == "a Logging Camp" && Format.Article("item") == "an item", "article: " + Format.Article("Iron Stove"));
        Check(Format.Percent(0.3) == "30%" && Format.Percent(0.0025) == "0.25%", "percent: " + Format.Percent(0.0025));
        Check(Format.PercentDone(0.996) == "99%" && Format.PercentDone(1) == "100%", "percent done: " + Format.PercentDone(0.996));
        Format.FullNumbers = true;
        string full = Format.Compact(12345678);
        Format.FullNumbers = false;
        Check(full == "12,345,678", "full numbers: " + full);
    }

    /// <summary>Scene verbs done by hand (Farming's chores, art/chore_poses.py; Crafting's needle, wheel and blowpipe, art/craft_bench.py TIERED; Fletching's bowstring, art/fletch_bench.py; Cooking's kettle, art/cook_station.py TIERED; Inscription's open hands, art/scribe_altar.py; Devotion's incense, art/rite_poses.py; Construction's clay, glass and paint, art/build_bench.py TIERED): one clip per worker, no tool tiers.</summary>
    static readonly HashSet<string> HandVerbs = new HashSet<string> { "weed", "sift", "haul", "sow", "pluck", "craft_cloth", "craft_clay", "craft_glass", "fletch_bow", "cook_tea", "scribe_glyph", "scribe_staff", "scribe_sheet", "incense", "build_mould", "build_glass", "build_paint" };

    /// <summary>A PNG's width, from its header.</summary>
    /// <summary>The Reaper's Hall: his room (living_crypt.py) is the size, and has its counter where, ReaperHallPanel lays the page out;
    /// the still counters are cut to match, and hall.uss's furniture (hall_pieces.py) is there.</summary>
    /// <summary>The Daily tasks page's own notice board (notices.py): every piece is there, and cosmetics.uss shows it at 3 px a pixel.</summary>
    static void DailyBoardArt(string art)
    {
        string uss = File.ReadAllText("Assets/Resources/UI/Styles/cosmetics.uss");
        foreach (var piece in new[] { "cork", "frame", "scrap_0", "scrap_1", "scrap_2", "scrap_3", "scrap_4", "scrap_5" })
        {
            string png = art + "Ui/board_" + piece + ".png";
            Check(File.Exists(png), "the daily board has its " + piece + " (notices.py)");
            Check(uss.Contains("resource(\"Art/Ui/board_" + piece + "\")"), "cosmetics.uss shows the daily board's " + piece);
            if (!File.Exists(png) || piece == "frame") continue;
            int w = 3 * PngWidth(png), h = 3 * PngHeight(png);
            string size = piece == "cork" ? "background-size: " + w + "px " + h + "px;" : "." + piece.Replace('_', '-') + " { width: " + w + "px; height: " + h + "px;";
            Check(uss.Contains(size), "cosmetics.uss shows the daily board's " + piece + " at 3 px a pixel");
        }
    }

    static void ReaperShopArt(string art)
    {
        string panel = File.ReadAllText("Assets/Scripts/Game/UI/Panels/ReaperHallPanel.Counter.cs"), room = File.ReadAllText("Tools/ArtGen/art/living_crypt.py");
        var at = System.Text.RegularExpressions.Regex.Match(room, @"^CARD, LIP, STILL = \((\d+), (\d+)\), (\d+), ", System.Text.RegularExpressions.RegexOptions.Multiline);
        Check(at.Success, "living_crypt.py says where the card stands");
        int left = int.Parse(at.Groups[1].Value), right = int.Parse(at.Groups[2].Value), lip = int.Parse(at.Groups[3].Value);
        Check(panel.Contains("CardL = " + left + "f, CardR = " + right + "f, Lip = " + lip + "f,"), "ReaperHallPanel knows the wide counter");
        foreach (var side in new[] { "", "_portrait" })
        {
            string spec = art + "BackdropFx/reaperhall_living" + side + ".txt";
            Check(File.Exists(spec), "the Reaper's Hall page has its room (living_crypt.py)" + side);
            if (!File.Exists(spec)) continue;
            var size = System.Text.RegularExpressions.Regex.Match(File.ReadAllText(spec), @"^scene (\d+) (\d+)", System.Text.RegularExpressions.RegexOptions.Multiline);
            Check(panel.Contains((side == "" ? "SceneW = " : "TallW = ") + size.Groups[1].Value + "f, " + (side == "" ? "SceneH = " : "TallH = ") + size.Groups[2].Value + "f,"), "ReaperHallPanel knows the room's size" + side);
        }
        Check(PngWidth(art + "Ui/hall_counter.png") == right - left && PngHeight(art + "Ui/hall_counter.png") == lip, "the still counter is what's over the card");
        // The room covers the page's margins: .content's padding, the room's reach (skills.uss, portrait.uss) and the panel's numbers agree.
        string skills = File.ReadAllText("Assets/Resources/UI/Styles/skills.uss"), upright = File.ReadAllText("Assets/Resources/UI/Styles/portrait.uss");
        Check(skills.Contains(".content { flex-grow: 1; padding: 20px 24px 0 24px; }") && skills.Contains(".page-scene.room { left: -24px; right: -24px; bottom: 0; }")
            && panel.Contains("MarginX = 24f, MarginTop = 20f,"), "the Reaper's room covers the page's margins");
        Check(upright.Contains(".portrait .content { padding: 12px 10px 0 10px; }") && skills.Contains(".portrait .page-scene.room { left: -10px; right: -10px; }")
            && panel.Contains("TallMarginX = 10f, TallMarginTop = 12f;"), "and upright");
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(File.ReadAllText("Assets/Resources/UI/Styles/hall.uss"), @"resource\(""Art/Ui/([^""]+)""\)"))
            Check(File.Exists(art + "Ui/" + m.Groups[1].Value + ".png"), "hall.uss: art " + m.Groups[1].Value);
    }

    static int PngWidth(string path)
    {
        var b = File.ReadAllBytes(path);
        return b[16] << 24 | b[17] << 16 | b[18] << 8 | b[19];
    }

    static int PngHeight(string path)
    {
        var b = File.ReadAllBytes(path);
        return b[20] << 24 | b[21] << 16 | b[22] << 8 | b[23];
    }

    /// <summary>What you wear is drawn on you: in fights and the Gear window (Fighter.cs; Tools/ArtGen art/worn/looks.py) a layer
    /// for everything but jewellery, ammo, pocket items and held tools, and a hand for gloves and bodies; at work
    /// (WorkGear.cs; art/worn/at_work.py) what only goes in one skill's set (but what's held: your hands hold the job's
    /// tools), for every clip of that skill's.</summary>
    static void WornGearArt()
    {
        const string art = "Assets/Resources/Art/";
        var drawn = new HashSet<EquipSlot> { EquipSlot.Weapon, EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs, EquipSlot.Shield, EquipSlot.Cape, EquipSlot.Boots };
        var missing = new List<string>();
        var clipsOf = new Dictionary<string, HashSet<string>>(); // skill -> its outfit's clips
        foreach (var it in content.ItemList)
        {
            var e = it.Equip;
            if (e == null || it.HeldTool != null) continue;
            if (drawn.Contains(e.Slot) && !File.Exists(art + "Anim/gear_" + it.Id + ".png")) missing.Add("Anim/gear_" + it.Id);
            if ((e.Slot == EquipSlot.Gloves || e.Slot == EquipSlot.Body) && !File.Exists(art + "Anim/glove_" + it.Id + ".png")) missing.Add("Anim/glove_" + it.Id);
            string skill = Outfits.SkillOf(it);
            if (skill == null || e.Slot == EquipSlot.Weapon || e.Slot == EquipSlot.Shield || !drawn.Contains(e.Slot) && e.Slot != EquipSlot.Gloves) continue;
            HashSet<string> clips;
            if (!clipsOf.TryGetValue(skill, out clips))
            {
                clipsOf[skill] = clips = new HashSet<string>();
                string all = art + "WorkGear/" + Outfits.For(content, skill).Id;
                if (Directory.Exists(all)) foreach (var f in Directory.GetFiles(all, "*.png")) clips.Add(Path.GetFileName(f));
                foreach (var clip in new[] { "player_" + content.Skill(skill).Verb, "player_" + content.Skill(skill).Verb + "_idle" })
                    if (!clips.Contains(clip + ".png")) missing.Add(all + "/" + clip);
            }
            foreach (var clip in clips)
            {
                string worn = art + "WorkGear/" + it.Id + "/" + clip, plain = art + "Anim/" + clip;
                if (!File.Exists(worn)) missing.Add("WorkGear/" + it.Id + "/" + clip);
                else if (!File.Exists(plain) || PngWidth(worn) != PngWidth(plain)) missing.Add("WorkGear/" + it.Id + "/" + clip + " (its size isn't the clip's)");
            }
        }
        Check(clipsOf.Count >= 18, "every working skill has gear to show at work: " + clipsOf.Count);
        // Every clip of you at work belongs to a skill, so its gear shows on it.
        foreach (var f in Directory.GetFiles(art + "Anim", "player_*.png"))
        {
            string clip = Path.GetFileName(f);
            if (clip.StartsWith("player_fight_") || clip.StartsWith("player_look_") || clip == "player_walk.png") continue;
            bool owned = false;
            foreach (var clips in clipsOf.Values) owned |= clips.Contains(clip);
            if (!owned) missing.Add("WorkGear for " + clip);
        }
        Check(missing.Count == 0, missing.Count + " missing: " + string.Join(", ", missing.GetRange(0, Math.Min(8, missing.Count)).ToArray()));
    }

    /// <summary>Every monster's and quest boss's fight clips (Beast.cs; Tools/ArtGen art/beasts): the four strips, and their line in
    /// Anim/monsters.txt, whose sizes are the strips' own.</summary>
    static void MonsterClips(string art, List<string> missing)
    {
        string[] names = { "idle", "attack", "hit", "death" };
        int[] frames = { 8, 7, 3, 7 }; // CombatScene picks attack frames by number
        var lines = new Dictionary<string, string[]>();
        foreach (var line in File.ReadAllLines(art + "Anim/monsters.txt"))
            if (!line.StartsWith("#")) lines[line.Split(' ')[0]] = line.Split(' ');
        var ids = new List<string>();
        foreach (var m in content.MonsterList) ids.Add(m.Id);
        foreach (var m in content.QuestBossList) ids.Add(m.Id);
        foreach (var id in ids)
        {
            string[] p;
            if (!lines.TryGetValue(id, out p) || p.Length != 22) { missing.Add("Anim/monsters.txt: " + id); continue; }
            for (int i = 0; i < 4; i++)
            {
                string png = art + "Anim/" + id + "_" + names[i] + ".png";
                if (!File.Exists(png)) { missing.Add("Anim/" + id + "_" + names[i]); continue; }
                int w = int.Parse(p[4 + i * 5]), h = int.Parse(p[5 + i * 5]), n = int.Parse(p[6 + i * 5]);
                Check(n == frames[i] && PngWidth(png) == w * n && PngHeight(png) == h, id + "_" + names[i] + ": monsters.txt says " + n + " frames of " + w + "x" + h);
            }
            // The scene is 144 px high at 2x, the feet on its row 138: standing, no monster's head is cut off.
            Check(int.Parse(p[3]) >= -69, id + " stands higher than the fight scene");
        }
    }

    static void ContentArt()
    {
        // Sprites come from Tools/ArtGen/artgen.py build. Recipes reuse their output item's sprite.
        const string art = "Assets/Resources/Art/";
        var missing = new List<string>();
        foreach (var it in content.ItemList) if (!File.Exists(art + "Items/" + it.Id + ".png")) missing.Add("Items/" + it.Id);
        foreach (var it in content.ItemList) if (it.Furniture != null && !File.Exists(art + "Home/piece_" + it.Id + ".png")) missing.Add("Home/piece_" + it.Id);
        foreach (var m in content.MonsterList) if (!File.Exists(art + "Monsters/" + m.Id + ".png")) missing.Add("Monsters/" + m.Id);
        foreach (var ab in content.AbilityList) if (!File.Exists(art + "Abilities/" + ab.Id + ".png")) missing.Add("Abilities/" + ab.Id);
        foreach (var sk in content.SkillList)
        {
            if (!File.Exists(art + "Skills/" + sk.Id + ".png")) missing.Add("Skills/" + sk.Id);
            if (sk.Kind == SkillKind.Gathering)
                foreach (var n in sk.Nodes) if (!File.Exists(art + "Nodes/" + n.Id + ".png")) missing.Add("Nodes/" + n.Id);
        }
        // Sailing's dock chores: the busy quay and a deckhand at each chore on the backdrop (art/dock_quay.py FRAMES).
        if (!File.Exists(art + "Voyage/quay.png")) missing.Add("Voyage/quay");
        foreach (var n in content.Skill("sailing").Nodes)
            if (n.Group == ContentDb.DockChores)
                for (int f = 0; f < 8; f++)
                    if (!File.Exists(art + "Voyage/chore_" + n.Id + "_" + f + ".png")) missing.Add("Voyage/chore_" + n.Id + "_" + f);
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
                if (n.Plot) clips.AddRange(new[] { "grow", "untilled" }); // FarmScene: growth stages, nothing planted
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
                    // (The ship and her crew: with Sailing's strip, below.)
                    if (!File.Exists(art + "Anim/bg_" + n.Id + ".png")) missing.Add("Anim/bg_" + n.Id);
                }
                else if (n.SceneVerb != null && !verbs.Contains(n.SceneVerb)) verbs.Add(n.SceneVerb);
            }
            foreach (var who in whos)
                foreach (var v in verbs)
                    foreach (var name in new[] { v, v + "_idle" })
                    {
                        if (!File.Exists(art + "Anim/" + who + "_" + name + ".png")) missing.Add("Anim/" + who + "_" + name);
                        if (HandVerbs.Contains(v)) continue; // no tool in hand, so no tiers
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
        // Fight scene clips (CombatScene.cs, anim.py build_combat, build_fights): the body, each style's arm, every monster
        // (what you wear: WornGearArt).
        foreach (var cov in new[] { "", "_h", "_b", "_l", "_hb", "_hl", "_bl", "_hbl" }) // the outfit plain under gear (anim.py COVERS)
            if (!File.Exists(art + "Anim/player_fight_body" + cov + ".png")) missing.Add("Anim/player_fight_body" + cov);
        foreach (var style in CombatStyle.Skills)
            if (!File.Exists(art + "Anim/player_fight_" + style + "_arm.png")) missing.Add("Anim/player_fight_" + style + "_arm");
        MonsterClips(art, missing);
        // Every combat area and dungeon has a fight-scene backdrop (CombatScene.cs, anim.py AREA_BACKGROUNDS).
        var places = content.AreaList.ConvertAll(a => a.Id);
        places.AddRange(content.DungeonList.ConvertAll(d => d.Id));
        foreach (var a in places)
            if (!File.Exists(art + "Anim/bg_area_" + a + ".png")) missing.Add("Anim/bg_area_" + a);
        // ...its living light (living_combat_scenes.py): the fight's loop (CombatLight) with the light on both fighters in
        // every frame, and the scene behind the Combat page (CombatBackdrop), wide and tall, a loop and a still each.
        foreach (var a in places)
        {
            foreach (var need in new[] { "BackdropFx/combat_bar_" + a + ".txt", "BackdropFx/combat_living_" + a + ".txt",
                "BackdropFx/combat_living_" + a + "_portrait.txt", "CombatBackdrops/" + a + ".png", "CombatBackdrops/" + a + "_tall.png" })
                if (!File.Exists(art + need)) missing.Add(need);
            string bar = art + "BackdropFx/combat_bar_" + a + ".txt";
            if (!File.Exists(bar)) continue;
            int frames = 0, lights = 0;
            foreach (var line in File.ReadAllLines(bar))
            {
                var p = line.Split(' ');
                if (p[0] == "loop") frames = int.Parse(p[5]);
                if (p[0] == "light") lights++;
            }
            Check(frames > 0 && lights == frames, "combat_bar_" + a + ": " + lights + " lights for " + frames + " frames");
        }
        foreach (var p in content.PetList) if (!File.Exists(art + "Pets/" + p.Id + ".png")) missing.Add("Pets/" + p.Id);
        foreach (var d in Decor.All) if (!File.Exists(art + "Home/decor_" + d.Id + ".png")) missing.Add("Home/decor_" + d.Id);
        // Quests: an icon per quest, a portrait per NPC, a sprite per quest node, and each boss's sprite and fight clips.
        foreach (var q in content.QuestList) if (!File.Exists(art + "Quests/" + q.Id + ".png")) missing.Add("Quests/" + q.Id);
        foreach (var n in content.NpcList) if (!File.Exists(art + "Quests/npc_" + n.Id + ".png")) missing.Add("Quests/npc_" + n.Id);
        foreach (var sk in content.SkillList)
            foreach (var n in sk.QuestNodes) if (!File.Exists(art + "Nodes/" + n.Id + ".png")) missing.Add("Nodes/" + n.Id);
        foreach (var m in content.QuestBossList)
        {
            if (!File.Exists(art + "Monsters/" + m.Id + ".png")) missing.Add("Monsters/" + m.Id);
        }
        // First Day's scenes (ArtGen first_day.py, TutorialScene): the offer's and each step's loop and still, its picture on
        // the trail, and Hale's poses.
        var stages = new List<string> { content.Tutorial.Scene };
        foreach (var st in content.Tutorial.Steps)
        {
            stages.Add(st.Scene);
            if (!File.Exists(art + st.Icon + ".png")) missing.Add(st.Icon);
        }
        foreach (var st in stages)
        {
            if (!File.Exists(art + "BackdropFx/firstday_" + st + ".txt")) missing.Add("BackdropFx/firstday_" + st);
            if (!File.Exists(art + "FirstDay/" + st + ".png")) missing.Add("FirstDay/" + st);
        }
        foreach (var f in new[] { "hale_ledger", "hale_point", "hale_take", "hale_wave", "sun", "moon" })
            if (!File.Exists(art + "FirstDay/" + f + ".png")) missing.Add("FirstDay/" + f);
        // The one-time tips' drawings (ArtGen tips.py, TipPopup).
        foreach (var t in Tips.All) if (!File.Exists(art + "Tips/" + t.Id + ".png")) missing.Add("Tips/" + t.Id);
        // Skill tree talents share one icon per effect.
        foreach (var t in content.TalentList)
            if (!File.Exists(art + "Talents/" + Talents.IconId(t.Effect) + ".png") && !missing.Contains("Talents/" + Talents.IconId(t.Effect))) missing.Add("Talents/" + Talents.IconId(t.Effect));
        // Shop: tools have their own icon; know-how and workers share one (Art.Upgrade); scene workers per axe tier.
        foreach (var u in content.UpgradeList)
        {
            string id = UpgradeDef.SharedArt(u) ?? u.Id;
            if (!File.Exists(art + "Upgrades/" + id + ".png")) missing.Add("Upgrades/" + id);
        }
        // Background cosmetics are drawn scenes (ArtGen background_scenes.py) with a small preview, named by cosmetic id;
        // a moving one's loop and its spec come together, and belong to a real cosmetic.
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Background))
            if (!c.IsDefault)
                foreach (var need in new[] { "Backgrounds/" + c.Id, "Backgrounds/Thumbs/" + c.Id })
                    if (!File.Exists(art + need + ".png")) missing.Add(need);
        int movingBackgrounds = 0;
        foreach (var f in Directory.GetFiles(art + "BackdropFx", "cosmetic_*.txt"))
        {
            movingBackgrounds++;
            string id = Path.GetFileNameWithoutExtension(f);
            Check(content.Cosmetic(id.Substring("cosmetic_".Length)) != null, id + " is a real background");
            if (!File.Exists(art + "BackdropFx/" + id + ".png")) missing.Add("BackdropFx/" + id);
        }
        Check(movingBackgrounds > 0, "some backgrounds move");
        // Skill backdrops (ArtGen backdrops(), SkillPanel): every gathering and processing skill and every combat style
        // has its scene behind the node list, and each one names a real skill.
        foreach (var sk in content.SkillList)
            if ((sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing || CombatStyle.IsStyle(sk.Id))
                && !File.Exists(art + "Backdrops/" + sk.Id + ".png")) missing.Add("Backdrops/" + sk.Id);
        if (Directory.Exists(art + "Backdrops"))  // each backdrop has its blurred copy (behind the node cards)
            foreach (var f in Directory.GetFiles(art + "Backdrops", "*.png"))
                if (!File.Exists(art + "BackdropBlur/" + Path.GetFileName(f))) missing.Add("BackdropBlur/" + Path.GetFileNameWithoutExtension(f));
        // Portrait shows a simple tall scene instead (ArtGen backdrop_portrait.py, SkillPanel): every skill with a
        // backdrop has one, with its blur.
        foreach (var sk in content.SkillList)
            if (File.Exists(art + "Backdrops/" + sk.Id + ".png"))
            {
                if (!File.Exists(art + "BackdropsPortrait/" + sk.Id + ".png")) missing.Add("BackdropsPortrait/" + sk.Id);
                if (!File.Exists(art + "BackdropPortraitBlur/" + sk.Id + ".png")) missing.Add("BackdropPortraitBlur/" + sk.Id);
            }
        if (Directory.Exists(art + "Backdrops"))  // a skill's, or Devotion's temple dressed for a god ("devotion_<god id>")
            foreach (var f in Directory.GetFiles(art + "Backdrops", "*.png"))
            {
                string id = Path.GetFileNameWithoutExtension(f);
                bool patron = id.StartsWith(Devotion.SkillId + "_") && content.God(id.Substring(Devotion.SkillId.Length + 1)) != null;
                Check(patron || content.Skill(id) != null, "backdrop for unknown skill or god " + Path.GetFileName(f));
            }
        // "Living light" backdrops (ArtGen living_backdrops.py, SkillPanel.Living): a skill's loop comes with its tall
        // portrait loop and both card blurs, and belongs to a skill that has a still backdrop to fall back on.
        if (Directory.Exists(art + "BackdropFx"))
            foreach (var f in Directory.GetFiles(art + "BackdropFx", "*_living.txt"))
            {
                string id = Path.GetFileNameWithoutExtension(f);
                id = id.Substring(0, id.Length - "_living".Length);
                if (id == SkillIds.Questing) // the Questing page's guild hall (QuestsPanel.Living): no still or blurs, a tall loop
                {
                    if (!File.Exists(art + "BackdropFx/questing_living_portrait.txt")) missing.Add("BackdropFx/questing_living_portrait.txt");
                    continue;
                }
                if (id == "reaperhall") // the Reaper's Hall page (living_crypt.py, PageScene): no still or blurs, a tall loop
                {
                    if (!File.Exists(art + "BackdropFx/reaperhall_living_portrait.txt")) missing.Add("BackdropFx/reaperhall_living_portrait.txt");
                    continue;
                }
                Check(File.Exists(art + "Backdrops/" + id + ".png"), "living backdrop without a still one: " + id);
                foreach (var need in new[] { "BackdropFx/" + id + "_living_portrait.txt", "LivingBackdrops/" + id + "_blur.png", "LivingBackdrops/" + id + "_tall_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
                // Herblore's brewing loop (living_herblore.py) comes tall too.
                if (File.Exists(art + "BackdropFx/" + id + "_living_brew.txt") && !File.Exists(art + "BackdropFx/" + id + "_living_brew_portrait.txt"))
                    missing.Add("BackdropFx/" + id + "_living_brew_portrait.txt");
            }
        // Living light per look (living_looks.py, LivingLooks.cs: Farming, Husbandry, Cooking, Crafting): a loop for every
        // look, wide and tall, and the cards' blurs, over a still backdrop to fall back on.
        if (Directory.Exists(art + "BackdropFx"))
            foreach (var f in Directory.GetFiles(art + "BackdropFx", "*_living_day.txt"))
            {
                string id = Path.GetFileNameWithoutExtension(f);
                id = id.Substring(0, id.Length - "_living_day".Length);
                if (id.StartsWith("farmstrip")) continue; // not a skill's backdrop: Farming's plot strip and chores, Woodcutting's trees, Fishing's waters, Thieving's places, Crafting's workshop and Smithing's forge, checked below
                if (id == "citygate") continue; // the launch screen's gate, checked below
                if (id == "trading_booth") continue; // the Trading Post's merchant, checked below
                bool page = id == "daily" || id == "bank" || id == "shop"; // whole pages (living_daily.py, living_rooms.py): solid cards, no still scene, so no blurs
                if (id == "trading") // the Trading Post page (living_market.py, PageScene): no still, and no frosted cards, so no blurs
                {
                    foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                        foreach (var need in new[] { "BackdropFx/trading_living_" + look + ".txt", "BackdropFx/trading_living_" + look + "_portrait.txt" })
                            if (!File.Exists(art + need)) missing.Add(need);
                    continue;
                }
                Check(page || File.Exists(art + "Backdrops/" + id + ".png"), "living looks without a still backdrop: " + id);
                foreach (var look in new[] { "night", "dawn", "dusk" })
                    if (!File.Exists(art + "BackdropFx/" + id + "_living_" + look + ".txt")) missing.Add("BackdropFx/" + id + "_living_" + look + ".txt");
                if (!page && !File.Exists(art + "LivingBackdrops/" + id + "_blur.png")) missing.Add("LivingBackdrops/" + id + "_blur.png");
                // ...and the upright set for portrait (living_tall.py), with its blur.
                foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                    if (!File.Exists(art + "BackdropFx/" + id + "_living_" + look + "_portrait.txt")) missing.Add("BackdropFx/" + id + "_living_" + look + "_portrait.txt");
                if (!page && !File.Exists(art + "LivingBackdrops/" + id + "_tall_blur.png")) missing.Add("LivingBackdrops/" + id + "_tall_blur.png");
            }
        // The title screen (menu_scene.py; MenuScene.cs) and the launch screen (city_gate.py; CityGate.cs): the tall sky, what's in
        // front, and the city's gate at every look, wide and upright.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            foreach (var need in new[] { "FarmStrip/skytall_" + look + ".png", "BackdropFx/citygate_living_" + look + ".txt", "BackdropFx/citygate_living_" + look + "_portrait.txt" })
                if (!File.Exists(art + need)) missing.Add(need);
        foreach (var need in new[] { "MenuScene/birds.png", "MenuScene/rays_0.png", "MenuScene/rays_1.png", "MenuScene/shadow.png", "MenuScene/shadow_wide.png", "MenuScene/corners.png",
            "BackdropFx/menu_grass.txt", "BackdropFx/menu_grass_portrait.txt", "BackdropFx/citygate_fire0.txt", "BackdropFx/citygate_fire1.txt",
            "BackdropFx/citygate_fire0_portrait.txt", "BackdropFx/citygate_fire1_portrait.txt", "Anim/npc_guard_idle.png" })
            if (!File.Exists(art + need)) missing.Add(need);
        // ...and the keep's hall there for who is resting or fighting (menu_hall.py; KeepHall.cs), at every look, as big as the game lays it out.
        var hallSizes = System.Text.RegularExpressions.Regex.Match(File.ReadAllText("Assets/Scripts/Game/UI/Scenes/KeepHall.cs"), @"W = \{ (\d+), (\d+) \}");
        Check(hallSizes.Success, "KeepHall.W found");
        for (int size = 0; size < 2; size++)
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                foreach (var layer in new[] { "", "_0", "_1", "_haze" })
                {
                    string need = "MenuScene/" + (size == 0 ? "hall_" : "halltall_") + look + layer + ".png";
                    if (!File.Exists(art + need)) missing.Add(need);
                    else Check(PngWidth(art + need).ToString() == hallSizes.Groups[1 + size].Value, need + " is as wide as KeepHall.W says");
                }
        // ...what rises over a place's top edge there ("top" and "roof" lines) has its picture, and MenuScene.Bare (no grass in front) names real places.
        int risers = 0;
        foreach (var f in Directory.GetFiles(art + "BackdropFx", "*.txt"))
            foreach (var line in File.ReadAllLines(f))
            {
                if (!line.StartsWith("top ") && !line.StartsWith("roof ")) continue;
                risers++;
                string riser = "BackdropFx/" + line.Split(' ')[1] + ".png";
                if (!File.Exists(art + riser)) missing.Add(riser);
            }
        Check(risers > 0, "some places go on over the strip's top");
        var bare = System.Text.RegularExpressions.Regex.Match(File.ReadAllText("Assets/Scripts/Game/UI/Scenes/MenuScene.cs"), @"string\[\] Bare = \{([^}]*)\}");
        Check(bare.Success, "MenuScene.Bare found");
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(bare.Groups[1].Value, "\"(\\w+)\""))
            Check(Directory.GetFiles(art + "BackdropFx", "farmstrip_" + m.Groups[1].Value + "*_living_day.txt").Length > 0, "MenuScene.Bare names a place without a land: " + m.Groups[1].Value);
        // Farming's plot strip (farm_strip.py; FarmScene.cs, FarmStripSky.cs): its land and sky at every look, and its sprites.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            foreach (var need in new[] { "BackdropFx/farmstrip_living_" + look + ".txt", "FarmStrip/sky_" + look + ".png" })
                if (!File.Exists(art + need)) missing.Add(need);
        foreach (var need in new[] { "stars_0", "stars_1", "clouds_light", "clouds_shade", "plot_locked", "ripe_glow", "ripe_spark" })
            if (!File.Exists(art + "FarmStrip/" + need + ".png")) missing.Add("FarmStrip/" + need + ".png");
        // ...and each chore on it (farm_chores.py, chore_poses.py; WorkScene.cs strip mode): its place at every look, the
        // target frame for frame with the worker's hands, and what flies off (Sift Weeds: also with a seed found).
        foreach (var n in content.Skill("farming").Nodes)
        {
            if (n.Plot) continue;
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in n.SiftsSeeds ? new[] { "work", "burst", "find" } : new[] { "work", "burst" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string work = art + "Anim/" + n.Id + "_work.png", hands = art + "Anim/player_" + (n.SceneVerb ?? "harvest") + ".png";
            if (File.Exists(work) && File.Exists(hands)) Check(PngWidth(work) == PngWidth(hands), n.Id + ": its work clip has the worker clip's frames");
        }
        // Crafting's strip (craft_strip.py, craft_bench.py; WorkScene.cs): one workshop at every look, and each recipe's piece in
        // 5 parts (clay: 4 frames of the turning wheel each), its hop and its crate, worked by hands of its kind.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "BackdropFx/farmstrip_workshop_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_workshop_living_" + look + ".txt");
        foreach (var n in content.Skill("crafting").Nodes)
        {
            Check(n.SceneVerb != null && n.SceneVerb.StartsWith("craft_"), n.Id + ": worked at the workshop's bench (ContentDb.CraftScenes)");
            foreach (var need in new[] { n.Id + "_work", n.Id + "_find", n.Id + "_creel", "player_" + n.SceneVerb, "player_" + n.SceneVerb + "_idle" })
                if (!File.Exists(art + "Anim/" + need + ".png")) missing.Add("Anim/" + need);
            string piece = art + "Anim/" + n.Id + "_work.png", crafter = art + "Anim/player_" + n.SceneVerb + ".png";
            if (File.Exists(piece)) Check(PngWidth(piece) == 48 * (n.SceneVerb == "craft_clay" ? 20 : 5), n.Id + ": its piece takes shape in 5 parts");
            if (File.Exists(crafter)) Check(PngWidth(crafter) == 48 * 12, n.SceneVerb + ": the hands loop over 12 frames (WorkScene.CraftSteps)");
        }
        // Fletching's strip (fletch_strip.py, fletch_bench.py; WorkScene.cs): one workshop at every look, and each recipe's piece
        // frame for frame with the hands, its rack or barrel (0-5) and its way to each of the five places.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "BackdropFx/farmstrip_fletchery_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_fletchery_living_" + look + ".txt");
        foreach (var n in content.Skill("fletching").Nodes)
        {
            Check(n.SceneVerb == (n.Id.StartsWith("fletch_arrow_") ? "fletch_arrow" : "fletch_bow"), n.Id + ": worked at the bowyer's bench (ContentDb.FletchScenes)");
            foreach (var need in new[] { n.Id + "_work", n.Id + "_creel", n.Id + "_find0", n.Id + "_find1", n.Id + "_find2", n.Id + "_find3", n.Id + "_find4", "player_" + n.SceneVerb, "player_" + n.SceneVerb + "_idle" })
                if (!File.Exists(art + "Anim/" + need + ".png")) missing.Add("Anim/" + need);
            string piece = art + "Anim/" + n.Id + "_work.png", hands = art + "Anim/player_" + n.SceneVerb + ".png", full = art + "Anim/" + n.Id + "_creel.png";
            if (File.Exists(piece)) Check(PngWidth(piece) == 26 * 48, n.Id + ": its piece has the hands' 26 frames");
            if (File.Exists(hands)) Check(PngWidth(hands) == 26 * 64, n.SceneVerb + ": 26 frames of 64 px");
            if (File.Exists(full)) Check(PngWidth(full) == 6 * 40, n.Id + ": its rack holds 0 to 5");
        }
        // Smithing's strip (forge_strip.py, forge_bench.py; WorkScene.cs): one forge at every look, and each recipe's piece in
        // 5 parts (a furnace: 12 frames each, with the hands), at rest, its hop and its pile, by a smith with a loop of the hands per part.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "BackdropFx/farmstrip_smithy_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_smithy_living_" + look + ".txt");
        foreach (var n in content.Skill("smithing").Nodes)
        {
            bool smelt = n.Id.StartsWith("smelt_");
            Check(smelt || n.Id.StartsWith("smith_"), n.Id + ": a Smithing recipe's id starts with smelt_ or smith_ (WorkScene.IsForge)");
            foreach (var clip in new[] { "work", "rest", "find", "creel" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string piece = art + "Anim/" + n.Id + "_work.png";
            if (File.Exists(piece)) Check(PngWidth(piece) == 48 * 5 * (smelt ? 12 : 1), n.Id + ": its piece takes shape in 5 parts");
        }
        foreach (var verb in new[] { "smelt_strip", "smith_strip" })
        {
            string smith = art + "Anim/player_" + verb + ".png";
            foreach (var need in new[] { "player_" + verb, "player_" + verb + "_idle" })
                if (!File.Exists(art + "Anim/" + need + ".png")) missing.Add("Anim/" + need);
            if (File.Exists(smith)) Check(PngWidth(smith) == 64 * 5 * 12, verb + ": a 12-frame loop of the hands per part (WorkScene.CraftWorker)");
        }
        // Construction's strip (build_strip.py, build_bench.py; WorkScene.cs): one yard at every look and stage of the house, and each
        // recipe's piece in 5 parts (clay, glass and paint: 12 frames each, with the hands), at rest, its hop and its pile (a repair:
        // only a flourish), by a builder with a loop of the hands per part.
        for (int stage = 0; stage < Home.BuildStages.Length; stage++)
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_yard" + stage + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_yard" + stage + "_living_" + look + ".txt");
        foreach (var n in content.Skill(Home.SkillId).Nodes)
        {
            Check(n.SceneVerb != null && n.SceneVerb.StartsWith("build_"), n.Id + ": worked in the builder's yard (ContentDb.BuildVerb)");
            foreach (var clip in n.Repair > 0 ? new[] { "work", "rest", "burst" } : new[] { "work", "rest", "find", "creel" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string piece = art + "Anim/" + n.Id + "_work.png", builder = art + "Anim/player_" + n.SceneVerb + ".png";
            bool moves = n.SceneVerb == "build_mould" || n.SceneVerb == "build_glass" || n.SceneVerb == "build_paint";
            if (File.Exists(piece)) Check(PngWidth(piece) == 48 * 5 * (moves ? 12 : 1), n.Id + ": its piece takes shape in 5 parts");
            if (File.Exists(builder)) Check(PngWidth(builder) == 64 * 5 * 12, n.SceneVerb + ": a 12-frame loop of the hands per part (WorkScene.CraftWorker)");
        }
        foreach (var at in new[] { "build_plank:build_saw", "build_plank_elderwood:build_saw", "build_plain_table:build_join", "build_brick:build_mould", "build_potted_fern:build_mould", "build_window_pane:build_glass",
                                   "build_window:build_join", "build_great_hearth:build_lay", "build_golden_statue:build_paint", "build_red_rug:build_paint", "repair_roof:build_join" })
            Check(content.Node(Home.SkillId, at.Split(':')[0]).SceneVerb == at.Split(':')[1], "how it's built: " + at);
        // Cooking's strip (cook_strip.py, cook_station.py; WorkScene.cs): one kitchen at every look, and each recipe at its station: the
        // food in 5 steps and the station empty, 6 frames of movement each, the dish's hop and its table; one burnt dish for all.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "BackdropFx/farmstrip_kitchen_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_kitchen_living_" + look + ".txt");
        if (!File.Exists(art + "Anim/cook_burnt.png")) missing.Add("Anim/cook_burnt");
        foreach (var n in content.Skill("cooking").Nodes)
        {
            Check(n.SceneVerb != null && n.SceneVerb.StartsWith("cook_"), n.Id + ": cooked at one of the kitchen's stations (ContentDb.CookVerb)");
            foreach (var need in new[] { n.Id + "_work", n.Id + "_find", n.Id + "_creel", "player_" + n.SceneVerb, "player_" + n.SceneVerb + "_idle" })
                if (!File.Exists(art + "Anim/" + need + ".png")) missing.Add("Anim/" + need);
            string station = art + "Anim/" + n.Id + "_work.png", cook = art + "Anim/player_" + n.SceneVerb + ".png";
            if (File.Exists(station)) Check(PngWidth(station) == 48 * 36, n.Id + ": its food cooks in 5 steps, then the station is empty (WorkScene.CookPart)");
            if (File.Exists(cook)) Check(PngWidth(cook) == 48 * 12, n.SceneVerb + ": the hands loop over 12 frames (WorkScene.CraftSteps)");
        }
        foreach (var at in new[] { "cook_trout:cook_pan", "cook_beef_steak:cook_pan", "cook_omelette:cook_pan", "cook_fish_stew:cook_pot", "cook_goat_curry:cook_pot",
                                   "cook_cheese:cook_pot", "cook_starbread:cook_oven", "cook_fish_pie:cook_oven", "brew_mint_tea:cook_tea", "butcher_hen:cook_block" })
            Check(content.Node("cooking", at.Split(':')[0]).SceneVerb == at.Split(':')[1], "its station: " + at);
        // Inscription's strip (scribe_strip.py, scribe_altar.py; WorkScene.cs): one library at every look, and each recipe's piece
        // over the altar in 5 parts of the hands' 12 frames, the spell with it, its flight and its case.
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "BackdropFx/farmstrip_library_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_library_living_" + look + ".txt");
        foreach (var n in content.Skill("inscription").Nodes)
        {
            Check(n.SceneVerb != null && n.SceneVerb.StartsWith("scribe_"), n.Id + ": worked over the library's altar (ContentDb.ScribeVerb)");
            Check((n.SceneVerb == "scribe_staff") == (n.Group == "Staves") && (n.SceneVerb == "scribe_sheet") == (n.Outputs[0].ItemId == "parchment"), n.Id + ": the right kind of writing: " + n.SceneVerb);
            foreach (var need in new[] { n.Id + "_work", n.Id + "_spell", n.Id + "_find", n.Id + "_creel" })
                if (!File.Exists(art + "Anim/" + need + ".png")) missing.Add("Anim/" + need);
            foreach (var clip in new[] { n.Id + "_work", n.Id + "_spell" })
                if (File.Exists(art + "Anim/" + clip + ".png")) Check(PngWidth(art + "Anim/" + clip + ".png") == 48 * 60, clip + ": 5 parts of 12 frames (WorkScene.CraftPart)");
            string scribe = art + "Anim/player_" + n.SceneVerb + ".png";
            if (File.Exists(scribe)) Check(PngWidth(scribe) == 48 * 12, n.SceneVerb + ": the hands loop over 12 frames (WorkScene.CraftSteps)");
        }
        // Husbandry's pen strip (pen_strip.py; PenScene.cs): each pen's place at every look, every animal's moves (24 frames,
        // and the mud on them), a trough of each feed (5 fills) and the bits round them.
        foreach (var pen in new[] { "small", "medium", "large", "breeding" })
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_pen_" + pen + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_pen_" + pen + "_living_" + look + ".txt");
        foreach (var n in content.Skill("husbandry").Nodes)
        {
            if (!n.Animal) continue;
            foreach (var need in new[] { n.Id, n.Id + "_dirt", "trough_" + n.Feed })
            {
                string file = art + "PenStrip/" + need + ".png";
                if (!File.Exists(file)) missing.Add("PenStrip/" + need + ".png");
                else Check(PngWidth(file) == (need.StartsWith("trough_") ? 26 * 5 : 48 * 24), need + ": the pen strip has the frames PenScene plays");
            }
        }
        foreach (var need in new[] { "straw", "straw_small", "nest", "nest_front", "divider", "lantern", "flies", "hearts", "zzz", "bubble", "play", "groom", "heart", "heart_low" })
            if (!File.Exists(art + "PenStrip/" + need + ".png")) missing.Add("PenStrip/" + need + ".png");
        // Mining's mine (mine_strip.py; MineStrip.cs): each rock's still and the glints on its ore, and what moves in all of them.
        foreach (var need in new[] { "MineStrip/lamp.png", "BackdropFx/minestrip.txt" })
            if (!File.Exists(art + need)) missing.Add(need);
        foreach (var n in content.Skill(SkillIds.Mining).Nodes)
            foreach (var need in new[] { "MineStrip/" + n.Id + ".png", "BackdropFx/minestrip_" + n.Id + ".txt" })
                if (!File.Exists(art + need)) missing.Add(need);
        Check(File.Exists(art + "BackdropFx/daily_living_day.txt"), "the Daily tasks page has its guild hall (living_daily.py)");
        DailyBoardArt(art);
        ReaperShopArt(art);
        Check(File.Exists(art + "BackdropFx/trading_living_day.txt"), "the Trading Post page has its market (living_market.py)");
        // The Trading Post's merchant at his counter (living_booth.py, TradingPostPanel.Booth.cs): each shape at every look, drawn at a third
        // of the size trading.uss shows it, so his counter meets the card; and the counter's front (stall.py).
        string stallUss = File.ReadAllText("Assets/Resources/UI/Styles/trading.uss");
        foreach (var shape in new[] { new[] { "", "" }, new[] { "_slim", ".narrow" } })
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            {
                string spec = art + "BackdropFx/trading_booth_living_" + look + shape[0] + ".txt";
                if (!File.Exists(spec)) { missing.Add(spec); continue; }
                var size = System.Text.RegularExpressions.Regex.Match(File.ReadAllText(spec), @"(?m)^scene (\d+) (\d+)");
                Check(size.Success, spec + " says its scene's size");
                if (!size.Success) continue;
                var rule = System.Text.RegularExpressions.Regex.Match(stallUss, @"(?m)^\.trade-booth-scene" + shape[1].Replace(".", @"\.") + @" \{([^}]*)\}").Groups[1].Value;
                Check(rule.Contains("width: " + 3 * int.Parse(size.Groups[1].Value) + "px"), "trading.uss shows " + Path.GetFileName(spec) + " as wide as it's drawn");
                Check(shape[1] == ".narrow" || rule.Contains("height: " + 3 * int.Parse(size.Groups[2].Value) + "px"), "trading.uss shows " + Path.GetFileName(spec) + " as high as it's drawn");
            }
        foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            if (!File.Exists(art + "Ui/stall_front_" + look + ".png")) missing.Add("Ui/stall_front_" + look + ".png");
        // The Bank's vault and the Shop's store (living_rooms.py), drawn at the sizes RoomBackdrop.cs places the pages by.
        string rooms = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/RoomBackdrop.cs");
        foreach (var page in new[] { "bank", "shop" })
            foreach (var side in new[] { "", "_portrait" })
            {
                string spec = art + "BackdropFx/" + page + "_living_day" + side + ".txt";
                if (!File.Exists(spec)) { missing.Add(spec); continue; }
                var size = System.Text.RegularExpressions.Regex.Match(File.ReadAllText(spec), @"(?m)^scene (\d+) (\d+)");
                Check(size.Success && rooms.Contains("MakeSide(\"" + side + "\", " + size.Groups[1].Value + "f, " + size.Groups[2].Value + "f,"),
                    page + side + ": RoomBackdrop knows its scene's size");
            }
        // The store's counter (living_store.py) is where the shop puts the picked thing and its card.
        string store = File.ReadAllText("Tools/ArtGen/art/living_store.py"), shop = File.ReadAllText("Assets/Scripts/Game/UI/Panels/ShopPanel.Cabinet.cs");
        var lines = System.Text.RegularExpressions.Regex.Matches(store, @"self\.counter, self\.cx0, self\.cx1 = (\d+), (-?\d+),");
        Check(lines.Count == 2, "living_store.py: the tall counter's line, then the wide one's");
        if (lines.Count == 2) // nothing stands on the tall one: no shopkeeper upright
            Check(shop.Contains("CounterX = " + lines[1].Groups[2].Value + "f, CounterY = " + lines[1].Groups[1].Value + "f"), "ShopPanel knows the wide store's counter");
        foreach (var need in new[] { "back", "base", "crown", "drawer", "drawer_lit", "frame", "pin", "post", "shelf", "tag", "tag_can", "tag_off", "tag_on" })
            if (!File.Exists(art + "Ui/shop_" + need + ".png")) missing.Add("Ui/shop_" + need);
        // Sailing's backdrop (living_sailing.py, voyage.py): each voyage has a vessel and a scene of its own in
        // SailingBackdrop.Voyages, and those and the harbour are drawn at every look: still, looping, tall and blurred.
        var looks = new[] { "night", "dawn", "day", "dusk" };
        string sailCode = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/SailingBackdrop.cs");
        var seas = new List<string> { "moored" };
        foreach (var n in content.Skill("sailing").Nodes)
        {
            if (n.Group == ContentDb.DockChores) continue;
            var row = System.Text.RegularExpressions.Regex.Match(sailCode, "\"" + n.Id + "\", new\\[\\] \\{ \"(\\w+)\", \"(\\w+)\"");
            Check(row.Success, n.Id + " has its vessel and scene in SailingBackdrop.Voyages");
            if (!row.Success) continue;
            string boat = row.Groups[1].Value, sea = row.Groups[2].Value;
            Check(!seas.Contains(sea), n.Id + " sails a sea of its own, not another voyage's (" + sea + ")");
            seas.Add(sea);
            if (!File.Exists(art + "BackdropBlur/sailing_" + sea + ".png")) missing.Add("BackdropBlur/sailing_" + sea);
            foreach (var need in new[] { "wake_" + boat, "lights_" + boat })
                if (!File.Exists(art + "Voyage/" + need + ".png")) missing.Add("Voyage/" + need);
            string own = sea == "edge" || sea == "firmament" ? "_" + sea : ""; // SailingBackdrop.OwnLight
            foreach (var look in looks)
                foreach (var need in new[] { "vessel_" + boat + own + "_" + look, "mirror_" + boat + own + "_" + look, "vessel_" + boat + "_" + look })
                    if (!File.Exists(art + "Voyage/" + need + ".png")) missing.Add("Voyage/" + need);
        }
        foreach (var sea in seas)
        {
            foreach (var look in looks)
                foreach (var need in new[] { "Voyage/sea_" + sea + "_" + look + ".png", "BackdropFx/sailing_living_" + sea + "_" + look + ".txt", "BackdropFx/sailing_" + sea + "_living_" + look + "_portrait.txt" })
                    if (!File.Exists(art + need)) missing.Add(need);
            if (!File.Exists(art + "LivingBackdrops/sailing_" + sea + "_tall_blur.png")) missing.Add("LivingBackdrops/sailing_" + sea + "_tall_blur.png");
        }
        // Devotion's temple in living light (living_devotion.py): a loop per dressing, wide and tall, with both blurs, for
        // the bare temple and every god (SkillPanel.Living picks your patron's).
        if (File.Exists(art + "BackdropFx/devotion_living_none.txt"))
        {
            var dressings = new List<string> { "none" };
            foreach (var g in content.GodList) dressings.Add(g.Id);
            foreach (var god in dressings)
                foreach (var need in new[] { "BackdropFx/devotion_living_" + god + ".txt", "BackdropFx/devotion_living_" + god + "_portrait.txt",
                    "LivingBackdrops/devotion_" + god + "_blur.png", "LivingBackdrops/devotion_" + god + "_tall_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
        }
        // Construction's site in living light, a loop per stage of the build (living_construction.py): every stage has
        // its tall loop and both blurs, and all eight stages are there (Home.BuildStages).
        if (File.Exists(art + "BackdropFx/construction_living_s0.txt"))
            for (int k = 0; k < 8; k++)
                foreach (var need in new[] { "BackdropFx/construction_living_s" + k + ".txt", "BackdropFx/construction_living_s" + k + "_portrait.txt",
                    "LivingBackdrops/construction_s" + k + "_blur.png", "LivingBackdrops/construction_s" + k + "_tall_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
        // Fishing's spot scenes in living light (living_spots.py, SkillPanel.LivingSpots): every spot water but the idle
        // one has its loop and the cards' blur.
        if (Directory.Exists(art + "Underwater") && File.Exists(art + "BackdropFx/fishing_living.txt"))
            foreach (var f in Directory.GetFiles(art + "Underwater", "*.png"))
            {
                string scene = Path.GetFileNameWithoutExtension(f);
                if (scene == "empty") continue;
                foreach (var need in new[] { "BackdropFx/fishing_living_" + scene + ".txt", "LivingBackdrops/fishing_" + scene + "_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
            }
        // Woodcutting's tree scenes in living light (living_trees.py): every tree scene has its loop and blur.
        if (Directory.Exists(art + "TreeBackdrops") && File.Exists(art + "BackdropFx/woodcutting_living.txt"))
            foreach (var f in Directory.GetFiles(art + "TreeBackdrops", "*.png"))
            {
                string tree = Path.GetFileNameWithoutExtension(f);
                foreach (var need in new[] { "BackdropFx/woodcutting_living_" + tree + ".txt", "LivingBackdrops/woodcutting_" + tree + "_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
            }
        // Foraging's plant scenes in living light (living_forage.py): every plant scene has its loop and blur.
        if (Directory.Exists(art + "ForageBackdrops") && File.Exists(art + "BackdropFx/foraging_living.txt"))
            foreach (var f in Directory.GetFiles(art + "ForageBackdrops", "*.png"))
            {
                string plant = Path.GetFileNameWithoutExtension(f);
                foreach (var need in new[] { "BackdropFx/foraging_living_" + plant + ".txt", "LivingBackdrops/foraging_" + plant + "_blur.png" })
                    if (!File.Exists(art + need)) missing.Add(need);
            }
        // Thieving's jobs in living light (living_thieving.py JOBS): every job but a quest's has its place's loop and blur.
        if (File.Exists(art + "BackdropFx/thieving_living.txt"))
            foreach (var n in content.Skill("thieving").Nodes)
                if (!n.Id.StartsWith("quest_"))
                    foreach (var need in new[] { "BackdropFx/thieving_living_" + n.Id + ".txt", "LivingBackdrops/thieving_" + n.Id + "_blur.png" })
                        if (!File.Exists(art + need)) missing.Add(need);
        // Its work scene (thief_strip.py, thief_poses.py; WorkScene.cs strip mode): the job's place at every look, and the mark
        // (or chest, or front) frame for frame with the thief's motion for its kind.
        foreach (var n in content.Skill("thieving").Nodes)
        {
            if (n.Id.StartsWith("quest_")) continue;
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "work", "rest", "caught", "find", "burst", "creel" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string motion = n.Theft.Kind == TheftKind.Chest ? "pick" : n.Theft.Kind == TheftKind.BreakIn ? "pry" : n.Theft.Kind == TheftKind.Heist ? "wheel" : "creep";
            string mark = art + "Anim/" + n.Id + "_work.png", thief = art + "Anim/player_" + motion + "_strip.png";
            if (!File.Exists(thief)) missing.Add("Anim/player_" + motion + "_strip");
            else if (File.Exists(mark)) // 56 px frames against the thief's 48
                Check(PngWidth(mark) / 56 == PngWidth(thief) / 48, n.Id + ": its work clip has the thief clip's frames");
        }
        // Husbandry's barn chores (barn_strip.py, barn_poses.py; WorkScene.cs strip mode): the place at every look, the worker's
        // motion, and the job's five stages of 40 frames, 20 to a row of 90 x 48 px.
        foreach (var n in content.Skill("husbandry").Nodes)
        {
            if (n.Animal) continue;
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "player_" + n.Id + "_strip", "player_" + n.Id + "_strip_idle", n.Id + "_burst", n.Id + "_job" })
                if (!File.Exists(art + "Anim/" + clip + ".png")) missing.Add("Anim/" + clip);
            string job = art + "Anim/" + n.Id + "_job.png";
            if (File.Exists(job)) Check(PngWidth(job) == 20 * 90, n.Id + ": its job sheet is 20 frames of 90 px wide");
        }
        // Devotion's strip (shrine_strip.py, rite_poses.py; WorkScene.cs, RiteFx.cs): a shrine per god (and one for no patron) at every
        // look, the rite's sheet (none to five goes done, 26 frames of the hands each) and fire, every offering and each god's answer.
        var shrines = new List<string> { "none" };
        string riteFx = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/RiteFx.cs");
        foreach (var g in content.GodList)
        {
            shrines.Add(g.Id);
            if (!File.Exists(art + "Anim/answer_" + g.Id + ".png")) missing.Add("Anim/answer_" + g.Id);
            else Check(PngWidth(art + "Anim/answer_" + g.Id + ".png") == 12 * 56, g.Id + ": their answer's sheet is 12 frames of 56 px wide");
            Check(riteFx.Contains("{ \"" + g.Id + "\", Rgb("), g.Id + ": the colour their offering burns in (RiteFx.Flash)");
            foreach (var o in g.Offerings)
                if (!File.Exists(art + "Anim/offer_" + o.ItemId + ".png")) missing.Add("Anim/offer_" + o.ItemId);
                else Check(PngWidth(art + "Anim/offer_" + o.ItemId + ".png") == 13 * 112, o.ItemId + ": 13 frames of 112 px from the belt to the pyre");
        }
        foreach (var id in shrines)
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_shrine_" + id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_shrine_" + id + "_living_" + look + ".txt");
        if (!File.Exists(art + "Anim/rite_light.png")) missing.Add("Anim/rite_light");
        foreach (var n in content.Skill(Devotion.SkillId).Nodes)
        {
            Check(n.SceneVerb == (n.Pyre != null ? "pyre" : "incense"), n.Id + ": worked at the shrine (ContentDb.DevotionSkill SceneVerb)");
            foreach (var clip in new[] { "burst", "job", "fire" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string rite = art + "Anim/" + n.Id + "_job.png", blaze = art + "Anim/" + n.Id + "_fire.png";
            if (File.Exists(rite)) Check(PngWidth(rite) == 26 * 90, n.Id + ": its sheet is the hands' 26 frames of 90 px wide");
            if (File.Exists(blaze)) Check(PngWidth(blaze) == 12 * 56, n.Id + ": its fire's sheet is 12 frames of 56 px wide");
        }
        // Arcana's spells the same (arcana_strip.py, arcana_poses.py), at 104 x 48 px; one motion for all, its wand in each metal.
        string poses = File.ReadAllText("Tools/ArtGen/art/arcana_poses.py");
        foreach (var n in content.Skill("arcana").Nodes)
        {
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { n.Id + "_burst", n.Id + "_job" })
                if (!File.Exists(art + "Anim/" + clip + ".png")) missing.Add("Anim/" + clip);
            string job = art + "Anim/" + n.Id + "_job.png";
            if (File.Exists(job)) Check(PngWidth(job) == 20 * 104, n.Id + ": its job sheet is 20 frames of 104 px wide");
            // The pieces drawn round the plinth, and the glyph over the hand, are what the recipe takes.
            foreach (var i in n.Inputs)
            {
                if (i.ItemId.StartsWith("glyph_")) Check(poses.Contains("\"" + n.Id + "\": (\"" + i.ItemId.Substring(6) + "\""), n.Id + ": SPELLS (arcana_poses.py) has the glyph it takes");
                else if (n.Well == null) Check(poses.Contains("\"" + n.Id + "\": " + i.Count), n.Id + ": COUNT (arcana_poses.py) has how many pieces it takes");
            }
        }
        foreach (var metal in new[] { "", "_bronze", "_iron", "_steel", "_duskite", "_starsteel" })
            foreach (var clip in new[] { "player_cast_strip", "player_cast_strip_idle", "worker5_cast_strip" })
                if (!File.Exists(art + "Anim/" + clip + metal + ".png")) missing.Add("Anim/" + clip + metal);
        // Sailing (sail_strip.py, sail_poses.py; WorkScene.cs strip mode, Boat.cs): the place at every look; ashore and on other people's
        // decks the job's five goes and everyone's motion; on a voyage the boat, her cargo, and who sails her.
        string[] sailors = { "player", "worker2", "worker3", "worker4", "worker5" }, stations = { "brace", "stow", "swab", "lookout" };
        Action<string, int, int> sheet = (name, w, h) =>
        {
            string file = art + "Anim/" + name + ".png";
            if (!File.Exists(file)) missing.Add("Anim/" + name);
            else Check(PngWidth(file) == w && PngHeight(file) == h, name + ": its sheet is " + w + " x " + h);
        };
        foreach (var n in content.Skill("sailing").Nodes)
        {
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
            {
                string spec = art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt";
                if (!File.Exists(spec)) { missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt"); continue; }
                bool slides = File.ReadAllText(spec).Contains("\nslide ");
                Check(slides == !n.Id.StartsWith("dock_"), n.Id + " " + look + ": the shore slides past under way, and only then");
            }
            if (n.SceneVerb == null)
            {
                sheet(n.Id + "_job", 20 * 90, 10 * 48);
                sheet(n.Id + "_burst", 9 * 48, 48);
                foreach (var who in sailors)
                    foreach (var tail in new[] { "_sailor", "_sailor_idle" })
                        if (!File.Exists(art + "Anim/" + who + "_" + n.Id + tail + ".png")) missing.Add("Anim/" + who + "_" + n.Id + tail);
                continue;
            }
            sheet(n.Id + "_cargo", 16, 16);
            sheet(n.Id + "_hold", 6 * (n.SceneVerb == "steer" ? 60 : 62), n.SceneVerb == "steer" ? 27 : 33);
            if (n.SceneVerb == "steer") sheet(n.Id + "_skiff", 4 * 112, 2 * 48);
            else
            {
                sheet(n.Id + "_ship", 4 * 332, 2 * 72);
                sheet(n.Id + "_shipsmall", 4 * 204, 2 * 72);
            }
        }
        foreach (var kind in new[] { "skiff", "ship", "shipsmall" })
            foreach (var foam in new[] { "_wake", "_rest" })
                sheet(kind + foam, 4 * ((kind == "skiff" ? 112 : kind == "ship" ? 332 : 204) + 28), 4 * 12);
        sheet("boat_spray", 10 * 48, 28);
        sheet("ship_lamps", 78, 72);
        var aboard = new List<string> { "player_ship_strip", "foreman_ship_strip", "foreman_steer_strip" };
        foreach (var who in sailors) aboard.Add(who + "_steer_strip");
        for (int i = 1; i < sailors.Length; i++) foreach (var s in stations) aboard.Add(sailors[i] + "_" + s + "_strip");
        foreach (var clip in aboard)
        {
            sheet(clip, 26 * 64, 64);
            sheet(clip + "_idle", 2 * 64, 64);
        }
        // Herblore's brews (brew_strip.py, brew_poses.py; WorkScene.cs strip mode): the place at every look, and the cauldron and
        // the brew frame for frame with the brewer.
        foreach (var clip in new[] { "player_brew_strip", "player_brew_strip_idle", "brew_rack" })
            if (!File.Exists(art + "Anim/" + clip + ".png")) missing.Add("Anim/" + clip);
        foreach (var n in content.Skill("herblore").Nodes)
        {
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "work", "rest", "glow", "simmer", "creel", "burst", "find0", "find1", "find2", "find3", "find4" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            foreach (var clip in new[] { "work", "glow" })
                if (File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png"))
                    Check(PngWidth(art + "Anim/" + n.Id + "_" + clip + ".png") == 26 * 48, n.Id + ": its " + clip + " clip has the brewer's 26 frames");
        }
        // Devotion's backdrop follows the patron (Devotion.BackdropId, SkillPanel): every god has their dressing of the temple.
        foreach (var g in content.GodList)
        {
            if (!File.Exists(art + "Backdrops/" + Devotion.BackdropId(g) + ".png")) missing.Add("Backdrops/" + Devotion.BackdropId(g));
            if (!File.Exists(art + "BackdropGlow/" + Devotion.BackdropId(g) + ".png")) missing.Add("BackdropGlow/" + Devotion.BackdropId(g));
        }
        // Woodcutting's tree scenes (ArtGen living_trees.py, tree_scenes.py): every tree has its own place behind the node list (with
        // its blur) and a forest behind the work scene (Anim/bg_<tree>, with a DayLight spec for day and night).
        foreach (var n in content.Skill("woodcutting").Nodes)
        {
            if (!File.Exists(art + "TreeBackdrops/" + n.Id + ".png")) missing.Add("TreeBackdrops/" + n.Id);
            if (!File.Exists(art + "TreeBackdropBlur/" + n.Id + ".png")) missing.Add("TreeBackdropBlur/" + n.Id);
            if (!File.Exists(art + "Anim/bg_" + n.Id + ".png")) missing.Add("Anim/bg_" + n.Id);
            // The work scene (wood_strip.py; WorkScene.cs strip mode): its forest at every look and the tall tree's clips.
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "tall", "shake0", "shake1", "shake2", "shake3", "shake4", "fell", "stump", "grow", "burst" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
        }
        // Foraging's plant scenes (ArtGen living_forage.py, forage_bars.py): every plant has its own place behind the node
        // list (with its blur) and behind the work scene (Anim/bg_<plant>, with a DayLight spec for day and night).
        foreach (var n in content.Skill("foraging").Nodes)
        {
            if (!File.Exists(art + "ForageBackdrops/" + n.Id + ".png")) missing.Add("ForageBackdrops/" + n.Id);
            if (!File.Exists(art + "ForageBackdropBlur/" + n.Id + ".png")) missing.Add("ForageBackdropBlur/" + n.Id);
            if (!File.Exists(art + "Anim/bg_" + n.Id + ".png")) missing.Add("Anim/bg_" + n.Id);
            // The work scene (forage_strip.py, forage_plants.py; WorkScene.cs strip mode): its place at every look, the plant
            // picked bare part by part, the toss (and a weed's) and the basket.
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "tall", "sway0", "sway4", "shake0", "shake4", "fell", "stump", "grow", "burst", "find", "weed", "creel" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string gives = "\"" + n.Id + "\": \"" + n.Outputs[0].ItemId + "\"";
            Check(File.ReadAllText("Tools/ArtGen/anim.py").Contains(gives), n.Id + ": anim.py PLANT_GIVES tosses what it gives (" + gives + ")");
        }
        // Fishing's underwater backdrops (ArtGen underwater.py, UnderwaterFish.cs): every spot has its water (its own scene or
        // its Group's) with a blurred copy, and catches at least one raw fish to swim in it.
        foreach (var n in content.Skill("fishing").Nodes)
        {
            string water = File.Exists(art + "Underwater/" + n.Id + ".png") ? n.Id : (n.Group ?? "").ToLowerInvariant();
            if (!File.Exists(art + "Underwater/" + water + ".png")) missing.Add("Underwater/" + n.Id + " (or its Group)");
            else if (!File.Exists(art + "UnderwaterBlur/" + water + ".png")) missing.Add("UnderwaterBlur/" + water);
            // The work scene (fish_strip.py, fish_poses.py; WorkScene.cs strip mode): its water at every look, the line frame for
            // frame with the angler, the splash, the catch and the creel.
            foreach (var look in new[] { "night", "dawn", "day", "dusk" })
                if (!File.Exists(art + "BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt")) missing.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
            foreach (var clip in new[] { "work", "burst", "find", "creel" })
                if (!File.Exists(art + "Anim/" + n.Id + "_" + clip + ".png")) missing.Add("Anim/" + n.Id + "_" + clip);
            string line = art + "Anim/" + n.Id + "_work.png", angler = art + "Anim/player_" + n.Id + "_strip.png";
            if (!File.Exists(angler)) angler = art + "Anim/player_fish_strip.png";
            if (!File.Exists(angler)) missing.Add("Anim/player_fish_strip");
            else if (File.Exists(line)) Check(PngWidth(line) == PngWidth(angler), n.Id + ": its line has the angler clip's frames");
            Check(n.Outputs.Exists(d => d.ItemId != null && d.ItemId.StartsWith("raw_")), n.Id + " catches no raw fish to swim in its water");
        }
        // The banner kit's planks and ribbons (ArtGen signs()).
        foreach (var id in new[] { "plank_wood", "plank_wood_mid", "plank_wood_small", "ribbon_roll", "ribbon_roll_small", "ribbon_face", "ribbon_face_small", "ribbon_face_off", "ribbon_face_off_small",
            // The achievements page's banners and trophies (ArtGen achievement_hall.py).
            "banner_rod", "banner_cloth", "banner_cloth_trim", "banner_roll", "banner_roll_caps", "banner_tail", "banner_tail_hem", "banner_ghost", "trophy_shield", "trophy_shield_done",
            // The Trading Post's market stall (ArtGen stall.py).
            "stall_awning", "stall_awning_dye", "stall_wall", "stall_shelf", "stall_post", "stall_counter", "stall_counter_front", "stall_pennant", "stall_pennant_dye",
            "stall_crate", "stall_crate_on", "stall_crate_small", "stall_crate_small_on", "stall_price", "stall_price_small", "stall_sign", "stall_sign_on", "stall_beam",
            "stall_chain", "stall_lantern", "stall_glow", "stall_tag", "stall_tag_on", "stall_pin" })
            if (!File.Exists(art + "Ui/" + id + ".png")) missing.Add("Ui/" + id);
        // Cursor cosmetics are sprites (ArtGen cursors()), named by cosmetic id.
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Cursor))
            if (!c.IsDefault && !File.Exists(art + "Cursors/" + c.Id + ".png")) missing.Add("Cursors/" + c.Id);
        foreach (var id in new[] { "Skills/shop", "Skills/wiki", "Ui/fade_top", "Ui/chevron_up" }) if (!File.Exists(art + id + ".png")) missing.Add(id);
        foreach (var id in new[] { "Skills/pets", "Skills/completion", "Skills/statistics", "Skills/bank", "Skills/combat", "Characters/player", "Anim/player_chop", "Anim/player_chop_idle" })
            if (!File.Exists(art + id + ".png")) missing.Add(id);
        // Cartography's map scene (MapScene.cs): the world map, 32 px a tile of WorldMap, the points of interest's own
        // sprites (both art/worldland.py), and the marker.
        if (content.Skill(Cartography.SkillId) != null)
        {
            foreach (var id in new[] { "Ui/world_map", "Ui/world_rim", "Ui/world_sky", "Ui/map_marker", "Ui/map_poi" }) if (!File.Exists(art + id + ".png")) missing.Add(id);
            if (File.Exists(art + "Ui/world_map.png"))
            {
                var png = File.ReadAllBytes(art + "Ui/world_map.png");
                int pw = png[16] << 24 | png[17] << 16 | png[18] << 8 | png[19], ph = png[20] << 24 | png[21] << 16 | png[22] << 8 | png[23];
                Check(pw == WorldMap.Cols * 32 && ph == WorldMap.Rows * 32, "world map is 32 px a tile of WorldMap: " + pw + "x" + ph);
            }
            // The painter clears a spot (and leads roads) to each point of interest's tile: its table must match PoiList.
            string painter = File.ReadAllText("Tools/ArtGen/art/worldland.py");
            foreach (var p in content.PoiList)
            {
                if (!File.Exists(art + "Sites/" + p.Id + ".png")) missing.Add("Sites/" + p.Id);
                string row = "\"" + p.Id + "\": home(" + (WorldMap.Col(p.Tile) - WorldMap.HomeCol) + ", " + (WorldMap.Row(p.Tile) - WorldMap.HomeRow) + ")";
                Check(painter.Contains(row), "worldland.py SITES needs " + row);
            }
            // Combat's areas: a landmark each on the map, at their MapTile, and the trail's dots on the way there.
            string areaPainter = File.ReadAllText("Tools/ArtGen/art/worldareas.py");
            var trail = new HashSet<string>();
            if (!File.Exists(art + "Ui/world_trail.txt")) missing.Add("Ui/world_trail.txt");
            else
                foreach (var line in File.ReadAllLines(art + "Ui/world_trail.txt"))
                {
                    var p = line.Split(' ');
                    if (p[0] == "#") continue;
                    trail.Add(p[0]);
                    Check(content.Area(p[0]) != null && p.Length % 3 == 1, "world_trail.txt: a known area, then x y sea for each dot: " + p[0]);
                    for (int i = 1; i + 2 < p.Length; i += 3)
                    {
                        int tx = int.Parse(p[i]) / 32, ty = int.Parse(p[i + 1]) / 32;
                        Check(tx >= 0 && tx < WorldMap.Cols && ty >= 0 && ty < WorldMap.Rows, "world_trail.txt: " + p[0] + "'s dots are on the map");
                    }
                }
            foreach (var a in content.AreaList)
            {
                string row = "\"" + a.Id + "\": (" + WorldMap.Col(a.MapTile) + ", " + WorldMap.Row(a.MapTile) + ")";
                Check(areaPainter.Contains(row), "worldareas.py AREAS needs " + row);
                Check(a.UnlockArea == null || trail.Contains(a.Id), "worldareas.py TRAIL needs a way to " + a.Id);
            }
        }
        Check(missing.Count == 0, "missing sprites: " + string.Join(", ", missing.ToArray()));
    }

    /// <summary>The names in Styles/order.txt (UiStyles.cs): every style file, in the order the game puts them on.</summary>
    static List<string> StyleOrder()
    {
        var names = new List<string>();
        foreach (var line in File.ReadAllLines("Assets/Resources/UI/Styles/order.txt"))
            if (line.Trim().Length > 0 && line[0] != '#') names.Add(line.Trim());
        return names;
    }

    /// <summary>Every style file, joined in the order the game puts them on.</summary>
    static string ReadUss()
    {
        var sb = new System.Text.StringBuilder();
        foreach (var name in StyleOrder()) sb.AppendLine(File.ReadAllText("Assets/Resources/UI/Styles/" + name + ".uss"));
        return sb.ToString();
    }

    /// <summary>Quest steps with a place of their own behind the node list (ArtGen living_quests.py, SkillPanel.NodeScene): each still
    /// names a quest-only node and comes with its blur, its loop and the loop's blur; the ones the owner approved are there. Each has the
    /// strip over the list too (<see cref="QuestStrip"/>).</summary>
    static void QuestPlaces()
    {
        const string art = "Assets/Resources/Art/";
        var content = ContentDb.CreateDefault();
        var steps = new Dictionary<string, NodeDef>();
        foreach (var sk in content.SkillList) foreach (var n in sk.QuestNodes) steps[n.Id] = n;
        var places = new HashSet<string>();
        foreach (var f in Directory.GetFiles(art + "QuestBackdrops", "*.png")) places.Add(Path.GetFileNameWithoutExtension(f));
        foreach (var id in new[] { "quest_wade_reeds", "quest_slip_past", "quest_follow_feathers", "quest_stake_out", "quest_mine_starstone" })
            Check(places.Contains(id), id + " has a place of its own");
        foreach (var id in places)
        {
            NodeDef n;
            Check(steps.TryGetValue(id, out n), "a quest place for a real quest step: " + id);
            if (n == null) continue;
            Check(n.QuestId != null, id + " belongs to a quest (SkillPanel.SceneFolder asks that)");
            foreach (var need in new[] { "QuestBackdropBlur/" + id + ".png", "BackdropFx/" + n.SkillId + "_living_" + id + ".txt", "BackdropFx/living_" + id + ".png", "LivingBackdrops/" + n.SkillId + "_" + id + "_blur.png" })
                Check(File.Exists(art + need), "quest place art: " + need);
            QuestStrip(n, art);
        }
        // Who stands at a place of always-night is lit for it, and what they work is drawn in that light already.
        string sky = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/FarmStripSky.cs"), work = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/WorkScene.cs");
        string mine = File.ReadAllText("Assets/Scripts/Game/UI/Scenes/MineStrip.cs");
        // The same motion on a bigger target (copper, then the starstone; a guard, then a Lightkeeper) lays the lanes out again.
        Check(work.Contains("v == laneVerb && target == laneTarget"), "WorkScene.SyncLanes: another size of target is another layout");
        var nights = System.Text.RegularExpressions.Regex.Match(work, @"HashSet<string> Nights = new HashSet<string> \{([^}]*)\}");
        Check(nights.Success, "WorkScene.Nights found");
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(nights.Groups[1].Value, "\"(\\w+)\""))
            Check(sky.Contains("{ \"farmstrip_" + m.Groups[1].Value + "\", Rgb(") || mine.Contains("{ \"" + m.Groups[1].Value + "\", new Color("),
                m.Groups[1].Value + ": the light on who works there (FarmStripSky.Nights or MineStrip.Open)");
    }

    /// <summary>A quest step's strip (ArtGen quest_strip.py, quest_work.py; WorkScene.cs): its place, and what's worked there in its skill's clips.</summary>
    static void QuestStrip(NodeDef n, string art)
    {
        var need = new List<string>();
        if (n.SkillId == SkillIds.Mining) { need.Add("MineStrip/" + n.Id + ".png"); need.Add("BackdropFx/minestrip_" + n.Id + ".txt"); }
        else foreach (var look in new[] { "night", "dawn", "day", "dusk" }) need.Add("BackdropFx/farmstrip_" + n.Id + "_living_" + look + ".txt");
        bool theft = n.SkillId == "thieving";
        var frames = new Dictionary<string, int[]>(); // clip -> frames, their px
        frames["idle"] = new[] { 1, 48 };
        if (theft)
        {
            int px = n.Id == "quest_slip_past" ? 96 : 56; // a Lightkeeper's light goes over you (WorkScene.TheftAt)
            foreach (var c in new[] { "work", "rest", "caught" }) frames[c] = new[] { c == "work" ? 40 : c == "rest" ? 2 : 9, px };
            frames["find"] = new[] { 16, 96 }; frames["burst"] = new[] { 5, 96 }; frames["creel"] = new[] { 6, 56 };
        }
        else
        {
            foreach (var c in new[] { "tall:5", "stump:1", "grow:8", "sway0:8", "sway1:8", "sway2:8", "sway3:8", "sway4:8" })
                frames[c.Split(':')[0]] = new[] { int.Parse(c.Split(':')[1]), 96 };
            foreach (var c in new[] { "fell", "shake0", "shake1", "shake2", "shake3", "shake4" }) frames[c] = new[] { 0, 96 };
            if (n.SkillId == "foraging")
            {
                frames["find"] = new[] { 10, 96 }; frames["burst"] = new[] { 10, 96 }; frames["creel"] = new[] { 6, 48 };
                if (n.Outputs.Count > 1) frames["coins"] = new[] { 10, 96 }; // they fly in, and the basket is no fuller
            }
        }
        foreach (var f in need) Check(File.Exists(art + f), "quest strip art: " + f);
        foreach (var kv in frames)
        {
            string clip = art + "Anim/" + n.Id + "_" + kv.Key + ".png";
            Check(File.Exists(clip), "quest strip art: Anim/" + n.Id + "_" + kv.Key);
            if (File.Exists(clip) && kv.Value[0] > 0) Check(PngWidth(clip) == kv.Value[0] * kv.Value[1], n.Id + "_" + kv.Key + ": " + kv.Value[0] + " frames of " + kv.Value[1] + " px");
        }
        if (n.Id != "quest_wade_reeds") return; // the others are worked in their skill's own clips
        foreach (var who in new[] { "player", "worker2", "worker3", "worker4", "worker5" })
            foreach (var c in new[] { "", "_idle" })
            {
                string wading = art + "Anim/" + who + "_" + n.Id + "_strip" + c + ".png", dry = art + "Anim/" + who + "_forage" + c + ".png";
                Check(File.Exists(wading), "quest strip art: " + who + " in the water" + c);
                if (File.Exists(wading) && File.Exists(dry)) Check(PngWidth(wading) == PngWidth(dry), who + c + ": in the water, frame for frame as on land");
            }
    }

    /// <summary>Each style file is in order.txt once, and none imports another: Unity can drop such a link for good, and the file's
    /// screens then show as plain text (UiStyles.cs).</summary>
    static void UssOrder()
    {
        var order = StyleOrder();
        Check(new HashSet<string>(order).Count == order.Count, "a style file is in order.txt twice");
        foreach (var name in order) Check(File.Exists("Assets/Resources/UI/Styles/" + name + ".uss"), "order.txt names a missing file: " + name);
        foreach (var f in Directory.GetFiles("Assets/Resources/UI", "*.uss", SearchOption.AllDirectories))
        {
            Check(order.Contains(Path.GetFileNameWithoutExtension(f)), f + " is not in Styles/order.txt, so the game never uses it");
            Check(!File.ReadAllText(f).Contains("@import"), f + " uses @import: name the file in Styles/order.txt");
        }
    }

    /// <summary>Unity warns about a pseudo-class it doesn't know and ignores it (so the rule isn't limited to that child).</summary>
    static void UssPseudoClasses()
    {
        var known = new HashSet<string> { "hover", "active", "inactive", "focus", "disabled", "enabled", "checked", "root" };
        foreach (var f in Directory.GetFiles("Assets/Resources/UI", "*.uss", SearchOption.AllDirectories))
        {
            var uss = System.Text.RegularExpressions.Regex.Replace(File.ReadAllText(f), @"/\*.*?\*/", "", System.Text.RegularExpressions.RegexOptions.Singleline);
            foreach (System.Text.RegularExpressions.Match selector in System.Text.RegularExpressions.Regex.Matches(uss, @"[^{};]+(?=\{)"))
                foreach (System.Text.RegularExpressions.Match p in System.Text.RegularExpressions.Regex.Matches(selector.Value, @":([\w-]+)"))
                    Check(known.Contains(p.Groups[1].Value), Path.GetFileName(f) + ": USS has no :" + p.Groups[1].Value + " (first/last child: Ui.MarkEnds)");
        }
    }

    static void UssColours()
    {
        // Every cosmetic and item category has its rules; skill colours come from content (SkillDef.Color).
        var uss = ReadUss();
        foreach (ItemCategory cat in Enum.GetValues(typeof(ItemCategory)))
            Check(uss.Contains(".tone-cat-" + cat.ToString().ToLowerInvariant() + " {"), "USS colour for item category " + cat);
        foreach (var c in content.CosmeticList)
            Check(c.IsDefault || c.Slot == CosmeticSlot.Cursor || CosmeticDef.IsLook(c.Slot) || uss.Contains("." + c.Id + " "), "USS rules for cosmetic " + c.Id);
        // Cursors are sprites set by CursorSkin: each one needs its hotspot there, and CursorSkin names real cursors.
        var cursorSkin = File.ReadAllText("Assets/Scripts/Game/UI/Fx/CursorSkin.cs");
        foreach (var c in content.CosmeticsFor(CosmeticSlot.Cursor))
            Check(c.IsDefault || cursorSkin.Contains("{ \"" + c.Id + "\", new Look("), "CursorSkin look for " + c.Id);
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(cursorSkin, @"\{ ""(\w+)"", new Look\("))
            Check(content.Cosmetic(m.Groups[1].Value) != null, "CursorSkin names unknown cosmetic " + m.Groups[1].Value);
        // Unity refuses to show an unreadable texture as the pointer.
        Check(System.Text.RegularExpressions.Regex.IsMatch(File.ReadAllText("Assets/Scripts/Editor/PixelArtImporter.cs"),
            @"isReadable = [^;]*Folder \+ ""Cursors/"""), "PixelArtImporter imports Art/Cursors readable");
        // Each slot's Appearance preview (AppearancePanel.Preview) is styled by its own selector.
        var preview = new Dictionary<CosmeticSlot, string>
        {
            { CosmeticSlot.Frame, ".frame-swatch." }, { CosmeticSlot.Background, ".bg-swatch." },
        };
        foreach (var c in content.CosmeticList)
        {
            string sel;
            if (!c.IsDefault && preview.TryGetValue(c.Slot, out sel)) Check(uss.Contains(sel + c.Id), "USS preview " + sel + c.Id);
            if (!c.IsDefault && c.Slot == CosmeticSlot.Frame) Check(uss.Contains("." + c.Id + " .banner-card"), "banner cards stay square under " + c.Id + " (banner.uss)");
            if (!c.IsDefault && c.Slot == CosmeticSlot.Background)
                Check(uss.Contains("resource(\"Art/Backgrounds/Thumbs/" + c.Id + "\")"), "USS preview picture for " + c.Id);
        }
        // A worn background shows instead of the pages' own scenes: pages ask PageBackdrops, never the setting alone.
        foreach (var f in Directory.GetFiles("Assets/Scripts/Game/UI", "*.cs", SearchOption.AllDirectories))
            if (!f.EndsWith("BackgroundScene.cs") && !f.EndsWith("SettingsPanel.cs"))
                foreach (var line in File.ReadAllLines(f))
                    Check(!line.Contains("Settings.SkillBackdrops") || line.Contains("//"), Path.GetFileName(f) + " asks PageBackdrops.On, not Settings.SkillBackdrops");
        // CosmeticFx (moving cosmetics) names real cosmetics.
        var fx = File.ReadAllText("Assets/Scripts/Game/UI/Fx/CosmeticFx.cs");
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

    static void DevSpawn()
    {
        var g = NewGame();
        Check(g.DevGive("bar_steel", 250) == 250 && g.State.Bank.Count("bar_steel") == 250, "spawned into bank");
        Check(!Completion.HasItem(g.State, "bar_steel") && g.State.Stats.Get(Stat.DevSpawned("bar_steel")) == 250, "not counted as obtained");
        Check(g.DevGive("bar_steel", -1000) == -250 && g.State.Bank.Count("bar_steel") == 0, "remove clamps to owned");
        Check(g.DevGive("nope", 5) == 0, "unknown item ignored");
        g.DevGive(ItemIds.Coins, 1000000);
        g.DevGive("bar_bronze", 50);
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(10);
        string why;
        Check(g.Buy("woodcutting_tool_bronze", out why), "spawned coins spend: " + why);
    }

    static void DevPets()
    {
        var g = NewGame();
        var pet = content.PetList[0];
        Check(g.DevSetPet(pet.Id, true) && g.State.Pets.ContainsKey(pet.Id), "pet given");
        Check(g.State.Stats.Get(Stat.PetsFound) == 0, "not counted as found");
        Check(!g.DevSetPet(pet.Id, true), "already owned");
        Check(g.DevSetPet(pet.Id, false) && !g.State.Pets.ContainsKey(pet.Id), "pet taken");
        Check(!g.DevSetPet("nope", true), "unknown pet ignored");
    }

    static void DevQuests()
    {
        var g = NewGame();
        foreach (var q in content.QuestList)
        {
            Check(g.DevFinishQuest(q.Id) && Quests.IsDone(g.State, q.Id), "finished: " + q.Name);
            g.DevResetQuest(q.Id);
            Check(Quests.Progress(g.State, q.Id) == null, "reset: " + q.Name);
            g.DevQuestStep(q.Id);
            Check(Quests.Status(content, g.State, q) == QuestStatus.InProgress, "one step starts it: " + q.Name);
        }
        Check(!g.DevFinishQuest("nope"), "unknown quest");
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
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(10);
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
        g.State.PlayerHp = PlayerHealth.Max(g.Content, g.State);
        g.DevSetAllLevels(1);
        foreach (var s in content.SkillList) Check(g.State.Level(s.Id) == 1 && g.State.Skill(s.Id).Xp == 0, s.Id + " reset");
        foreach (var s in content.SkillList) Check(Ranks.Of(g.State, s.Id) == 0, s.Id + " rank reset");
        SkillDef career = null;
        foreach (var s in content.SkillList) if (career == null && s.HasRanks) career = s;
        g.DevSetLevel(career.Id, career.Ranks[Ranks.Practitioner].Level);
        Check(Ranks.Of(g.State, career.Id) == Ranks.Practitioner, "rank follows a middle level");
        Check(Talents.PointsSpent(content, g.State, style) == 0, "spent skill points refunded");
        Check(g.State.PlayerHp <= PlayerHealth.Max(g.Content, g.State), "HP kept within the new max");
    }

    /// <summary>A generated .wav, or the owner's own clip (.mp3/.ogg) that soundgen.py leaves alone.</summary>
    static bool SfxExists(string name)
    {
        foreach (var ext in new[] { ".wav", ".mp3", ".ogg" })
            if (File.Exists("Assets/Resources/Audio/Sfx/" + name + ext)) return true;
        return false;
    }

    static void ContentWiredIn()
    {
        var missing = new List<string>();
        foreach (var sk in content.SkillList)
            if (sk.Sound != null && !SfxExists(sk.Sound)) missing.Add("Sfx/" + sk.Sound + " (soundgen.py)");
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
            var mt = First(w, "proficiency");
            Check(mt != null && mt.Kind == WikiKind.Topic && mt.Id == Wiki.ProficiencyTopic, "wiki search 'proficiency' opens the Proficiency topic");
            if (mt != null)
            {
                var mg = NewGame();
                var mn = content.SkillList[0].Nodes[0];
                mg.AddProficiencyXp(content.SkillList[0].Id, mn.Id, 1e6);
                var mp = w.Page(mt, mg);
                bool listed = false;
                foreach (var sec in mp.Sections) foreach (var l in sec.Lines) if (l.Link != null && l.Link.Id == mn.Id) listed = true;
                Check(!string.IsNullOrEmpty(mp.Summary) && listed, "Proficiency topic lists your trained nodes");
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

        // Completion log: every item sorts into a chapter by what it is, or is named in LogChapters.Placed.
        foreach (var it in content.ItemList) Check(LogChapters.Find(content, it) != null, it.Id + " needs its completion-log chapter (LogChapters.Placed)");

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
                if (n.Repair > 0) ng.State.ShackRepairs = n.Repair - 1; // the shack's repairs go in order (Shack.cs)
                if (n.Survey != null || n.Hidden || n.Edge != EdgeSite.None) ng.DevChartMap(); // Cartography: its terrain in reach; hidden nodes found; the map's edge reached
                foreach (var i in n.Inputs) ng.DevGive(i.ItemId, i.Count * 1000);
                if (n.Pyre != null) // Devotion: a pyre burns for a patron, with one of their offerings
                {
                    var god = content.GodList[0];
                    ng.State.Patron = god.Id;
                    ng.DevGive(god.Offerings[0].ItemId, 1000);
                }
                ng.DevGive("shrimp", 100);
                ng.SetFood("shrimp");
                string why;
                if (n.Plot) // plots grow on their own and are harvested (Game.Farm.cs)
                {
                    ng.DevGive(n.Seed, 1);
                    int plot = n.PlotTier * GameRules.FarmPlotsPerTier; // the first plot of the crop's tier
                    ng.State.FarmPlots[plot].Open = true;
                    Check(ng.Plant(plot, n.Id, out why), "plant " + n.Id + ": " + why);
                    ng.Tick(n.ActionSeconds + 1);
                    Check(ng.Harvest(plot, out why), "harvest " + n.Id + ": " + why);
                    Check(ng.State.Stats.Get(Stat.NodeActions(n.Id)) > 0, n.Id + " completes actions");
                    continue;
                }
                if (n.Animal) // animals live in pens and are harvested on the pens' clock (Game.Pens.cs)
                {
                    ng.DevGive(n.Stock, 1);
                    int slot = n.PenTier * GameRules.PenSlotsPerTier; // the first slot of its pen
                    ng.State.Pens[slot].Open = true;
                    Check(ng.PlaceAnimal(slot, n.Id, out why), "place " + n.Id + ": " + why);
                    ng.Tick(GameRules.PenHarvestSeconds + 1);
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
            Check(StartFight(mg, m, out why), "fight " + m.Id + ": " + why);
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
        foreach (var x in c.DungeonList) ids.Add("dungeon " + x.Id);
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
        c.AddItem(new ItemDef { Id = "royal_jelly", Name = "Royal Jelly", Category = ItemCategory.Food });
        c.AddMonster(new MonsterDef { Id = "rat", Name = "Rat" });
        var errors = string.Join("\n", c.Validate().ToArray());
        foreach (var want in new[] {
            "beekeeping: skill needs Color", "beekeeping: skill needs About text", "beekeeping: skill needs a pet", "beekeeping: no level achievements",
            "beekeeping: skill needs a scene Verb", "beekeeping: skill needs a Sound", "beekeeping: skill needs shop upgrades",
            "beekeeping: no level 1 node", "hive_honey: Xp must be > 0", "hive_honey: node gives nothing",
            "royal_jelly: needs a SellValue", "royal_jelly: Food items need Heal", "royal_jelly: nothing gives this item",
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
        var c4 = ContentDb.CreateDefault();
        var side = c4.Talent("ranged_recover_arrows");
        side.Requires = "ranged_marksman";
        side.Value = 0.2;
        var melee = c4.Talent("melee_veteran");
        melee.Effect = TalentEffect.FreeAmmo;
        errs = string.Join("\n", c4.Validate().ToArray());
        Check(errs.Contains(side.Id + ": a side node requires the talent it hangs beside") && errs.Contains("ranged: a maxed tree saves more ammo")
            && errs.Contains(melee.Id + ": only Archery and Sorcery use ammo"), "a side node in the wrong place, saving too much, or for Melee");
        var c3 = ContentDb.CreateDefault();
        var u = c3.UpgradeList.Find(x => x.Kind == UpgradeKind.Efficiency);
        u.Value = -0.5;
        Check(string.Join("\n", c3.Validate().ToArray()).Contains(u.Id + ": Efficiency value per level must be > 0"), "negative speed upgrade");
    }

    static void DevInstantDeaths()
    {
        // In a fight: the real death (the Reaper, HP refilled, the fight stopped with the monster's name).
        var g = NewGame();
        g.State.Bank.Add("copper_sword", 1);
        g.Equip("copper_sword");
        string why, stop = null;
        g.ActionChanged += r => stop = r;
        Check(g.StartCombat(content.MonsterList[0].Id, out why), "fight: " + why);
        g.State.PlayerHp = 1;
        g.DevDie();
        Check(g.IsIdle && stop != null && stop.Contains("defeated") && Reaper.Awaits(g.State), "died in the fight: " + stop);
        Check(g.State.Stats.Get(Stat.Deaths) == 1 && g.State.PlayerHp == PlayerHealth.Max(g.Content, g.State), "counted, HP refilled");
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

    /// <summary>Every About window "Feeds into" link (SkillDef.Feeds) is real: one of the skill's node outputs is a
    /// recipe input, seed or workplace of the other skill, or its spell glyph, arrow or gear (Sorcery, Archery, Melee),
    /// food (Hitpoints) or tea (Thieving). And every recipe input has a maker that lists the recipe's skill.</summary>
    static void SkillFeedsAreReal()
    {
        var makes = new Dictionary<string, HashSet<string>>();
        foreach (var s in content.SkillList)
        {
            var set = makes[s.Id] = new HashSet<string>();
            foreach (var n in s.Nodes)
                foreach (var d in n.Outputs)
                {
                    if (d.Cargo) continue;
                    set.Add(d.ItemId);
                    if (d.OneOf != null) foreach (var o in d.OneOf) set.Add(o);
                }
        }
        Func<string, HashSet<string>> takes = id =>
        {
            var set = new HashSet<string>();
            var sk = content.Skill(id);
            foreach (var n in sk.Nodes)
            {
                foreach (var i in n.Inputs) set.Add(i.ItemId);
                foreach (var m in n.Materials) set.Add(m.ItemId);
                if (n.Seed != null) set.Add(n.Seed);
            }
            foreach (var r in sk.Ranks) if (r.WorkplaceId != null) set.Add(r.WorkplaceId);
            if (id == SkillIds.Magic) foreach (var sp in content.SpellList) foreach (var g in sp.Glyphs) set.Add(g.ItemId);
            if (id == SkillIds.Ranged) foreach (var a in content.ArrowList) set.Add(a.Id);
            foreach (var it in content.ItemList)
            {
                if (it.Equip != null && it.Equip.SkillId == id) set.Add(it.Id);
                if (id == SkillIds.Hitpoints && it.Heal > 0) set.Add(it.Id);
                if (id == "thieving" && it.Stature > 0) set.Add(it.Id);
                if (CombatStyle.IsStyle(id) && it.Potion != null && it.Potion.Kind == PotionKind.Combat) set.Add(it.Id); // the potion belt
            }
            return set;
        };
        foreach (var s in content.SkillList)
            foreach (var f in s.Feeds)
                Check(makes[s.Id].Overlaps(takes(f.SkillId)), s.Id + " feeds " + f.SkillId + " (" + f.What + "), but nothing it makes is used there");
        foreach (var s in content.SkillList)
        {
            if (s.Kind != SkillKind.Processing) continue;
            var listed = new HashSet<string>();
            foreach (var l in content.SkillsFeeding(s.Id)) listed.Add(l.SkillId);
            foreach (var n in s.Nodes)
                foreach (var i in n.Inputs)
                {
                    bool made = false, covered = false;
                    foreach (var kv in makes)
                        if (kv.Key != s.Id && kv.Key != "thieving" && kv.Key != "sailing" && kv.Value.Contains(i.ItemId))
                        { made = true; if (listed.Contains(kv.Key)) covered = true; }
                    Check(!made || covered, s.Id + ": " + n.Name + " uses " + i.ItemId + ", but no skill that makes it lists " + s.Id + " in Feeds");
                }
        }
    }
}
