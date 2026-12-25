using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void FarmPlotsGrow()
    {
        var g = NewGame();
        var potato = content.Node("farming", "potato_patch");
        var onion = content.Node("farming", "onion_patch");
        var mint = content.Node("farming", "mint_planter");
        var apple = content.Node("farming", "apple_tree");
        double grow = g.ActionSeconds(potato);
        Check(g.PlotCount == 15 && g.PlotUnlocked(0) && !g.PlotUnlocked(1) && g.PlotsOpen == 1, "fifteen plots, the first bed open");
        Check(g.PlotEmpty(0) && g.PlotCrop(0) == null, "it starts empty");
        // Each rank has its tier of plots, and each crop grows in one tier.
        for (int i = 0; i < g.PlotCount; i++) Check(GameRules.FarmPlotTier(i) == i / 5, "plot " + i + " is in tier " + i / 5);
        foreach (var n in content.Skill("farming").Nodes)
            if (n.Plot) Check(n.Rank >= n.PlotTier && n.Group == ContentDb.FarmTierGroups[n.PlotTier], n.Name + ": its tier's rank and group");
            else Check(n.Rank == 0 && n.Group == "Farm chores", n.Name + " is a farmhand's chore");
        Check(potato.PlotTier == 0 && mint.PlotTier == 1 && apple.PlotTier == 2 && apple.Perennial && !mint.Perennial, "beds, planters, trees");
        string why;
        g.State.Ranks["farming"] = Ranks.Apprentice; // NewGame starts every skill at its top rank
        g.DevGive("potato_seed", 2);
        Check(g.CanStartSkill("farming", "pull_weeds") == null, "a farmhand does chores");
        g.State.Bank.TryRemove("potato_seed", 2);
        Check(!g.Plant(0, potato.Id, out why) && why.Contains("Potato Seed"), "no seed, no planting: " + why);
        g.DevGive("potato_seed", 2);
        g.DevGive("onion_seed", 1);
        Check(!g.Plant(0, onion.Id, out why) && why.Contains("level " + onion.LevelRequired), "your Farming level decides which seeds you can plant: " + why);
        Check(!g.Plant(1, potato.Id, out why), "not in a locked plot");
        Check(g.Plant(0, potato.Id, out why) && g.State.Bank.Count("potato_seed") == 1, "a farmhand plants their own bed: " + why);
        Check(!g.Plant(0, potato.Id, out why), "can't plant twice: " + why);
        g.Tick(grow / 2);
        Check(Math.Abs(g.PlotProgress01(0) - 0.5) < 1e-6 && !g.PlotRipe(0), "half grown: " + g.PlotProgress01(0));
        Check(!g.Harvest(0, out why) && why.Contains("still growing"), "can't harvest while growing: " + why);
        g.Tick(grow * 10);
        Check(g.PlotRipe(0) && g.PlotGrown(0) == grow, "ripe, and waits there");
        Check(g.State.Stats.Get(Stat.SkillSeconds("farming")) > grow, "time trained counts the field growing");
        bool heard = false;
        g.ActionCompleted += info => { if (info.NodeId == potato.Id && info.Plot == 0 && !info.Farmhand) heard = true; };
        double xp = g.State.Skill("farming").Xp;
        Check(g.Harvest(0, out why), "harvest: " + why);
        long got = g.State.Bank.Count("potato");
        Check(got >= 4 && got <= 12, "4-6 potatoes (doubled at most): " + got);
        Check(g.State.Skill("farming").Xp - xp == potato.Xp, "a harvest's xp");
        Check(heard && g.State.Stats.Get(Stat.NodeActions(potato.Id)) == 1, "counts as one action");
        Check(g.PlotEmpty(0) && g.PlotCrop(0) == potato && g.State.Bank.Count("potato_seed") == 1, "left empty, remembering its crop");
        g.Tick(grow * 2);
        Check(g.PlotEmpty(0), "an empty plot isn't planted by itself");
        Check(!g.StartSkill("farming", potato.Id, out why), "crops aren't started like nodes: " + why);

        // Unlocking: in order within a tier, at a level, for coins; the herb planters need a Farmer, the trees a Farm Owner.
        Check(g.CanUnlockPlot(2) != null, "plots open in order");
        Check(g.CanUnlockPlot(1).Contains("level 5"), "the second bed needs Farming 5: " + g.CanUnlockPlot(1));
        g.State.Skill("farming").Xp = XpTable.XpForLevel(5);
        g.State.Bank.TryRemove("coins", g.State.Bank.Count("coins")); // level rewards paid out on the way
        Check(g.CanUnlockPlot(1) != null && g.CanUnlockPlot(1).Contains("coins"), "the second bed costs coins: " + g.CanUnlockPlot(1));
        g.DevGive("coins", 10000000);
        long before = g.State.Bank.Count("coins");
        Check(g.UnlockPlot(1, out why) && g.PlotUnlocked(1) && g.State.Bank.Count("coins") == before - GameRules.FarmPlotCosts[1], "unlock the second: " + why);
        g.State.Skill("farming").Xp = XpTable.XpForLevel(60);
        Check(g.CanUnlockPlot(5).StartsWith("Needs Farmer rank: claim it with "), "a farmhand has no herb planters: " + g.CanUnlockPlot(5));
        Check(g.CanUnlockPlot(6) != null, "nor the second before the first");
        g.State.Ranks["farming"] = Ranks.Practitioner;
        Check(g.UnlockPlot(5, out why) && g.State.Bank.Count("coins") == before - GameRules.FarmPlotCosts[1], "a Farmer opens the first planter, free: " + why);
        Check(g.CanUnlockPlot(10).StartsWith("Needs Farm Owner rank: claim it with "), "a Farmer has no orchard: " + g.CanUnlockPlot(10));
        g.DevGive("mint_seed", 2);
        Check(!g.Plant(0, mint.Id, out why) && why.Contains("herb planter"), "herbs don't grow in a vegetable bed: " + why);
        Check(!g.Plant(5, potato.Id, out why) && why.Contains("vegetable bed"), "nor potatoes in a planter: " + why);
        Check(g.FirstEmptyPlot(mint) == 5 && g.FirstEmptyPlot(potato) == 0, "a crop's first empty plot is in its tier");
        Check(g.Plant(5, mint.Id, out why), "mint in the planter: " + why);
        Check(g.Plant(1, onion.Id, out why), "onions in the new bed: " + why);
        Check(g.SuggestedCrop(0) == potato, "a quick plant uses the plot's last crop");
        g.State.Bank.TryRemove("potato_seed", 1);
        g.DevGive("onion_seed", 1);
        Check(g.SuggestedCrop(0) == onion, "or the best crop you have a seed for");
        g.DevGive("potato_seed", 1);
        Check(g.PlantAll() == 1 && g.PlotCrop(0) == potato, "plant all replants each plot with its last crop");
        Check(g.FirstEmptyPlot() == -1 && g.CropsGrowing(potato) == 1 && g.CropsGrowing(onion) == 1, "all growing");
        g.Tick(g.ActionSeconds(mint) + 1);
        Check(g.HarvestAll() == 3, "harvest all takes every ripe plot");
        Check(g.State.Bank.Count("mint") >= 3, "mint for the teas");

        // A Farm Owner plants a tree once; it fruits again after each harvest, with no new sapling, until uprooted.
        g.State.Ranks["farming"] = Ranks.Master;
        Check(g.UnlockPlot(10, out why), "a Farm Owner opens the orchard: " + why);
        g.DevGive("apple_sapling", 1);
        Check(g.Plant(10, apple.Id, out why) && g.State.Bank.Count("apple_sapling") == 0, "plant the sapling: " + why);
        for (int k = 0; k < 3; k++)
        {
            g.Tick(g.ActionSeconds(apple) + 1);
            Check(g.Harvest(10, out why) && g.PlotPlanted(10) && !g.PlotRipe(10), "harvest " + (k + 1) + ": the tree keeps growing: " + why);
        }
        Check(g.State.Stats.Get(Stat.NodeActions(apple.Id)) == 3 && g.State.Bank.Count("apple") >= 12, "three harvests from one sapling");
        Check(g.Uproot(10, out why) && g.PlotEmpty(10), "uproot it to plant another: " + why);
        Check(!g.Uproot(10, out why), "nothing left to uproot");
    }

    /// <summary>Farming's time trained is real time: a chore while crops grow counts once (and so does the pet's roll).</summary>
    static void FarmTimeCountsOnce()
    {
        var g = NewGame();
        string why;
        var key = Stat.SkillSeconds("farming");
        g.DevGive("potato_seed", 1);
        Check(g.Plant(0, "potato_patch", out why), "plant: " + why);
        g.Tick(30);
        Check(Math.Abs(g.State.Stats.Get(key) - 30) < 1e-6, "a growing field counts as training: " + g.State.Stats.Get(key));
        Check(g.StartSkill("farming", "pull_weeds", out why), "pull weeds: " + why);
        for (int i = 0; i < 30; i++) g.Tick(1);
        Check(!g.PlotRipe(0) && Math.Abs(g.State.Stats.Get(key) - 60) < 1e-6, "a chore while it grows counts once: " + g.State.Stats.Get(key));
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        g.Tick(30);
        Check(Math.Abs(g.State.Stats.Get(key) - 90) < 1e-6, "the field counts while you do another skill: " + g.State.Stats.Get(key));
    }

    static void FarmExtras()
    {
        var g = NewGame();
        var potato = content.Node("farming", "potato_patch");
        g.State.Skill("farming").Xp = XpTable.XpForLevel(Ranks.PractitionerLevel);
        g.DevGive("potato_seed", 10);
        string why;
        g.Plant(0, potato.Id, out why);
        g.Tick(100);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Math.Abs(back.PlotGrown(0) - 100) < 1e-9 && back.PlotCrop(0) == potato && back.PlotPlanted(0), "the field is saved: " + back.PlotGrown(0));
        g.DevGive("coins", 100000);
        g.State.Skill("farming").Xp = XpTable.XpForLevel(40);
        g.UnlockPlot(1, out why);
        g.HarvestAll();
        back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        g.State.Ranks["farming"] = Ranks.Practitioner;
        g.UnlockPlot(5, out why);
        back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.PlotUnlocked(1) && !back.PlotUnlocked(2) && back.PlotUnlocked(5) && back.PlotsOpen == 3, "unlocked plots are saved");
        Check(g.CanBuyOvertime("farming") != null, "no overtime for crops");
        g.State.Skill("farming").Xp = XpTable.XpForLevel(99);
        g.DevGive("gloves_farming", 1);
        Check(g.EquipTo("farming", 0, "gloves_farming", out why), "wear the farmer's gloves in the farming set: " + why);
        double grow = g.ActionSeconds(potato);
        g.Tick(grow);
        g.HarvestAll();
        Check(g.Plant(0, potato.Id, out why), "replant: " + why);
        grow = g.ActionSeconds(potato); // the harvest raised proficiency, which can shorten the grow
        Check(Math.Abs(g.PlotGrown(0) - grow * 0.25) < 1e-6, "gloves: the plot starts 25% grown: " + g.PlotGrown(0) / grow);
        for (int seed = 0; seed < 30; seed++)
            foreach (var d in Dailies.Generate(g, seed))
                Check(d.SkillId != "farming", "no farming dailies");
    }

    static void FarmSeeds()
    {
        // Old saves (v13: one plot per crop): the crops that were growing fill the new field, the rest give their seeds back.
        var g = NewGame();
        var d = Json.Parse(SaveSerializer.ToJson(g.State)) as Dictionary<string, object>;
        d["version"] = 13L;
        d.Remove("farm");
        var old = new Dictionary<string, object>();
        foreach (var id in new[] { "potato_patch", "onion_patch", "cabbage_patch", "wheat_field", "pumpkin_patch", "moonmelon_patch" }) old[id] = 50.0;
        d["plots"] = old;
        var m = new Game(content, SaveSerializer.FromJson(Json.Write(d)));
        Check(m.PlotUnlocked(4) && m.PlotPlanted(4) && m.PlotCrop(0) == content.Node("farming", "potato_patch") && m.PlotGrown(0) == 50,
            "v13 save: five growing crops fill the field");
        Check(m.State.Bank.Count("moonmelon_seed") == 1, "the sixth gives its seed back");

        // v14 saves: the field needs the Farmer rank now. One that worked its field keeps it; a fresh one starts as a Farmhand.
        foreach (var worked in new[] { true, false })
        {
            var e = Json.Parse(SaveSerializer.ToJson(g.State)) as Dictionary<string, object>;
            e["version"] = 14L;
            e["ranks"] = new Dictionary<string, object>();
            e["farm"] = new Dictionary<string, object> { { "open", 1L }, { "plots", new List<object> {
                new Dictionary<string, object> { { "crop", "potato_patch" }, { "planted", worked }, { "grown", 10.0 } } } } };
            var v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
            Check(v.Rank("farming") == (worked ? Ranks.Practitioner : Ranks.Apprentice), "v14 save " + (worked ? "with" : "without") + " a crop growing: rank " + v.Rank("farming"));
        }

        // v15 saves: a count of open plots becomes a flag on each, and the farmhand's picking jobs become chores.
        {
            var e = Json.Parse(SaveSerializer.ToJson(g.State)) as Dictionary<string, object>;
            e["version"] = 15L;
            e["farm"] = new Dictionary<string, object> { { "open", 3L }, { "plots", new List<object> {
                new Dictionary<string, object> { { "crop", "onion_patch" }, { "planted", true }, { "grown", 10.0 } } } } };
            e["action"] = new Dictionary<string, object> { { "kind", ActionSave.KindSkill }, { "skill", "farming" }, { "node", "pick_onions" } };
            Json.GetObject(e, "skills")["farming"] = new Dictionary<string, object> { { "xp", XpTable.XpForLevel(10) },
                { "mastery", new Dictionary<string, object> { { "pick_potatoes", 500.0 } } } };
            Json.GetObject(e, "stats")[Stat.NodeActions("reap_wheat")] = 7.0;
            var v = new Game(content, SaveSerializer.FromJson(Json.Write(e)));
            Check(v.PlotUnlocked(0) && v.PlotUnlocked(2) && !v.PlotUnlocked(3) && v.PlotsOpen == 3 && v.PlotCrop(0).Id == "onion_patch" && v.PlotPlanted(0),
                "v15 save: the first three beds stay open, the crop keeps growing");
            Check(v.State.Skill("farming").GetProficiencyXp("pull_weeds") - 500 * (GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond) < 1e-6 && v.State.Skill("farming").GetProficiencyXp("pull_weeds") - 500 * (GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond) > -1e-6, "picking potatoes' proficiency moves to pulling weeds");
            Check(v.State.Stats.Get(Stat.NodeActions("plant_seeds")) == 7, "and reaping wheat's actions to planting seeds");
            var sa = v.CurrentAction as SkillAction;
            Check(sa != null && sa.Node.Id == "till_soil", "an action picking onions becomes tilling soil");
        }

        // A farmhand plants and replants their plot with its last crop while there are seeds, then leaves it empty.
        var potato = content.Node("farming", "potato_patch");
        double grow = g.ActionSeconds(potato);
        var f = NewGame();
        f.State.Ranks["farming"] = 2;
        f.State.Upgrades["farming_worker2"] = 1;
        f.State.Skill("farming").Xp = XpTable.XpForLevel(Ranks.MasterLevel);
        Check(f.FarmhandAt(0) == 0, "the farmhand works the only plot");
        f.DevGive("potato_seed", 4);
        string why;
        Check(f.Plant(0, potato.Id, out why), "you choose the crop: " + why);
        f.Tick(grow * 10);
        Check(f.State.Stats.Get(Stat.NodeActions(potato.Id)) == 4 && f.PlotEmpty(0) && f.State.Bank.Count("potato_seed") == 0,
            "four seeds, four harvests: " + f.State.Stats.Get(Stat.NodeActions(potato.Id)));
        f.DevGive("potato_seed", 1);
        f.Tick(1);
        Check(f.PlotPlanted(0), "a seed turns up: the farmhand plants it");

        // Every crop's seed is loot, kept by Sell all, and its sources are on the wiki.
        var w = new Wiki(content);
        foreach (var n in content.Skill("farming").Nodes)
        {
            if (!n.Plot || n.Id == Burning.PatchId) continue; // a farmhand's picking job; the Charcoal Patch grows from burnt food
            Check(n.Seed != null && content.IsMaterial(n.Seed), n.Id + ": a seed that Sell all keeps");
            bool dropped = false;
            foreach (var mo in content.MonsterList) foreach (var dr in mo.Drops) if (dr.ItemId == n.Seed) dropped = true;
            foreach (var sk in content.SkillList) foreach (var t in sk.Nodes) if (t.Theft != null) foreach (var dr in t.Outputs) if (dr.ItemId == n.Seed) dropped = true;
            Check(dropped, n.Seed + " drops from a monster or a pickpocket target");
            var page = w.Page(w.Search(content.ItemName(n.Seed))[0], g);
            Check(page.Sections.Exists(sec => sec.Title == "Used for" && sec.Lines.Exists(l => l.Label.Contains(n.Name))), n.Seed + ": the wiki says it's planted for " + n.Name);
        }
    }

    static void SkillProficiency()
    {
        var def = content.Skill("woodcutting");
        int n = Proficiency.CountingNodes(def), hidden = def.Nodes.FindAll(x => x.Hidden).Count;
        Check(hidden == 3 && n == def.Nodes.Count - hidden, "Woodcutting's three hidden places aren't part of its 100%");
        var st = new SkillState("woodcutting");
        foreach (var x in def.Nodes) if (!x.Hidden) st.ProficiencyXp[x.Id] = Proficiency.NodeShare(def, x);
        Check(Proficiency.SkillPercent(def, st) == 100, "100% without finding a hidden node");
        foreach (var x in def.Nodes) st.ProficiencyXp[x.Id] = 0;
        foreach (var x in def.Nodes) if (x.Hidden) st.ProficiencyXp[x.Id] = Proficiency.NodeShare(def, x);
        Check(Proficiency.SkillPercent(def, st) == 100 * hidden / n, "a hidden node adds its share: " + Proficiency.SkillPercent(def, st) + "%");
        foreach (var x in def.Nodes) st.ProficiencyXp[x.Id] = 0;
        Check(Proficiency.SkillPercent(def, st) == 0, "fresh skill: proficiency 0%");
        foreach (var x in def.Nodes) st.ProficiencyXp[x.Id] = ProficiencyCurve.XpForLevel(99);
        Check(Proficiency.SkillPercent(def, st) == 100, "every node 99, hidden ones too: 100%, not more");
        foreach (var x in def.Nodes) st.ProficiencyXp[x.Id] = x.Hidden ? 0 : Proficiency.NodeShare(def, x);
        Check(Proficiency.SkillPercent(def, st) == 100, "every node at its share: 100%");
        st.ProficiencyXp[def.Nodes[0].Id] = Proficiency.NodeShare(def, def.Nodes[0]) / 2;
        Check(Proficiency.SkillPercent(def, st) == (int)Math.Floor(100 - 50.0 / n), "one node half its share: " + Proficiency.SkillPercent(def, st) + "%");
        foreach (var x in def.Nodes) st.ProficiencyXp[x.Id] = 0;
        st.ProficiencyXp[def.Nodes[0].Id] = XpTable.XpForLevel(99);
        Check(Proficiency.SkillPercent(def, st) == 100 / n, "one node past its share counts only its share: " + Proficiency.SkillPercent(def, st) + "%");
        // The same time to 100% in every skill, however many nodes it has.
        foreach (var sk in content.SkillList)
        {
            if (Proficiency.CountingNodes(sk) == 0) continue;
            double hours = 0;
            foreach (var x in sk.Nodes)
                if (Proficiency.CountsForSkill(x) && !x.Hidden) hours += Proficiency.NodeShare(sk, x) / x.ProficiencyXpPerAction * x.ActionSeconds / 3600;
            Check(Math.Abs(hours - GameRules.SkillProficiencyHours) < 1e-6, sk.Name + ": 100% takes " + GameRules.SkillProficiencyHours + "h of work: " + hours);
        }
        // One node to proficiency 99: the same 100h of its work on every node, quick actions or slow.
        foreach (var sk in content.SkillList)
            foreach (var x in sk.Nodes)
            {
                if (x.ActionSeconds <= 0 || x.ProficiencyXpPerAction <= 1) continue;
                double h99 = ProficiencyCurve.XpForLevel(99) / x.ProficiencyXpPerAction * x.ActionSeconds / 3600;
                Check(Math.Abs(h99 - GameRules.NodeProficiencyHours) < 1e-6, x.Id + ": proficiency 99 takes " + GameRules.NodeProficiencyHours + "h: " + h99);
            }
        // Saves from before (v25) keep their skill percent: node XP scales by the new rate over the old.
        {
            var old = NewGame();
            var wc = content.Skill("woodcutting");
            old.State.Skill("woodcutting").ProficiencyXp["tree_normal"] = 900;
            string json = SaveSerializer.ToJson(old.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 25");
            var up = SaveSerializer.FromJson(json);
            double k = GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond;
            Check(Math.Abs(up.Skill("woodcutting").GetProficiencyXp("tree_normal") - 900 * k) < 1e-6, "v25 save: node proficiency XP x" + k);
            var oldShare = Proficiency.NodeShare(wc, wc.Node("tree_normal")) / k; // the share at the old rate
            Check(Math.Abs(900 / oldShare - Proficiency.NodeShareFilled(wc, up.Skill("woodcutting"), wc.Node("tree_normal"))) < 1e-9, "v25 save: the node fills as much of its share as before");
        }
        // Construction's shack repairs are done once: they can't hold the skill below 100%.
        var con = content.Skill(Home.SkillId);
        var cs = new SkillState(con.Id);
        int repairs = 0;
        foreach (var x in con.Nodes) if (x.Repair > 0) repairs++; else cs.ProficiencyXp[x.Id] = ProficiencyCurve.XpForLevel(99);
        Check(repairs > 0 && Proficiency.SkillPercent(con, cs) == 100, "Construction: every repeatable node 99 is 100% (" + repairs + " repairs left out): " + Proficiency.SkillPercent(con, cs) + "%");
        // In play the percent (and its unlocks) moves with proficiency XP, not only on a node's level-up.
        var g = NewGame();
        var tree = content.Node("woodcutting", "tree_normal");
        foreach (var x in def.Nodes) if (x != tree && !x.Hidden) g.State.Skill("woodcutting").ProficiencyXp[x.Id] = Proficiency.NodeShare(def, x) * 0.5;
        double share = Proficiency.NodeShare(def, tree);
        g.AddProficiencyXp("woodcutting", tree.Id, share * 0.46);
        g.InvalidateStats();
        int before = g.SkillProficiency("woodcutting");
        double extra = g.ExtraChance(tree);
        g.AddProficiencyXp("woodcutting", tree.Id, share * 0.08);
        Check(before == 49 && g.SkillProficiency("woodcutting") == 50, "the cached percent follows XP: " + before + "% -> " + g.SkillProficiency("woodcutting") + "%");
        Check(g.ExtraChance(tree) > extra, "reaching an unlock by XP alone takes effect at once");
    }

    static void QuestRewardLines()
    {
        int seen = 0, items = 0, skills = 0, nodes = 0;
        foreach (var q in content.QuestList)
        {
            var rewards = new List<QuestReward> { q.Reward };
            foreach (var s in q.Steps) foreach (var ch in s.Choices) rewards.Add(ch.Reward);
            foreach (var rw in rewards)
            {
                var lines = rw.Lines(content);
                var texts = rw.Describe(content);
                Check(lines.Count == texts.Count && (lines.Count == 0) == rw.IsEmpty, q.Id + ": a line per thing given");
                for (int i = 0; i < lines.Count; i++)
                {
                    var l = lines[i];
                    bool item = content.Item(l.ItemId) != null, skill = l.SkillId != null && content.Skill(l.SkillId) != null, node = l.Node != null;
                    Check((item ? 1 : 0) + (skill ? 1 : 0) + (node ? 1 : 0) == 1, q.Id + ": \"" + l.Text + "\" is about one item, skill or node");
                    Check(l.Text == texts[i] && l.Text.Length > 0, q.Id + ": the same text as Describe");
                    seen++;
                    if (item) items++;
                    if (skill) skills++;
                    if (node) nodes++;
                }
            }
        }
        Check(seen > 0 && items > 0 && skills > 0 && nodes > 0, "every kind of reward is in the quests: " + items + " items, " + skills + " skills, " + nodes + " nodes");
    }

    static void QuestProficiency()
    {
        var g = NewGame();
        Check(g.SkillProficiency(SkillIds.Questing) == 0, "no quests done: 0%");
        int sum = 0;
        foreach (var q in content.QuestList)
        {
            g.DevQuestStep(q.Id); // started
            Check(g.SkillProficiency(SkillIds.Questing) == sum, q.Id + ": starting gives none");
            double bonus = 1 + Proficiency.SkillBonus(Proficiency.QuestUnlocks, sum, SkillUnlockKind.Xp), xp = g.State.Skill(SkillIds.Questing).Xp;
            g.DevFinishQuest(q.Id);
            sum += q.Proficiency;
            Check(g.SkillProficiency(SkillIds.Questing) == sum, q.Id + ": " + g.SkillProficiency(SkillIds.Questing) + "% after finishing, wanted " + sum + "% (the cached percent moved)");
            double got = g.State.Skill(SkillIds.Questing).Xp - xp;
            Check(Math.Abs(got - q.TotalXp * bonus) < 1e-6, q.Id + ": pays its XP with the bonus from before it: " + got);
        }
        Check(sum >= 5, "the quests reach the first unlock: " + sum + "%");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.SkillProficiency(SkillIds.Questing) == sum, "it comes from the finished quests, so old saves have it too");

        int last = 0;
        foreach (var u in Proficiency.QuestUnlocks)
        {
            Check(u.Kind == SkillUnlockKind.Xp && u.Percent > last && u.Percent <= 100, "quest unlocks are XP and ascend");
            last = u.Percent;
        }
        Check(Math.Abs(Proficiency.SkillBonus(Proficiency.QuestUnlocks, 100, SkillUnlockKind.Xp) - 0.30) < 1e-9, "100%: +30% Questing XP");
        Check(Proficiency.UnlocksFor("mining") == Proficiency.SkillUnlocks, "other skills keep theirs");
    }

    static void SkillProficiencyUnlocks()
    {
        Check(Proficiency.SkillBonus(0, SkillUnlockKind.Xp) == 0, "no unlock at 0%");
        Check(Math.Abs(Proficiency.SkillBonus(100, SkillUnlockKind.Xp) - 0.17) < 1e-9, "100%: +17% xp");
        Check(Math.Abs(Proficiency.SkillBonus(100, SkillUnlockKind.Speed) - 0.10) < 1e-9, "100%: +10% speed");
        Check(Math.Abs(Proficiency.SkillBonus(100, SkillUnlockKind.Yield) - 0.10) < 1e-9, "100%: +10% extra resource");
        Check(Proficiency.NextSkillUnlock(0).Percent == 5 && Proficiency.NextSkillUnlock(100) == null, "next unlock");
        int last = 0;
        foreach (var u in Proficiency.SkillUnlocks) { Check(u.Percent >= last && u.Percent <= 100, "unlocks ascend"); last = u.Percent; }

        // In play: every woodcutting node at 99 makes the skill faster, doubles more and gives more XP.
        var g = NewGame();
        var def = content.Skill("woodcutting");
        var node = def.Nodes[0];
        double secs = g.ActionSeconds(node), dbl = g.ExtraChance(node);
        Check(g.SkillProficiency("woodcutting") == 0, "fresh game: 0%");
        foreach (var x in def.Nodes) g.AddProficiencyXp("woodcutting", x.Id, ProficiencyCurve.XpForLevel(99));
        Check(g.SkillProficiency("woodcutting") == 100, "all 99: 100% (cache refreshed)");
        Check(g.ActionSeconds(node) < secs * Proficiency.ActionTimeMultiplier(99) / 1.09, "speed unlocks apply: " + g.ActionSeconds(node) + " vs " + secs);
        Check(Math.Abs(g.ExtraChance(node) - (dbl + Proficiency.ExtraChance(99) + 0.10)) < 1e-9, "yield unlocks apply: " + g.ExtraChance(node));
        double before = g.State.Skill("woodcutting").Xp;
        g.AddXp("woodcutting", 100);
        double gained = g.State.Skill("woodcutting").Xp - before;
        Check(gained >= 117 - 1e-6, "xp unlocks apply: " + gained);
        Check(g.State.Stats.Get(Stat.ProficiencyXp) > 16.9, "extra xp counted");
    }

    static void CookingReaches99()
    {
        var sk = content.Skill("cooking");
        int top = 0, lastHeal = 0;
        var nodes = new List<NodeDef>(sk.Nodes);
        Func<NodeDef, int> healOf = n => content.Item(n.Outputs[0].ItemId).Heal;
        nodes.Sort((a, b) => a.LevelRequired != b.LevelRequired ? a.LevelRequired.CompareTo(b.LevelRequired) : healOf(a).CompareTo(healOf(b)));
        foreach (var n in nodes)
        {
            top = Math.Max(top, n.LevelRequired);
            if (content.Item(n.Outputs[0].ItemId).Stature > 0) continue; // teas: their own ladder (StatureTeas)
            if (n.Butchers != null) continue; // butchering makes raw meat, not food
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
        g.State.Skill("cooking").ProficiencyXp["cook_starfeast"] = ProficiencyCurve.XpForLevel(GameRules.BurnCleanProficiency); // never burns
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
            if (raw == "clam_beard") continue; // the Clam Bed's catch is woven, not eaten (tier 6's robes)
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
        g.Tick(130);
        long ore = g.State.Bank.Count("ore_starsteel");
        Check(ore >= 15, "fallen star ore in 130s: " + ore);
        Check(g.State.Level("mining") == 99, "still level 99");
    }

    static void Woodcutting()
    {
        var g = NewGame();
        int completions = 0;
        g.ActionCompleted += i => completions++;
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "start: " + why);
        var tree = content.Node("woodcutting", "tree_normal");
        g.Tick(tree.ActionSeconds * 10);
        Check(completions == 10, "10 chops in " + tree.ActionSeconds * 10 + "s, got " + completions);
        Check(g.State.Bank.Count("log_normal") >= 10, "logs in bank");
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - tree.Xp * 10) < 1e-6, "10 chops' xp");
        Check(g.State.Skill("woodcutting").GetProficiencyXp("tree_normal") > 0, "proficiency xp");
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
            string want = c.IsRankWorkplace(it.Id) ? "Rank Items" : it.Id.StartsWith("bark_") ? "Bark" : it.Id == "bowstring" || it.Id.StartsWith("unstrung_") ? "Bows" : it.Id.StartsWith("blank_staff_") ? "Staves" : it.Id == "thread" ? "Leather" : it.Id == "cloth" || it.Id.StartsWith("cloth_") ? "Robes"
                : it.Id == "cooking_dish" || it.Id == "molten_glass" || it.Id == ContentDb.VialId ? "Pottery & Glass"
                : it.Totem != null ? (it.Totem.Kind == TotemKind.Combat ? "Bone Totems" : "Totems")
                : it.Id == "gold_ring" ? "Jewellery" : it.Jewel != null ? "Skilling Jewellery"
                : it.Equip == null ? null : it.Equip.Effect != GearEffect.None ? "Hunting Gear" : it.Equip.Set != null ? "Hunting Sets" : Gear.ArmourStyle(it.Equip) == SkillIds.Ranged ? "Leather" : Gear.ArmourStyle(it.Equip) == SkillIds.Magic ? "Robes"
                : it.Equip.SkillId == SkillIds.Ranged ? "Bows" : it.Equip.SkillId == SkillIds.Magic ? "Staves" : "Jewellery";
            Check(n.Group == want, n.Id + " is under " + n.Group + ", expected " + want);
        }
        Check(string.Join(",", order.ToArray()) == "Bows,Staves,Totems,Bone Totems,Jewellery,Skilling Jewellery,Bark,Leather,Robes,Hunting Gear,Hunting Sets,Pottery & Glass,Rank Items", "crafting header order: " + string.Join(",", order.ToArray()));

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
            if (it.Equip == null || it.Equip.Slot != EquipSlot.Weapon || it.Equip.SkillId != SkillIds.Ranged || it.Equip.NoAmmo) continue; // tier 0: a drop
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
            { "spot_shrimp", "Coast" }, { "spot_mackerel", "Coast" }, { "spot_sea_bass", "Coast" }, { "spot_clam_bed", "Coast" }, { "spot_moonray", "Coast" }, { "spot_anglerfish", "Coast" },
            { "spot_trout", "River" }, { "spot_salmon", "River" }, { "spot_catfish", "River" }, { "spot_sturgeon", "River" }, { "spot_sturgeon_falls", "River" },
            { "spot_perch", "Lake" }, { "spot_pike", "Lake" }, { "spot_mirror_deeps", "Lake" }, { "spot_glimmerfin", "Lake" }, { "spot_ferry_landing", "Lake" }, { "spot_leviathan_pool", "Lake" },
        };
        var nodes = content.Skill("fishing").Nodes;
        Check(nodes.Count == want.Count, "fishing has " + nodes.Count + " spots; file new ones under a body of water here");
        foreach (var n in nodes)
            Check(want.ContainsKey(n.Id) && want[n.Id] == n.Group, n.Id + " is under " + n.Group);
    }

    static void MiningGroups()
    {
        var gems = new HashSet<string>();
        foreach (var g in ContentDb.Gems) gems.Add(g.Rock);
        foreach (var n in content.Skill("mining").Nodes)
            Check(n.Group == (gems.Contains(n.Id) ? "Gem Rocks" : n.Hidden ? "Charted Land" : "Core Ores"), n.Id + " is under " + n.Group);
        Check(content.Skill("mining").Nodes[0].Group == "Core Ores", "Core Ores header comes first");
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
        Check(bars == 12, "one smelt per metal (the ten armour metals, silver and gold)");
        // Every skill files every node under a header; bark trees sit apart from log trees.
        foreach (var s in c.SkillList) foreach (var n in s.Nodes) Check(!string.IsNullOrEmpty(n.Group), n.Id + " has a header (Group)");
        Check(c.Skill("woodcutting").Node("tree_birch").Group == "Bark" && c.Skill("woodcutting").Node("tree_oak").Group == "Logs", "woodcutting: Logs and Bark");
        Check(c.Skill("cooking").Node("brew_nettle_tea").Group == "Teas" && c.Skill("cooking").Node("cook_baked_potato").Group == "Meals", "cooking: Fish, Meals, Teas");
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
        Check(!g.StartSkill("smithing", "smelt_bronze", out why) && why.Contains("level 10"), "bronze waits for Smithing 10: " + why);
        g.DevSetLevel("smithing", 10);
        string stopReason = null;
        g.ActionChanged += r => stopReason = r;
        Check(g.StartSkill("smithing", "smelt_bronze", out why), "start smithing: " + why);
        g.Tick(1000);
        Check(g.IsIdle && stopReason == "Out of materials", "stopped: " + stopReason);
        Check(g.State.Bank.Count("bar_bronze") >= Math.Min(copper, tin), "bars made");
        Check(g.State.Bank.Count("ore_tin") == 0 || g.State.Bank.Count("ore_copper") == 0, "used up one ore");
    }

    static void ProficiencySpeed()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        var a = (SkillAction)g.CurrentAction;
        double baseSecs = content.Node("woodcutting", "tree_normal").ActionSeconds;
        Check(Math.Abs(a.Duration - baseSecs) < 1e-9, "base time");
        g.State.Skill("woodcutting").ProficiencyXp["tree_normal"] = ProficiencyCurve.XpForLevel(50);
        Check(Math.Abs(a.Duration - baseSecs * 0.9) < 1e-9, "proficiency 50 = -10%");
        g.State.Skill("woodcutting").ProficiencyXp["tree_normal"] = ProficiencyCurve.XpForLevel(99);
        Check(Math.Abs(a.Duration - baseSecs * 0.8) < 1e-9, "proficiency 99 = -20%");

        Check(Proficiency.NextMilestone(0) == 25 && Proficiency.NextMilestone(25) == 50 && Proficiency.NextMilestone(98) == 99
              && Proficiency.NextMilestone(99) == 0, "next milestone");
        Check(Proficiency.Benefits(0, true) == "No bonus yet", "no bonus at 0: " + Proficiency.Benefits(0, true));
        Check(Proficiency.Benefits(35, false) == "−5% time · 3.4% extra", "benefits at 35: " + Proficiency.Benefits(35, false));
        Check(Proficiency.Benefits(54, true) == "−10% time · 0.5% keep", "benefits at 54: " + Proficiency.Benefits(54, true));
        var c = ContentDb.CreateDefault();
        foreach (var s in c.SkillList)
            foreach (var n in s.Nodes)
            {
                var tree = Proficiency.Tree(n);
                Check(tree.Count == 5 && tree[0].Level == 1 && tree[4].Level == 99, "tree steps for " + n.Id);
                bool keeps = tree[2].Lines.Exists(l => l.StartsWith("Keep materials"));
                Check(keeps == (n.Inputs.Count > 0), "keep-materials step only on recipes: " + n.Id);
                Check(tree[0].Lines.Exists(l => l.Contains("stealth on this mark per level")) == (n.Theft != null && !n.Theft.Unguarded), "theft line only on theft someone guards: " + n.Id);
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
        Check(g.State.Skill("woodcutting").Xp == content.Node("woodcutting", "tree_normal").Xp && fromClick, "7 clicks chop one log");
        Check(!NewGame().ActiveClick(), "click while idle does nothing");
    }

    static void CraftingUses()
    {
        // Every item that was sell-only before Crafting is now used by a recipe.
        foreach (var id in new[] { "log_normal", "log_oak", "log_willow", "log_maple", "log_yew", "log_ironwood", "log_elderwood", "log_hickory", "log_mahogany", "log_ebony", "feather", "bones", "bird_nest", "sapphire", "gold_ring" })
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
        Check(got.Count == content.Item("bird_nest").Contents.Count && got.Find(x => x.ItemId == "sapphire").Count == 2 && got.Exists(x => x.ItemId == "potato_seed"),
            "what came out (seeds too), one entry per item");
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
            Check(rock != null && rock.Outputs.Count == 1 && rock.Outputs[0].ItemId == g.Id && rock.Outputs[0].Chance == 1, g.Id + ": its own rock, a gem every swing");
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

    /// <summary>Cooking's meals (and fish turned into dishes) sell for at least 2.5x what goes into them, so
    /// cooking crops and fish into a meal always earns more than selling them raw. LEMROV_MEAL_PRICES=1 prints each.</summary>
    /// <summary>Husbandry's wool spins into thread on Crafting's Thread recipe, two from each.</summary>
    static void WoolSpinsThread()
    {
        var g = NewGame();
        g.State.Bank.Add("wool", 5);
        Check(g.SetMaterial("crafting", "craft_thread", "wool"), "pick wool for thread");
        string why;
        Check(g.StartSkill("crafting", "craft_thread", out why), "spin wool: " + why);
        g.Tick(content.Node("crafting", "craft_thread").ActionSeconds * 1.01);
        Check(g.State.Bank.Count("wool") == 4 && g.State.Bank.Count("thread") >= 2, "one wool, two thread: " + g.State.Bank.Count("wool") + " / " + g.State.Bank.Count("thread"));
    }

    static void CookingMealsProfit()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_MEAL_PRICES") == "1";
        foreach (var n in content.Skill("cooking").Nodes)
        {
            if (n.Group != "Meals") continue;
            long inputs = 0;
            foreach (var i in n.Inputs) inputs += i.Count * content.Item(i.ItemId).SellValue;
            long output = n.Outputs[0].Min * content.Item(n.Outputs[0].ItemId).SellValue;
            if (print) Console.WriteLine(string.Format("  {0,-22} in {1,5}  out {2,5}  x{3:0.00}", n.Id, inputs, output, (double)output / inputs));
            Check(output >= inputs * 2.5, n.Id + ": sells for at least 2.5x what it takes (" + output + " vs " + inputs + ")");
        }
    }

    static void XpRateToLevel()
    {
        var g = NewGame();
        string why;
        Check(g.XpRates.PerHour("woodcutting") == 0 && g.XpRates.SecondsToLevel(g.State.Skill("woodcutting")) < 0, "no rate before any XP");
        // Proficiency 30: the next speed step (50) stays out of reach while it chops, so its speed doesn't change.
        g.State.Skill("woodcutting").ProficiencyXp["tree_normal"] = ProficiencyCurve.XpForLevel(30);
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        for (int i = 0; i < 2400; i++) g.Tick(0.1);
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

        // Tiers: basic glyphs from bark; every other glyph binds two lower glyphs with 1 Silverbark, 2 of each for 10.
        var basics = new HashSet<string> { "glyph_air", "glyph_water", "glyph_earth", "glyph_fire" };
        var combos = new HashSet<string> { "glyph_dust", "glyph_mud", "glyph_storm", "glyph_smoke", "glyph_steam", "glyph_magma" };
        var made = new HashSet<string>();
        foreach (var n in content.Skill("inscription").Nodes)
        {
            string outId = n.Outputs[0].ItemId;
            if (n.Group == "Staves" || n.Group == "Parchment") continue; // staves: StyleWeapons; parchment: CartographyLinks
            if (basics.Contains(outId))
                Check(n.Materials.Count == ContentDb.Barks.Length && n.Inputs.Count == 1 && n.Inputs[0].ItemId == "bark_birch"
                    && n.Outputs[0].Min == 5 && n.Makes(n.Materials[0]) == 5 && n.Makes(n.Materials[1]) == 10, n.Id + " takes any bark: 5 glyphs from birch, 10 from inscription bark");
            else
            {
                var lower = combos.Contains(outId) ? basics : combos;
                Check(n.Materials.Count == 0 && n.Inputs.Count == 3 && n.Inputs[0].ItemId == "bark_silver" && n.Outputs[0].Min == 10
                    && lower.Contains(n.Inputs[1].ItemId) && lower.Contains(n.Inputs[2].ItemId) && n.Inputs[1].ItemId != n.Inputs[2].ItemId
                    && made.Contains(n.Inputs[1].ItemId) && made.Contains(n.Inputs[2].ItemId), n.Id + " binds two lower glyphs, unlocked before it");
            }
            made.Add(outId);
        }
        Check(made.Count == 12 && made.IsSupersetOf(combos) && made.Contains("glyph_void") && made.Contains("glyph_soul"), "4 basic, 6 combination, 2 top glyphs");

        // Inscription bark makes 10 Fire Glyphs per action, birch 5; the pick is saved.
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
        Check(g.State.Bank.Count("glyph_fire") == 20 && g.State.Bank.Count("bark_inscription") == 0 && g.State.Bank.Count("bark_birch") == 1, "10 glyphs per inscription bark");
        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        string pick;
        Check(saved.NodeMaterials.TryGetValue("inscribe_fire", out pick) && pick == "bark_inscription", "the pick is saved");
        g.Tick(fire.ActionSeconds + 0.01);
        Check(g.IsIdle, "stops when the picked bark runs out (birch is left)");
        var t = new DailyTask { Kind = DailyKind.Make, SkillId = "inscription", TargetId = "glyph_fire", Amount = 100 };
        Check(Dailies.MissingMaterials(g, t) == "Inscription Bark", "daily hint names the picked bark: " + Dailies.MissingMaterials(g, t));
        Check(g.SetMaterial("inscription", "inscribe_fire", "bark_birch") && !g.State.NodeMaterials.ContainsKey("inscribe_fire"), "the default needs no save entry");

        // Steam: 1 silverbark + 2 water + 2 fire make 10 steam.
        g.State.Bank.Add("bark_silver", 1); g.State.Bank.Add("glyph_water", 2);
        long fires = g.State.Bank.Count("glyph_fire");
        Check(g.StartSkill("inscription", "inscribe_steam", out why), "bind steam: " + why);
        var steam = content.Node("inscription", "inscribe_steam");
        g.Tick(steam.ActionSeconds + 0.01);
        Check(g.State.Bank.Count("glyph_steam") == 10 && g.State.Bank.Count("glyph_fire") == fires - 2 && g.State.Bank.Count("glyph_water") == 0
            && g.State.Bank.Count("bark_silver") == 0 && g.IsIdle, "10 steam from silverbark, water and fire");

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
        Check(v8.CurrentAction == null && Math.Abs(v8.Skill("inscription").ProficiencyXp["inscribe_storm"] - 75 * (GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond)) < 1e-6, "frost action dropped, proficiency added to storm");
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
            Check(plants[i].LevelRequired >= plants[i - 1].LevelRequired && plants[i].Xp / plants[i].ActionSeconds > plants[i - 1].Xp / plants[i - 1].ActionSeconds,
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
        g.State.Skill("foraging").ProficiencyXp["flax_patch"] = ProficiencyCurve.XpForLevel(GameRules.ForageCleanProficiency); // clean picks only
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

    static void SiftWeeds()
    {
        var sift = content.Node("farming", "sift_weeds");
        Check(sift != null && sift.SiftsSeeds && sift.Group == "Farm chores" && sift.LevelRequired == 3 && sift.Inputs.Count == 1
            && sift.Inputs[0].ItemId == "weeds" && sift.Inputs[0].Count == 5, "Sift Weeds: a Farm chores card, 5 Weeds a sift");
        var crops = Sifting.Crops(content);
        Check(crops.Count > 5 && !crops.Exists(n => n.Perennial) && crops[0].Id == "potato_patch", "every crop but trees, lowest first");
        Check(sift.Outputs.Count == crops.Count, "its outputs list every seed (sources, completion log)");
        Check(Completion.Sources(content, "sage_seed").Exists(s => s.Contains("Sift Weeds")) && !Completion.Sources(content, "apple_sapling").Exists(s => s.Contains("Sift Weeds")),
            "a source of seeds, never of saplings");

        // For you: only the crops you can plant now, 25% in all, higher crops rarer.
        var g = NewGame(7);
        g.State.Skill("farming").Xp = XpTable.XpForLevel(20);
        g.State.Ranks["farming"] = Ranks.Apprentice;
        var loot = Sifting.Loot(g);
        Check(loot.Count == 3 && loot[0].ItemId == "potato_seed" && loot[2].ItemId == "cabbage_seed", "level 20: potato, onion, cabbage");
        double total = 0;
        foreach (var d in loot) total += d.Chance;
        Check(Math.Abs(total - GameRules.SiftSeedChance) < 1e-9, "25% in all: " + total);
        Check(loot[0].Chance > loot[1].Chance && loot[1].Chance > loot[2].Chance, "higher crops are rarer");
        g.State.Skill("farming").Xp = XpTable.XpForLevel(44);
        Check(!Sifting.Loot(g).Exists(d => d.ItemId == "mint_seed"), "herbs need the Farmer rank");
        g.State.Ranks["farming"] = 1;
        Check(Sifting.Loot(g).Exists(d => d.ItemId == "sage_seed") && !Sifting.Loot(g).Exists(d => d.ItemId == "thyme_seed"), "Farmer at 44: up to sage");

        // In play: 5 weeds a sift; over many sifts about a quarter give a seed, only open ones.
        var h = NewGame(11);
        h.State.Skill("farming").Xp = XpTable.XpForLevel(20);
        h.State.Ranks["farming"] = Ranks.Apprentice;
        h.State.Bank.Add("weeds", 5 * 4000);
        string why;
        Check(h.StartSkill("farming", sift.Id, out why), "start sifting: " + why);
        int sifts = 0;
        double xp20 = XpTable.XpForLevel(20);
        for (int i = 0; i < 4000 && h.CurrentAction != null; i++)
        {
            h.State.Skill("farming").Xp = xp20; // stay at 20, so the list doesn't grow while we count
            h.Tick(h.ActionSeconds(sift));
            sifts++;
        }
        long seeds = h.State.Bank.Count("potato_seed") + h.State.Bank.Count("onion_seed") + h.State.Bank.Count("cabbage_seed");
        double perSift = seeds / (double)h.State.Stats.Get(Stat.NodeActions(sift.Id));
        Check(Math.Abs(perSift - GameRules.SiftSeedChance) < 0.03, "about a seed per four sifts: " + perSift.ToString("0.000"));
        Check(h.State.Bank.Count("wheat_seed") == 0 && h.State.Bank.Count("mint_seed") == 0, "no seed for a crop you can't plant yet");
        Check(h.State.Stats.Get(Stat.SkillXp("farming")) > 0, "XP for sifting");

        // Wiki: a seed's page gives your chance now, not the share once every crop is open.
        var w = new Wiki(content);
        Func<string, string> siftLine = id =>
        {
            foreach (var sec in w.Page(w.Find(WikiKind.Item, id), g).Sections)
                if (sec.Title == "Where to get it")
                    foreach (var l in sec.Lines) if (l.Label.Contains("Sift Weeds")) return l.Value;
            return null;
        };
        string potato = siftLine("potato_seed");
        Check(potato != null && potato.Contains("for you") && potato.Contains(Format.Percent(Sifting.Loot(g).Find(d => d.ItemId == "potato_seed").Chance)), "potato seed: your chance: " + potato);
        string thyme = siftLine("thyme_seed");
        Check(thyme != null && thyme.Contains("once you can plant"), "thyme seed: not yet open: " + thyme);
    }

    static void SmokeRing()
    {
        var patch = content.Node("farming", Burning.PatchId);
        Check(patch != null && patch.Plot && patch.PlotTier == 0 && patch.LevelRequired == 1 && patch.Seed == Burning.ItemId
            && patch.ActionSeconds == GameRules.CharcoalGrowSeconds, "Charcoal Patch: a level 1 vegetable bed planted with burnt food");
        Check(patch.Outputs.Count == 2 && patch.Outputs[0].ItemId == Burning.ItemId && patch.Outputs[0].Min == 1 && patch.Outputs[0].Max == 3
            && patch.Outputs[1].ItemId == Burning.RingId && Math.Abs(patch.Outputs[1].Chance - 1 / 30.0) < 1e-12, "gives 1-3 burnt food, 1 in 30 the Smoke Ring");
        Check(!Sifting.Crops(content).Contains(patch), "Sift Weeds never gives burnt food");
        var ring = content.Item(Burning.RingId);
        Check(ring != null && ring.Jewel != null && ring.Jewel.Kind == JewelKind.Burn && ring.Jewel.Value == GameRules.SmokeRingCut
            && ring.Equip.Slot == EquipSlot.Ring && Jewellery.Describe(content, ring.Jewel) == "-25% burn chance in Cooking", "Smoke Ring: Cooking jewellery in the ring slot");
        Check(Completion.Sources(content, Burning.RingId).Contains("Farming: Charcoal Patch"), "the log names its source");

        // Compost doesn't take: the plot is planted without it and the heap is kept.
        var g = NewGame(5);
        string why;
        g.DevGive(Burning.ItemId, 2);
        g.DevGive(Composting.ItemId, 2);
        Check(g.Plant(0, patch.Id, out why) && !g.PlotComposted(0) && g.State.Bank.Count(Composting.ItemId) == 2 && g.State.Bank.Count(Burning.ItemId) == 1,
            "planted with one burnt food, no compost: " + why);
        g.Tick(GameRules.CharcoalGrowSeconds + 1);
        Check(g.Harvest(0, out why) && g.State.Bank.Count(Burning.ItemId) >= 2, "harvest: burnt food back: " + why);

        // Worn in the Cooking set, every dish burns 25% less often; the burn roll uses it.
        var dish = content.Node("cooking", "cook_shrimp");
        g.State.Bank.Add("raw_shrimp", 50);
        Check(g.StartSkill("cooking", dish.Id, out why), "cook: " + why);
        double bare = Burning.Chance(content, g.State, dish);
        Check(bare == GameRules.BurnStartChance && Burning.Kept(content, g.State, dish) == 1, "no ring: 30%");
        g.State.Bank.Add(Burning.RingId, 1);
        Check(g.Equip(Burning.RingId, out why) && Gear.Worn(g.State, EquipSlot.Ring) == Burning.RingId, "wear it: " + why);
        Check(Math.Abs(Burning.Chance(content, g.State, dish) - bare * 0.75) < 1e-12, "ring: 22.5%");
        Check(Burning.Kept(content, g.State, content.Node("farming", "potato_patch")) == 1, "no help outside Cooking");
        // Cooking for real (first cook: level 1, proficiency 1): about 22.5% burn.
        int burnt = 0, cooks = 0;
        for (int i = 0; i < 3000; i++)
        {
            var h = NewGame(100 + i);
            h.State.Bank.Add("raw_shrimp", 1);
            h.State.Bank.Add(Burning.RingId, 1);
            h.StartSkill("cooking", dish.Id, out why);
            h.Equip(Burning.RingId, out why);
            h.ActionCompleted += info => { cooks++; if (info.Burnt) burnt++; };
            h.Tick(h.ActionSeconds(dish) + 0.01);
        }
        Check(cooks == 3000 && Math.Abs(burnt / (double)cooks - 0.225) < 0.03, "about 22.5% of first cooks burn with the ring: " + burnt + " / " + cooks);
    }

    static void FarmCompost()
    {
        var item = content.Item(Composting.ItemId);
        Check(item != null && item.Name == "Compost" && item.SellValue > 0, "Compost is an item");
        Check(Completion.Sources(content, Composting.ItemId).Exists(s => s.Contains("compost bin") && s.Contains("5 Weeds") && s.Contains("3 Burnt Food")), "the bin is its source");

        // The bin: whole batches only, instant, and counted.
        var g = NewGame(3);
        string why;
        g.State.Bank.Add("weeds", 12);
        g.State.Bank.Add(Burning.ItemId, 7);
        Check(g.CompostBatches("weeds") == 2 && g.CompostBatches(Burning.ItemId) == 2 && g.CompostAvailable() == 4, "2 from 12 weeds, 2 from 7 burnt food");
        Check(g.MakeCompost("weeds", 1) == 1 && g.State.Bank.Count("weeds") == 7 && g.State.Bank.Count(Composting.ItemId) == 1, "one batch: 5 weeds for 1 compost");
        Check(g.MakeCompost("weeds", 9) == 1 && g.State.Bank.Count("weeds") == 2, "asking for more than the bank holds makes what it can");
        Check(g.MakeCompost("potato", 1) == 0, "the bin only takes its junk");
        Check(g.CompostAll() == 2 && g.State.Bank.Count(Burning.ItemId) == 1 && g.State.Bank.Count(Composting.ItemId) == 4, "compost all");
        Check(g.State.Stats.Get(Stat.CompostMade) == 4 && Completion.HasItem(g.State, Composting.ItemId), "counted, and in the log");

        // Planting takes one compost while Auto-compost is on; the harvest gives 25% more (the fraction rolled).
        var potato = content.Node("farming", "potato_patch");
        g.DevGive("potato_seed", 3);
        Check(g.State.AutoCompost, "Auto-compost starts on");
        Check(g.Plant(0, potato.Id, out why) && g.PlotComposted(0) && g.State.Bank.Count(Composting.ItemId) == 3, "planted with compost: " + why);
        g.Tick(g.ActionSeconds(potato) + 1);
        bool composted = false;
        g.ActionCompleted += info => { if (info.Plot == 0) composted = info.Composted; };
        Check(g.Harvest(0, out why) && composted && !g.State.FarmPlots[0].Composted, "the harvest used it up: " + why);
        Check(g.State.Stats.Get(Stat.CompostUsed) == 1, "use counted");
        g.State.AutoCompost = false;
        Check(g.Plant(0, potato.Id, out why) && !g.PlotComposted(0) && g.State.Bank.Count(Composting.ItemId) == 3, "Auto-compost off: none used");
        Check(g.Uproot(0, out why) && !g.State.FarmPlots[0].Composted, "uprooted");

        // The bonus: the same rolls with and without compost, many times over.
        long plain = 0, rich = 0;
        for (int k = 0; k < 400; k++)
            for (int side = 0; side < 2; side++)
            {
                var h = NewGame(100 + k);
                h.DevGive("potato_seed", 1);
                if (side == 1) h.DevGive(Composting.ItemId, 1);
                h.Plant(0, potato.Id, out why);
                h.Tick(h.ActionSeconds(potato) + 1);
                long before = h.State.Bank.Count("potato");
                h.Harvest(0, out why);
                long got = h.State.Bank.Count("potato") - before;
                if (side == 0) plain += got; else rich += got;
            }
        double ratio = rich / (double)plain;
        Check(Math.Abs(ratio - (1 + GameRules.CompostBonus)) < 0.04, "about 25% more potatoes: x" + ratio.ToString("0.000"));
        Check(Composting.Boosted(3) == 4 && Composting.Boosted(5) == 6 && Composting.Boosted(4) == 5, "3-5 shows as 4-6");

        // Saved: the composted plot and the setting.
        var t = NewGame(5);
        t.DevGive("potato_seed", 1);
        t.DevGive(Composting.ItemId, 1);
        t.Plant(0, potato.Id, out why);
        t.State.AutoCompost = false;
        var back = Lemrov.Save.SaveSerializer.FromJson(Lemrov.Save.SaveSerializer.ToJson(t.State));
        Check(back.FarmPlots[0].Composted && !back.AutoCompost, "saved: the composted plot and the setting");
    }

    static void Butchering()
    {
        // Every plain Husbandry animal has a butcher recipe in Cooking; the rare variant is its second material (x2).
        foreach (var a in content.Skill("husbandry").Nodes)
            if (a.Animal && a.RareOf == null) Check(content.Node("cooking", "butcher_" + a.Id) != null, a.Id + " can be butchered");
        var hen = content.Node("cooking", "butcher_hen");
        Check(hen.Butchers == "hen" && hen.Group == "Butchery" && !hen.Burns, "butcher_hen: Butchery group, never burns");
        Check(hen.Inputs.Count == 1 && hen.Inputs[0].ItemId == "hen" && hen.Outputs[0].ItemId == "raw_chicken" && hen.Outputs[0].Min == 2,
            "a hen gives two raw chicken");
        Check(hen.Materials.Count == 2 && hen.Materials[1].ItemId == "golden_hen" && hen.Materials[1].Yield == 2, "the Golden Hen gives double");
        Check(content.Node("cooking", "butcher_cow").Outputs.Exists(d => d.ItemId == "hide_leather"), "a cow gives a hide too");
        Check(hen.Outputs.Exists(d => d.ItemId == "bones" && d.Min == 1) && content.Node("cooking", "butcher_cow").Outputs.Exists(d => d.ItemId == "bones" && d.Min == 3),
            "bones: one from a hen, three from a cow");
        var roast = content.Node("cooking", "cook_roast_chicken");
        Check(roast != null && roast.Burns && roast.Group == "Meat" && content.Item("roast_chicken").Heal > content.Item("shrimp").Heal,
            "roast chicken: a Meat dish that can burn and heals more than shrimp");

        // Double meat: 10% at the recipe's level, +0.5% a level, up to 30%.
        Check(Math.Abs(Butchery.DoubleChance(hen, 1) - 0.10) < 1e-9, "10% at its level");
        Check(Math.Abs(Butchery.DoubleChance(hen, 11) - 0.15) < 1e-9, "15% ten levels on");
        Check(Math.Abs(Butchery.DoubleChance(hen, 99) - 0.30) < 1e-9 && Butchery.MaxLevel(hen) == 41, "30% at most, from level 41");
        Check(Butchery.DoubleChance(content.Node("cooking", "cook_shrimp"), 99) == 0, "other recipes never double their meat");

        // In play: one hen used per action; a low roll doubles the meat; the Golden Hen gives double.
        var rng = new FixedRng();
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        g.State.Bank.Add("hen", 3);
        g.State.Bank.Add("golden_hen", 1);
        var seen = new List<ActionCompletedInfo>();
        g.ActionCompleted += seen.Add;
        string why;
        Check(g.StartSkill("cooking", hen.Id, out why), "start butchering: " + why);
        rng.Value = 0.9;
        g.Tick(g.ActionSeconds(hen) + 1e-6);
        var bank = g.State.Bank;
        Check(bank.Count("hen") == 2 && bank.Count("raw_chicken") == 2 && bank.Count("bones") == 1 && !seen[0].DoubleMeat && !seen[0].Burnt, "one hen, two raw chicken");
        rng.Value = 0.05;
        g.Tick(g.ActionSeconds(hen) + 1e-6);
        Check(bank.Count("hen") == 1 && bank.Count("raw_chicken") == 6 && seen[1].DoubleMeat, "double meat: four more");
        Check(g.SetMaterial("cooking", hen.Id, "golden_hen"), "pick the Golden Hen");
        rng.Value = 0.9;
        g.Tick(g.ActionSeconds(hen) + 1e-6);
        Check(bank.Count("golden_hen") == 0 && bank.Count("hen") == 1 && bank.Count("raw_chicken") == 10, "the Golden Hen gives four");
    }

    static void CookingBurns()
    {
        foreach (var n in content.Skill("cooking").Nodes)
            Check(n.Burns == (content.Item(n.Outputs[0].ItemId).Stature == 0 && n.Butchers == null), n.Id + ": dishes burn, teas and butchering don't");
        var burnt = content.Item(Burning.ItemId);
        Check(burnt != null && burnt.Name == "Burnt Food" && burnt.SellValue > 0 && burnt.Heal == 0 && burnt.Category == ItemCategory.Misc, "Burnt Food: junk that sells for a little");
        var burntFrom = Completion.Sources(content, Burning.ItemId);
        Check(burntFrom.Count == 2 && burntFrom.Exists(s => s == "Cooking: any dish (burnt)") && burntFrom.Exists(s => s == "Farming: Charcoal Patch"),
            "one line for every dish, not one per recipe, and the Charcoal Patch: " + string.Join(" | ", burntFrom.ToArray()));
        Check(content.God("morvaine").Offerings.Exists(o => o.ItemId == Burning.ItemId), "Morvaine takes it as an offering");

        // Chance: 30% at the recipe's level and proficiency 1; levels and proficiency both wear it down, adding up.
        var trout = content.Node("cooking", "cook_trout");
        int req = trout.LevelRequired;
        Check(Math.Abs(Burning.Chance(trout, req, 1) - GameRules.BurnStartChance) < 1e-9, "30% at its level");
        Check(Burning.Chance(trout, req + 10, 1) < Burning.Chance(trout, req + 5, 1), "falls with level");
        Check(Burning.Chance(trout, req + GameRules.BurnCleanLevels, 1) == 0, "gone " + GameRules.BurnCleanLevels + " levels later");
        Check(Burning.Chance(trout, req, GameRules.BurnCleanProficiency) == 0, "gone at proficiency " + GameRules.BurnCleanProficiency + " alone");
        Check(Math.Abs(Burning.Chance(trout, req + 10, 11) - GameRules.BurnStartChance * (1 - 10.0 / 25 - 10.0 / 50)) < 1e-9, "the two add up");
        Check(Burning.Chance(content.Node("cooking", "brew_mint_tea"), 1, 1) == 0, "teas never burn");
        Check(Burning.CleanLevel(trout, 1) == req + GameRules.BurnCleanLevels && Burning.CleanLevel(trout, 26) < req + GameRules.BurnCleanLevels, "clean level comes sooner with proficiency");
        var loot = Burning.Loot(trout, trout.Outputs, 0.3);
        Check(loot.Count == 2 && Math.Abs(loot[0].Chance - 0.7) < 1e-9 && loot[1].ItemId == Burning.ItemId && Math.Abs(loot[1].Chance - 0.3) < 1e-9, "loot shows the burn");

        // A burn: Burnt Food instead of the dish, inputs used, half XP, full proficiency, counted as junk.
        var shrimp = content.Node("cooking", "cook_shrimp");
        var rng = new FixedRng();
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng);
        g.State.Bank.Add("raw_shrimp", 5);
        var seen = new List<ActionCompletedInfo>();
        g.ActionCompleted += seen.Add;
        string why;
        Check(g.StartSkill("cooking", shrimp.Id, out why), "start: " + why);
        rng.Value = 0.1;
        g.Tick(g.ActionSeconds(shrimp) + 1e-6);
        rng.Value = 0.9;
        g.Tick(g.ActionSeconds(shrimp) + 1e-6);
        var bank = g.State.Bank;
        Check(seen.Count == 2 && seen[0].Burnt && seen[0].Junk && !seen[1].Burnt, "burnt, then cooked");
        Check(bank.Count(Burning.ItemId) == 1 && bank.Count("shrimp") >= 1 && bank.Count("raw_shrimp") == 3, "one burnt, one cooked, two raw used");
        Check(Math.Abs(g.State.Skill("cooking").Xp - shrimp.Xp * (1 + GameRules.BurnXpShare)) < 1e-9, "half XP on the burn");
        Check(Math.Abs(g.State.Skill("cooking").GetProficiencyXp(shrimp.Id) - 2 * shrimp.ProficiencyXpPerAction) < 1e-9, "full proficiency both times");
        Check(g.State.Stats.Get(Stat.SkillJunk("cooking")) == 1, "counted as junk");

        // Old saves that can't burn anything any more get one Burnt Food on load, once; others don't.
        var fresh = GameState.CreateNew("q", "T", T0);
        Check(!Burning.AllMastered(content, fresh), "a new cook can burn");
        new Game(content, fresh);
        Check(fresh.Bank.Count(Burning.ItemId) == 0, "no gift for a new cook");
        var old = GameState.CreateNew("r", "T", T0);
        old.Skill("cooking").Xp = XpTable.XpForLevel(99);
        foreach (var n in content.Skill("cooking").Nodes)
            if (n.Burns) old.Skill("cooking").ProficiencyXp[n.Id] = ProficiencyCurve.XpForLevel(GameRules.BurnCleanProficiency);
        Check(Burning.AllMastered(content, old), "level 99 with every dish at proficiency 51: nothing burns");
        new Game(content, old);
        new Game(content, old);
        Check(old.Bank.Count(Burning.ItemId) == 1 && Completion.HasItem(old, Burning.ItemId), "given one, once, and it counts");
    }

    static void ForagingJunk()
    {
        foreach (var n in content.Skill("foraging").Nodes)
            Check(n.Forage != null && n.Forage.JunkItemId == "weeds" && n.Forage.JunkChance > 0 && n.Forage.JunkChance < 1, n.Id + " can give junk");
        var weeds = content.Item("weeds");
        var flaxDrop = content.Node("foraging", "flax_patch").Outputs[0];
        Check(weeds != null && weeds.SellValue > 0 && weeds.SellValue < content.Item("flax").SellValue * (flaxDrop.Min + flaxDrop.Max) / 2.0, "weeds sell for less than a pick of flax");
        Check(Completion.Sources(content, "weeds").Count == content.Skill("foraging").Nodes.Count + 1, "every plant is a source of weeds (and Farming's weeding chore)");

        // Chance: full at proficiency 1, falling evenly, none from the clean proficiency on.
        var patch = content.Node("foraging", "flax_patch");
        var f = patch.Forage;
        int clean = GameRules.ForageCleanProficiency;
        Check(f.Junk(1) == f.JunkChance && f.Clean(1) == 1 - f.JunkChance, "base chance at proficiency 1");
        Check(f.Junk(20) < f.Junk(10), "shrinks with proficiency");
        Check(Math.Abs(f.Junk(25) - f.JunkChance * (1 - 24.0 / (clean - 1))) < 1e-9, "falls evenly");
        Check(f.Junk(clean) == 0 && f.Clean(99) == 1, "none from proficiency " + clean);
        Check(Proficiency.Tree(patch).Exists(st => st.Level == clean && st.Lines.Contains("No more junk: every pick succeeds")), "proficiency tree says so");

        // The loot list shows the success chance on the plant and names the junk with its chance.
        var loot1 = ForageDef.Loot(patch, 1);
        Check(loot1.Count == 2 && loot1[0].ItemId == "flax" && Math.Abs(loot1[0].Chance - (1 - f.JunkChance)) < 1e-9
            && loot1[1].ItemId == "weeds" && Math.Abs(loot1[1].Chance - f.JunkChance) < 1e-9, "proficiency 1: flax " + loot1[0].Chance + ", weeds " + loot1[1].Chance);
        var loot25 = ForageDef.Loot(patch, 25);
        Check(loot25[0].Chance > loot1[0].Chance && Math.Abs(loot25[0].Chance + loot25[1].Chance - 1) < 1e-9, "evolves with proficiency, adds up to 100%");
        var mastered = ForageDef.Loot(patch, clean);
        Check(mastered[0].Chance == 1 && mastered[1].Chance == 0, "mastered: flax 100%, weeds 0%");
        var hedge = ForageDef.Loot(content.Node("foraging", "nesting_hedge"), 1);
        Check(hedge.Count == 3 && Math.Abs(hedge[1].Chance - 0.01 * content.Node("foraging", "nesting_hedge").Forage.Clean(1)) < 1e-9, "extra drops scale with success too");
        Check(ForageDef.Loot(content.Node("woodcutting", "tree_normal"), 1).Count == content.Node("woodcutting", "tree_normal").Outputs.Count, "other nodes: outputs as they are");

        // Every pick gives something: junk below the chance, the plant above it. XP and proficiency every time.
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
        Check(bank.Count("flax") >= patch.Outputs[0].Min && bank.Count("flax") <= patch.Outputs[0].Max && bank.Count("weeds") == 1, "a pick of flax, one weeds: " + bank.Count("flax") + "/" + bank.Count("weeds"));
        Check(g.State.Skill("foraging").Xp == 2 * patch.Xp && g.State.Skill("foraging").GetProficiencyXp(patch.Id) == 2 * patch.ProficiencyXpPerAction, "XP and proficiency every pick");
        var stats = g.State.Stats;
        Check(stats.Get(Stat.SkillJunk("foraging")) == 1 && stats.Get(Stat.SkillFails("foraging")) == 0 && stats.Get(Stat.SkillActions("foraging")) == 2, "counted");

        // Mastered: the same low roll gives the plant.
        g.State.Skill("foraging").ProficiencyXp[patch.Id] = ProficiencyCurve.XpForLevel(clean);
        rng.Value = 0.0001;
        g.Tick(g.ActionSeconds(patch) + 1e-6);
        Check(bank.Count("flax") >= 2 && bank.Count("weeds") == 1, "mastered: no junk");

        // Over many picks at proficiency 1 the junk rate comes out near the chance, and no pick is empty.
        var h = NewGame(9);
        h.StartSkill("foraging", patch.Id, out why);
        int picks = 4000;
        for (int i = 0; i < picks; i++)
        {
            h.State.Skill("foraging").ProficiencyXp[patch.Id] = 0;
            h.Tick(h.ActionSeconds(patch));
        }
        long got = h.State.Bank.Count("weeds") + h.State.Bank.Count("flax");
        double junk = h.State.Bank.Count("weeds") / (double)picks;
        Check(Math.Abs(junk - f.JunkChance) < 0.03, "junk rate " + junk);
        Check(got >= picks, "every pick gave an item: " + got + " from " + picks);
        // The wiki shows the chances at your proficiency, junk named.
        var wiki = new Wiki(content);
        var page = wiki.Page(wiki.Find(WikiKind.Node, patch.Id), new Game(content, GameState.CreateNew("q", "T", T0)));
        var gives = page.Sections.Find(sec => sec.Title == "Gives");
        Check(page.Sections.Exists(sec => sec.Title == "Picking") && gives != null && gives.Lines.Exists(l => l.Label == "1 × Weeds")
            && gives.Lines.Exists(l => l.Label == Format.Qty(patch.Outputs[0]).Substring(1) + " × Flax" && l.Value == Format.Percent(1 - f.JunkChance)), "wiki: Gives lists flax at its success chance and the weeds");
    }

    /// <summary>The About window's bonus breakdown (SkillBonuses) adds up to what the game uses: a node with no
    /// proficiency of its own works at base time / (1 + SpeedTotal) and rolls ExtraTotal extra (KeepTotal keep).</summary>
    static void SkillBonusesMatchTheGame()
    {
        var g = NewGame();
        g.State.Upgrades["woodcutting_knowhow"] = 5;
        g.State.Upgrades["woodcutting_worker2"] = 1;
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(30);
        var node = content.Skill("woodcutting").Nodes[0];
        // Every other tree at proficiency 99: the skill's proficiency unlocks give extra resources skill-wide.
        foreach (var x in content.Skill("woodcutting").Nodes) if (x != node) g.AddProficiencyXp("woodcutting", x.Id, ProficiencyCurve.XpForLevel(99));
        g.InvalidateStats();
        var b = SkillBonuses.Of(g, "woodcutting");
        Check(b.Speed.Count >= 2 && b.SpeedTotal > 0, "know-how and a worker show as speed: " + b.SpeedTotal);
        Check(Math.Abs(g.ActionSeconds(node, false) - node.ActionSeconds / (1 + b.SpeedTotal)) < 1e-6,
            "speed: " + g.ActionSeconds(node, false) + " vs " + node.ActionSeconds / (1 + b.SpeedTotal));
        Check(Math.Abs(g.ExtraChance(node) - b.ExtraTotal) < 1e-9 && b.ExtraTotal > 0, "extra: " + g.ExtraChance(node) + " vs " + b.ExtraTotal);

        g.State.Upgrades["smithing_thrift"] = 3;
        g.InvalidateStats();
        var recipe = content.Skill("smithing").Nodes[0];
        var k = SkillBonuses.Of(g, "smithing");
        Check(Math.Abs(g.KeepChance(recipe) - k.KeepTotal) < 1e-9 && k.KeepTotal > 0, "keep: " + g.KeepChance(recipe) + " vs " + k.KeepTotal);
        Check(Math.Abs(g.ExtraChance(recipe) - k.ExtraTotal) < 1e-9, "recipe extra: " + g.ExtraChance(recipe) + " vs " + k.ExtraTotal);
    }
}

static partial class Tests
{
    static void ResumeLastAction()
    {
        var g = NewGame();
        string why;
        Check(!g.CanResume && !g.ResumeLast(out why), "nothing to resume at the start");
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        g.StopAction();
        Check(g.IsIdle && g.CanResume, "stopped: can resume");
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        g.StopAction();
        var loaded = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(loaded.LastAction != null && loaded.LastAction.MonsterId == "chicken", "the last action is saved");
        Check(g.ResumeLast(out why) && g.CurrentAction is CombatAction && ((CombatAction)g.CurrentAction).Monster.Id == "chicken", "resumes the last one: " + why);
        Check(!g.CanResume && !g.ResumeLast(out why), "not while busy");
    }
}
