using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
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
        var helm = wiki.ItemTip("copper_helmet", g);
        string ht = TipText(helm);
        Check(helm.Subtitle == "Equipment · Head", "gear subtitle: " + helm.Subtitle);
        Check(HasStat(helm, "accuracy") && HasStat(helm, "defence") && !ht.Contains("Bonuses") && !ht.Contains("Worn on"), "gear bonuses: " + ht);
        Check(helm.Notice != null && helm.Notice.Label.StartsWith("Requires") && helm.Notice.Tone == Wiki.ToneGood, "gear requirement met");
        Check(!ht.Contains("Combat gear"), "no combat gear use: " + ht);
        var staff = wiki.ItemTip("staff_elderwood", g);
        Check(staff.Notice != null && staff.Notice.Tone == Wiki.ToneBad && !staff.Notice.Label.Contains("you are"), "gear requirement not met");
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
        // Nodes: role in the subtitle, proficiency chip, time / xp / proficiency xp boxes, level as the notice.
        var node = wiki.Tip(WikiKind.Node, "rock_copper", g);
        string n = TipText(node);
        Check(node.Subtitle == "Mining · gathering" && node.Summary != null && node.Summary == Descriptions.For("rock_copper"), "node card subtitle/summary: " + node.Subtitle);
        Check(HasChip(node, WikiIcons.Proficiency, "1") && HasStat(node, "per action") && HasStat(node, "xp") && HasStat(node, "proficiency xp"), "node chips and stats");
        Check(!HasStat(node, "xp / hour") && !n.Contains("xp/h"), "no xp per hour: " + n);
        Check(node.Notice != null && node.Notice.Label == "Requires Mining 1" && node.Notice.Tone == Wiki.ToneGood, "node requirement: " + (node.Notice != null ? node.Notice.Label : "none"));
        Check(n.Contains("Gives|" + Format.Qty(content.Node("mining", "rock_copper").Outputs[0]).Substring(1) + " × Copper Ore|") && !n.Contains("Selling it all") && !n.Contains("Level needed") && !n.Contains("Times done"), "simple node tip: " + n);
        var recipeTip = wiki.Tip(WikiKind.Node, "smelt_bronze", g);
        string recipe = TipText(recipeTip);
        Check(recipeTip.Subtitle == "Smithing · recipe" && recipeTip.Summary != null && recipeTip.Summary == content.Item(content.Node("smithing", "smelt_bronze").Outputs[0].ItemId).Description, "recipe subtitle, summary from its output");
        Check(recipe.Contains("Needs|1 × Copper Ore|") && recipe.Contains("Needs|1 × Tin Ore|"), "recipe needs: " + recipe);
        var locked = wiki.Tip(WikiKind.Node, "smith_iron_shield", g);
        Check(locked.Notice.Tone == Wiki.ToneBad && locked.Notice.Label.Contains("Smithing 26") && !locked.Notice.Label.Contains("you are"), "locked recipe: " + locked.Notice.Label);
        var thief = wiki.Tip(WikiKind.Node, "npc_guard", g);
        Check(thief.Subtitle.EndsWith("pickpocket") && HasStat(thief, "success") && HasStat(thief, "Stature if caught") && SectionLines(thief, "Loot") > 0, "theft tip: " + TipText(thief));
        // Monsters: kills chip, hitpoints / max hit / attack boxes, no time per kill.
        var monTip = wiki.Tip(WikiKind.Monster, "goblin", g);
        string mon = TipText(monTip);
        Check(monTip.Subtitle == "Monster" && monTip.Summary != null && monTip.Summary == content.Monster("goblin").Description, "monster card subtitle/summary");
        Check(HasChip(monTip, WikiIcons.Kills, "0") && FindStat(monTip, "hitpoints").Value == "70" && FindStat(monTip, "max hit on you").Value == "22" /* a tier behind: +60% */ && HasStat(monTip, "per attack"), "monster stats");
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
        // Skills: level / xp to next / trained boxes, whole lists.
        var skillTip = wiki.Tip(WikiKind.Skill, "mining", g);
        string sk = TipText(skillTip);
        Check(skillTip.Subtitle == "Gathering skill" && skillTip.Summary == null, "skill card subtitle/summary: " + skillTip.Subtitle);
        Check(FindStat(skillTip, "level").Value == "1" && HasStat(skillTip, "xp to next") && skillTip.Notice == null, "skill stats");
        Check(sk.Contains("Nodes|Copper Rock|") && !sk.Contains("Ranks") && SectionLines(skillTip, "Nodes") == content.Skill("mining").Nodes.FindAll(x => !x.Hidden).Count, "skill lists (not the hidden seams): " + sk);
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
        Check(d.Day == day0 && d.Tasks.Count == Dailies.TaskCount, "first day: 3 tasks");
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
        Check(paid == task.RewardCoins && g.State.Bank.Count(ItemIds.Coins) == before + paid, "claim pays the reward");
        Check(Dailies.Claim(g, 0) == 0, "claim only once");

        // All three claimed -> bonus.
        for (int i = 1; i < d.Tasks.Count; i++) { g.State.Stats.Add(d.Tasks[i].StatKey, d.Tasks[i].Amount); Dailies.Claim(g, i); }
        Check(Dailies.CanClaimBonus(g.State) && Dailies.ClaimBonus(g) > 0 && !Dailies.CanClaimBonus(g.State), "bonus once all are claimed");
        Check(g.State.Stats.Get(Stat.CoinsFromDailies) > 0, "coins from dailies counted");

        // Saves keep everything.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Daily.Day == day0 && back.Daily.Tasks.Count == 3 && back.Daily.Tasks[0].Claimed && back.Daily.BonusClaimed, "daily state saved");
        Check(back.Daily.Tasks[1].Describe(content) == d.Tasks[1].Describe(content), "task saved exactly");
        Check(back.Daily.BonusCoins == d.BonusCoins && d.BonusCoins == 2 * d.Tasks[0].RewardCoins, "bonus fixed at roll time and saved");

        // Next day: new tasks. Days in a row don't raise rewards (no login streak).
        now = T0.AddDays(1);
        g.CheckDailies();
        Check(d.Day == day0 + 1 && !d.BonusClaimed && d.Tasks.Count == 3 && !d.Tasks[0].Claimed, "next day: new tasks");
        g.State.Stats.Add(d.Tasks[0].StatKey, d.Tasks[0].Amount);
        Check(Dailies.Claim(g, 0) == Dailies.BaseReward(g) && Dailies.BonusFor(g) == 2 * Dailies.BaseReward(g), "day 2 pays the base reward and bonus");
        Check(Dailies.Nice(137) == 140 && Dailies.Nice(412) == 410 && Dailies.Nice(2380) == 2400 && Dailies.Nice(3) == 3, "friendly numbers");
    }

    /// <summary>Finished tasks you didn't claim are paid when the day ends, live and away; unfinished ones aren't.</summary>
    static void DailyPaidAtMidnight()
    {
        for (int finished = 0; finished <= Dailies.TaskCount; finished++)
            foreach (bool away in new[] { false, true })
            {
                var g = new Game(content, GameState.CreateNew("dailypay", "D", T0), new SystemRng(3));
                var now = T0;
                g.Now = () => now;
                g.CheckDailies();
                var d = g.State.Daily;
                long expect = 0;
                for (int i = 0; i < finished; i++) { g.State.Stats.Add(d.Tasks[i].StatKey, d.Tasks[i].Amount); expect += d.Tasks[i].RewardCoins; }
                g.CheckDailies();
                if (finished > 0) { expect -= d.Tasks[0].RewardCoins; Dailies.Claim(g, 0); } // claimed by hand: not paid twice
                if (finished == Dailies.TaskCount) expect += d.BonusCoins;
                long before = g.State.Coins, told = 0;
                string what = finished + " finished, " + (away ? "away" : "playing") + ": ";
                g.DailyRolled += paid => told += paid;
                now = T0.AddHours(20);
                if (away)
                {
                    var r = OfflineProgress.Apply(g, 20 * 3600);
                    Check(r.DailyCoins == expect, what + "in the report: " + r.DailyCoins);
                }
                else g.CheckDailies();
                Check(g.State.Coins - before == expect && told == expect, what + "paid " + (g.State.Coins - before) + ", expected " + expect);
                Check(d.Day == Dailies.DayOf(now) && !d.BonusClaimed && Dailies.Claimable(g.State) == 0, what + "then new tasks");
                g.CheckDailies();
                Check(g.State.Coins - before == expect, what + "paid once");
            }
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
        // Back three days, then forward again: same day, same tasks. Nothing to farm.
        now = T0.AddDays(2);
        int rolled = 0;
        g.DailyRolled += paid => rolled++;
        g.CheckDailies();
        Check(d.Day == day && d.Tasks[0].Claimed && d.Tasks[0].Describe(content) == first, "clock back: tasks stay");
        now = T0.AddDays(5);
        g.CheckDailies();
        Check(rolled == 0 && d.Tasks[0].Claimed, "forward again to the same day: no new tasks");
        now = T0.AddDays(6);
        g.CheckDailies();
        Check(rolled == 1 && d.Day == day + 1 && !d.Tasks[0].Claimed, "a real new day still rolls");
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
        Check(xph > 10000 && xph < 14000, "woodcutting xp/h about 12-13K: " + xph);
        Check(w[w.Count - 1].Xp[wc] == g.State.Skill("woodcutting").Xp, "window ends at the live value");
        // Offline time counts and the cap keeps a week.
        OfflineProgress.Apply(g, 3 * 3600);
        Check(h.Samples.Count == 6 + 18 && Math.Abs(h.Clock - 4 * 3600) < 1, "offline time sampled too: " + h.Samples.Count);
        Check(h.Offline.Count == 1 && Math.Abs(h.Offline[0].Start - 3600) < 1 && Math.Abs(h.Offline[0].End - 4 * 3600) < 1,
            "offline chunks merged into one span: " + h.Offline.Count);
        Check(Math.Abs(h.OfflineSeconds(0, h.Clock) - 3 * 3600) < 1 && h.OfflineSeconds(0, 3600) == 0, "offline seconds in a range");
        Check(h.Previous(3600) != null && h.Previous(3 * 3600) == null, "previous period only when history reaches back");
        var savedSpans = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).History.Offline;
        Check(savedSpans.Count == 1 && Math.Abs(savedSpans[0].End - h.Offline[0].End) < 1, "offline spans saved");
        for (int i = 0; i < 8 * 24 * 6 + 5; i++) g.Tick(600);
        Check(h.Samples.Count == History.MaxSamples, "keeps 7 days");
        Check(h.Offline.Count == 0, "old offline spans dropped");
        // Saved and loaded.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).History;
        Check(back.Samples.Count == h.Samples.Count && Math.Abs(back.Clock - h.Clock) < 1 && back.SkillIds.Count == h.SkillIds.Count, "history saved");
        var last = h.Samples[h.Samples.Count - 1];
        var lastBack = back.Samples[back.Samples.Count - 1];
        Check(Math.Abs(lastBack.Xp[wc] - last.Xp[wc]) < 1 && lastBack.Coins == last.Coins && lastBack.TotalLevel == last.TotalLevel, "sample values saved");
    }

    /// <summary>Samples are saved as what changed since the one before: nothing is lost, idle skills cost nothing, and
    /// saves from before (v27, every skill in every sample) read the same.</summary>
    static void HistoryPacked()
    {
        var g = new Game(content, GameState.CreateNew("h", "H", T0), new SystemRng(4));
        g.Now = () => T0;
        g.DevSetAllLevels(60);
        string why;
        for (int i = 0; i < 40; i++)
        {
            if (i == 0) g.StartSkill("woodcutting", "tree_normal", out why);
            if (i == 15) g.StopAction();
            if (i == 25) g.StartSkill("mining", "rock_copper", out why);
            g.Tick(600);
        }
        var h = g.State.History;
        var json = SaveSerializer.ToJson(g.State);
        Func<History, string> same = back =>
        {
            if (back.Samples.Count != h.Samples.Count) return "count " + back.Samples.Count;
            for (int n = 0; n < h.Samples.Count; n++)
                for (int i = 0; i < h.SkillIds.Count; i++)
                    if (Math.Abs(back.Samples[n].Xp[i] - h.Samples[n].Xp[i]) > 0.06) return "sample " + n + " " + h.SkillIds[i];
            return null;
        };
        Check(same(SaveSerializer.FromJson(json).History) == null, "every value back: " + same(SaveSerializer.FromJson(json).History));
        var d = Json.ParseObject(json);
        var rows = Json.GetArray(Json.GetObject(d, "history"), "samples");
        Check(((List<object>)rows[0]).Count == 4 + 2 * h.SkillIds.Count, "the first sample has every skill");
        Check(((List<object>)rows[5]).Count == 6 && ((List<object>)rows[20]).Count == 4, "then only the one trained, or none when idle");

        // The same save as v27 wrote it.
        rows.Clear();
        foreach (var smp in h.Samples)
        {
            var row = new List<object> { smp.T, smp.Coins, smp.Earned, (long)smp.TotalLevel };
            foreach (var x in smp.Xp) row.Add(Math.Round(x, 1));
            rows.Add(row);
        }
        d["version"] = 27L;
        var old = Json.Write(d);
        Check(same(SaveSerializer.FromJson(old).History) == null, "a v27 save reads the same: " + same(SaveSerializer.FromJson(old).History));
        Check(SaveSerializer.ToJson(SaveSerializer.FromJson(old)).Length < old.Length, "and is written smaller");
    }

    static void StatsCounting()
    {
        var g = NewGame();
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(content.Node("woodcutting", "tree_normal").ActionSeconds * 10); // 10 chops
        g.ActiveClick();
        var st = g.State.Stats;
        Check(st.Get(Stat.SkillActions("woodcutting")) == 10, "10 actions: " + st.Get(Stat.SkillActions("woodcutting")));
        Check(st.Get(Stat.NodeActions("tree_normal")) == 10, "node actions");
        Check(Math.Abs(st.Get(Stat.SkillSeconds("woodcutting")) - content.Node("woodcutting", "tree_normal").ActionSeconds * 10) < 1e-9, "10 chops' time trained");
        Check(st.Get(Stat.ItemGained("log_normal")) == g.State.Bank.Count("log_normal"), "logs gained = bank");
        Check(Math.Abs(st.Get(Stat.SkillXp("woodcutting")) - content.Node("woodcutting", "tree_normal").Xp * 10) < 1e-6, "xp stat");
        Check(st.Get(Stat.SkillClicks("woodcutting")) == 1, "click counted");
        g.SellItem("log_normal", 2);
        Check(st.Get(Stat.ItemSold("log_normal")) == 2 && st.Get(Stat.CoinsFromSales) == 2, "sales");

        var c = NewGame(7);
        c.State.Bank.Add("shrimp", 500); c.SetFood("shrimp"); // no HP regen
        c.StartCombat("chicken", out why);
        c.Tick(300);
        var cs = c.State.Stats;
        Check(cs.Get(Stat.Kills("chicken")) > 0 && cs.Get(Stat.Kills("chicken")) == cs.Get(Stat.ItemGained("bones")), "kills = bones");
        Check(cs.Get(Stat.Hits) + cs.Get(Stat.Misses) == cs.Get(Stat.SkillActions(SkillIds.Melee)), "every swing counted");
        Check(cs.Get(Stat.DamageDealt) > 0 && Math.Abs(cs.Get(Stat.CombatSeconds) - 300) < 1e-6, "damage + time");
    }

    static void RecordBookNumbers()
    {
        var g = NewGame();
        var s = g.State.Stats;
        Check(RecordBook.MostFought(content, g.State) == null, "no fights yet");
        s.Add(Stat.Kills("goblin"), 5);
        s.Add(Stat.Kills("chicken"), 5);
        var first = content.MonsterList.Find(m => m.Id == "goblin" || m.Id == "chicken");
        Check(RecordBook.MostFought(content, g.State) == first, "a tie: the first in the list");
        s.Add(Stat.Kills("troll"), 6);
        Check(RecordBook.MostFought(content, g.State).Id == "troll", "the most killed");

        var none = RecordBook.PaidFor(g.State);
        Check(none.Count == 6 && none[5].StatKey == null && none.TrueForAll(x => x.Coins == 0), "nothing paid yet: every kind at 0");
        s.Add(Stat.CoinsSpent, 1000);
        s.Add(Stat.DecorCoins, 300);
        s.Add(Stat.QueueHourCoins, 450);
        s.Add(Stat.TradeCoinsSpent, 70);
        s.Add(Stat.ReaperCoins, 5);
        var paid = RecordBook.PaidFor(g.State);
        Check(paid[0].StatKey == Stat.QueueHourCoins && paid[1].StatKey == Stat.DecorCoins, "most first");
        Check(paid[5].StatKey == null && paid[5].Coins == 325, "the rest, last: " + paid[5].Coins);
        double sum = 0;
        foreach (var p in paid) sum += p.Coins;
        Check(sum == 1075, "adds up to everything paid: " + sum);
        s.Add(Stat.OvertimeCoins, 5000); // more than the total ever counted (a save from before the total)
        Check(RecordBook.PaidFor(g.State)[5].Coins == 0, "the rest never goes below 0");

        var fresh = NewGame();
        s = fresh.State.Stats;
        s.Add(Stat.SkillSeconds("mining"), 60);
        s.Add(Stat.SkillSeconds("melee"), 90);
        s.Add(Stat.SkillSeconds(SkillIds.Hitpoints), 90);
        fresh.State.Skill("fishing").Xp = 10;
        var by = RecordBook.SkillsByTime(content, fresh.State);
        Check(by.Count == content.SkillList.Count && by[2].Id == "mining" && by[3].Id == "fishing", "time, then XP");
        var idle = by.GetRange(4, by.Count - 4).ConvertAll(x => content.SkillList.IndexOf(x));
        for (int i = 1; i < idle.Count; i++) Check(idle[i - 1] < idle[i], "the untrained keep their order");
        double own = 0;
        foreach (var sk in content.SkillList) own += RecordBook.OwnSeconds(fresh.State, sk.Id);
        Check(own == 150, "fighting time counts once: " + own);
    }

    /// <summary>The book page (palette.uss --book-paper) as Contrast wants it.</summary>
    static void SkillInks()
    {
        Func<string, int, float> ch = (hex, i) => Convert.ToInt32(hex.Substring(1 + i * 2, 2), 16) / 255f;
        const string paper = "#e6d2a6";
        foreach (var sk in content.SkillList)
        {
            double k = Contrast(ch(sk.Ink, 0), ch(sk.Ink, 1), ch(sk.Ink, 2), ch(paper, 0), ch(paper, 1), ch(paper, 2));
            Check(k >= 3, sk.Id + ": Ink " + sk.Ink + " is too pale on paper (" + k.ToString("0.00") + ":1, needs 3:1)");
        }
    }

    static void CompletionLog()
    {
        var g = NewGame();
        var c0 = Completion.Of(content, g.State);
        Check(c0.Items.Found == 0 && c0.Items.Total == content.ItemList.Count, "fresh profile: no items");
        Check(c0.Pets.Total == content.PetList.Count && c0.Monsters.Total == content.MonsterList.Count, "totals");
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(4); // one chop
        g.SellItem("log_normal", 100);
        var c1 = Completion.Of(content, g.State);
        Check(Completion.HasItem(g.State, "log_normal") && !g.State.Bank.Has("log_normal"), "found stays after selling");
        Check(c1.Items.Found == 2, "logs + coins found: " + c1.Items.Found);
        g.StartCombat("chicken", out why);
        g.Tick(120);
        Check(Completion.HasKilled(g.State, "chicken") && Completion.Of(content, g.State).Monsters.Found == 1, "chicken logged");
        Check(Completion.Sources(content, "ore_copper").Count == 6, "copper: mining (rock and Copper Hills Seam) + a voyage's mixed cargo + armoured dummy + goblin + guard");
        Check(Completion.Sources(content, "ore_copper", n => Cartography.Known(g.State, n)).Count == 5, "the hidden seam isn't named before it's found");
    }

    static void CompletionChapters()
    {
        // Every entry is in one chapter, and the chapters add up to the whole log, found and total.
        var g = NewGame();
        var c = Completion.Of(content, g.State);
        int items = 0, total = 0;
        for (int i = 0; i < LogChapters.Count; i++)
        {
            var ch = (LogChapter)i;
            Check(c.Chapter(ch).Total > 0 && c.Chapter(ch).Found == 0, ch + " has entries, none found on a fresh profile");
            total += c.Chapter(ch).Total;
            items += LogChapters.Items(content, ch).Count;
        }
        Check(total == c.Overall.Total && items == content.ItemList.Count, "chapters cover the log once: " + total + " / " + c.Overall.Total);
        foreach (var p in new[] { "ore_gold=Materials", "sapphire=Materials", "apple=Food", "nettle_draught=Food", "arrow_bronze=Weapons",
            "unstrung_bow_oak=Weapons", "outfit_woodcutting=Skilling", "lockpick_iron=Skilling", "glyph_air=Magic",
            "relic_sun_disc=Magic", "wish_orb_1=Magic", "totem_oak=Magic", "wooden_stool=Home", "coins=Curios", "ribbon_goblin=Curios", "hen=Curios" })
        {
            var kv = p.Split('=');
            Check(LogChapters.Of(content, content.Item(kv[0])).ToString() == kv[1], kv[0] + " is in " + kv[1] + ": " + LogChapters.Of(content, content.Item(kv[0])));
        }
        foreach (var it in LogChapters.Items(content, LogChapter.Weapons))
            Check(it.Equip == null || it.Equip.Slot == EquipSlot.Weapon || it.Equip.Slot == EquipSlot.Shield, it.Id + " is a weapon");

        g.GainItem("sapphire", 2);
        g.State.Stats.Add(Stat.Kills("goblin"), 3);
        g.DevSetPet(content.PetList[0].Id, true);
        c = Completion.Of(content, g.State);
        Check(c.Chapter(LogChapter.Materials).Found == 1 && c.Chapter(LogChapter.Monsters).Found == 1 && c.Chapter(LogChapter.Pets).Found == 1
            && c.Chapter(LogChapter.Food).Found == 0, "a find counts in its own chapter");
        Check(c.Chapter(LogChapter.Materials).Found + 2 == c.Overall.Found, "and in the total");
    }

    /// <summary>The completion log's page: where each entry comes from, and the numbers under its name.</summary>
    static void CompletionLogPages()
    {
        var g = NewGame();
        var w = new Wiki(content);
        foreach (var it in content.ItemList) Check(w.LogWays(WikiKind.Item, it.Id, g).Count > 0, it.Id + " says where to get it");
        foreach (var m in content.MonsterList) Check(w.LogWays(WikiKind.Monster, m.Id, g).Count > 0, m.Id + " says where to find it");
        foreach (var p in content.PetList) Check(w.LogWays(WikiKind.Pet, p.Id, g).Count > 0, p.Id + " says how to find it");

        var ways = w.LogWays(WikiKind.Item, "sapphire", g);
        var links = new HashSet<WikiEntry>();
        foreach (var x in ways) Check(x.Link == null || links.Add(x.Link), "each place once: " + x.Name);
        var rock = ways.Find(x => x.Name == "Sapphire Rock");
        Check(rock != null && rock.Note == "Mining Lv " + content.Node("mining", "rock_sapphire").LevelRequired && rock.Link.Kind == WikiKind.Node, "a rock: its name, skill and level");
        for (int i = 1; i < ways.Count; i++) Check(ways[i - 1].Level <= ways[i].Level, "easiest first: " + ways[i - 1].Name + ", " + ways[i].Name);
        var shop = w.LogWays(WikiKind.Item, "training_sword", g);
        Check(shop.Count == 1 && shop[0].Link != null && shop[0].Link.Id == "melee", "shop supplies link their skill");
        var fresh = new Game(content, GameState.CreateNew("p2", "Fresh", T0)); // NewGame opens every area
        var goblin = w.LogWays(WikiKind.Monster, "goblin", fresh);
        Check(goblin.Count == 2 && goblin[0].Note == "1 league from town" && goblin[1].Name.StartsWith("Defeat 20"), "a monster: its area, and what opens it");
        Check(w.LogWays(WikiKind.Monster, "goblin", g).Count == 1, "an open area needs nothing");

        g.GainItem("sapphire", 5);
        g.SellItem("sapphire", 2);
        var facts = w.LogFacts(WikiKind.Item, "sapphire", g);
        Check(facts.Count == 3 && facts[0].Value == "5" && facts[1].Value == "3" && facts[2].Value == content.Item("sapphire").SellValue + "g", "found 5, 3 in the bank, sells for");
        Check(w.LogFacts(WikiKind.Item, "coins", g).Count == 2, "coins have no price");
        g.State.Stats.Add(Stat.Kills("goblin"), 7);
        Check(w.LogFacts(WikiKind.Monster, "goblin", g)[0].Value == "7", "a monster's kills");
        var pet = content.PetForSkill("mining").Id;
        Check(w.LogFacts(WikiKind.Pet, pet, g).Count == 1, "a pet not found: only its bonus");
        g.DevSetPet(pet, true);
        Check(w.LogFacts(WikiKind.Pet, pet, g).Count == 3, "a pet found: when, and after how long");
    }

    static void PetTrainingBuys()
    {
        var g = NewGame();
        var pet = content.PetForSkill("mining");
        string why;
        Check(!g.TrainPet(pet.Id, out why) && why.Contains("Find"), "a missing pet can't be trained: " + why);
        g.DevSetPet(pet.Id, true);
        double before = g.PetXpMultiplier("mining");
        Check(Math.Abs(before - (1 + GameRules.PetXpBonus)) < 1e-9, "untrained: +3%");
        Check(!g.TrainPet(pet.Id, out why) && why.Contains("coins"), "needs coins: " + why);
        long total = 0;
        foreach (var c in GameRules.PetTrainingCosts) total += c;
        g.State.Bank.Add(ItemIds.Coins, total + 7);
        for (int i = 0; i < PetTraining.MaxLevel; i++) Check(g.TrainPet(pet.Id, out why), "level " + (i + 1) + ": " + why);
        Check(g.State.Coins == 7 && g.State.Stats.Get(Stat.PetTrainingCoins) == total, "paid every level");
        Check(g.PetTrainingLevel(pet.Id) == PetTraining.MaxLevel && !g.TrainPet(pet.Id, out why) && why == "Fully trained", "maxed: " + why);
        Check(Math.Abs(g.PetXpMultiplier("mining") - (1 + GameRules.PetXpBonus + PetTraining.MaxLevel * GameRules.PetTrainingXp)) < 1e-9, "trained: +6%");
        Check(Math.Abs(g.PetXpMultiplier("woodcutting") - 1) < 1e-9, "only its own skill");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Pets[pet.Id].Training == PetTraining.MaxLevel, "training saved");
    }

    static void PetsDrop()
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng());
        g.Now = () => T0;
        PetDef found = null;
        g.PetFound += p => found = p;
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(4); // one chop
        Check(found != null && found.Id == "pet_woodcutting", "woodcutting drops the woodcutting pet");
        var rec = g.State.Pets["pet_woodcutting"];
        Check(rec.FoundUtc == T0 && rec.SkillActions == 1 && Math.Abs(rec.SkillSeconds - 4) < 1e-9 && !rec.FoundOffline, "record");
        Check(g.State.Stats.Get(Stat.PetsFound) == 1, "pets stat");
        double xp = g.State.Skill("woodcutting").Xp;
        found = null;
        g.Tick(3);
        Check(found == null, "never drops twice");
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - xp - content.Node("woodcutting", "tree_normal").Xp * 1.03) < 1e-9, "+3% woodcutting xp after");
        Check(g.State.Pets.Count == 1, "only its own skill's pet");
    }

    static void PetRates()
    {
        Check(Math.Abs(PetChance.PerAction(3) - 3.0 / (30 * 3600)) < 1e-15, "3s action chance");
        Check(Math.Abs(1 / PetChance.PerAction(3) * 3 / 3600 - 30) < 1e-9, "30h average");
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); g.DevOpenAllAreas();
        string why;
        g.StartCombat("chicken", out why);
        g.Tick(3.1);
        Check(g.State.Pets.ContainsKey("pet_melee") && g.State.Pets.ContainsKey("pet_hitpoints"), "combat drops melee + hitpoints pets");
        Check(!g.State.Pets.ContainsKey("pet_strength"), "not other styles");
    }

    static void WikiSearch()
    {
        var w = new Wiki(content);
        int expected = content.ItemList.Count + content.SkillList.Count + content.MonsterList.Count + content.PetList.Count + content.UpgradeList.Count + content.QuestList.Count + 4; // 4 topics: Gathering, Processing, Combat, Proficiency
        foreach (var s in content.SkillList) expected += s.Nodes.Count;
        Check(w.Entries.Count == expected && w.Search("", 5000).Count == expected, "every thing has an entry");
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
        var nodes = w.Search("copper", 50, WikiKind.Node);
        Check(nodes.Count > 0 && nodes.TrueForAll(x => x.Kind == WikiKind.Node) && nodes[0].Id == "rock_copper", "kind filter: copper nodes only");
        Check(w.Search("", 5000, WikiKind.Pet).Count == content.PetList.Count && w.Count(WikiKind.Pet) == content.PetList.Count, "kind filter: every pet, counted");
    }

    static void WikiBookPages()
    {
        var w = new Wiki(content);
        var g = NewGame();
        // The flavour line stands in for a summary that only repeats the page; rules worth reading stay.
        var rock = w.Page(w.Find(WikiKind.Node, "rock_copper"), g);
        Check(rock.Flavour == Descriptions.For("rock_copper") && rock.Rules == null && rock.Summary != null, "plain node: flavour only");
        var guard = w.Page(w.Find(WikiKind.Node, "npc_guard"), g);
        Check(guard.Flavour != null && guard.Rules == guard.Summary, "thieving keeps its rules");
        Check(w.Page(w.Find(WikiKind.Skill, "mining"), g).Rules != null, "a skill page keeps its rules");
        Check(w.Page(w.Find(WikiKind.Pet, "pet_mining"), g).Rules == null, "a pet's flavour isn't printed twice");
        var helm = w.Page(w.Find(WikiKind.Item, "copper_helmet"), g);
        Check(helm.Rules != null, "gear keeps its rules");
        // Every entry says something, and the place behind its picture has a backdrop.
        foreach (var e in w.Entries)
        {
            var p = w.Page(e, g);
            Check(!string.IsNullOrEmpty(p.Flavour) || !string.IsNullOrEmpty(p.Rules), "text for " + e.Kind + " " + e.Id);
            string skill, area;
            w.Place(e, out skill, out area);
            Check(skill == null || File.Exists("Assets/Resources/Art/Backdrops/" + skill + ".png"), "backdrop of " + skill + " for " + e.Id);
            Check(area == null || File.Exists("Assets/Resources/Art/CombatBackdrops/" + area + ".png"), "backdrop of area " + area + " for " + e.Id);
        }
        string sk, ar;
        w.Place(w.Find(WikiKind.Node, "rock_copper"), out sk, out ar);
        Check(sk == "mining" && ar == null, "a rock is pictured in the mine");
        w.Place(w.Find(WikiKind.Monster, "goblin"), out sk, out ar);
        Check(sk == null && ar == content.AreaOf("goblin").Id, "a monster is pictured in its area");
    }

    static void WikiNewSources()
    {
        var w = new Wiki(content);
        var g = NewGame();
        Func<string, string> page = id => TipText(w.Page(w.Find(WikiKind.Item, id), g));
        // Compost: made in the bin from Weeds and Burnt Food, used on plots; both junk items list the bin.
        string compost = page(Composting.ItemId);
        Check(compost.Contains("Compost bin: 5 × Weeds") && compost.Contains("Farming: plots"), "compost: sources and use: " + compost);
        Check(page("weeds").Contains("Used for|Compost bin|5 make 1"), "weeds go in the bin");
        // Burnt Food: one Cooking row, not one per dish; it's an offering to Morvaine.
        string burnt = page(Burning.ItemId);
        Check(burnt.Contains("Cooking: any dish that burns") && !burnt.Contains("Cooking: Cook"), "burnt food: one cooking row: " + burnt);
        Check(burnt.Contains("Devotion: offering to Morvaine"), "burnt food: Morvaine's offering");
        // A dish's chance is after burning (under 100% at level 1).
        var shrimp = content.Node("cooking", "cook_shrimp");
        Check(page("shrimp").Contains(DropText(Burning.Loot(shrimp, shrimp.Outputs, Burning.Chance(g.State, shrimp))[0])), "dish chance after burning");
        // Sift Weeds: a crop you can't plant yet shows locked, not a chance.
        var crops = Sifting.Crops(content);
        var top = crops[crops.Count - 1];
        Check(!g.CropOpen(top) && page(top.Seed).Contains("once you can plant " + top.Name), "sift: locked seed");
        // Plot pages show the compost harvest.
        Check(TipText(w.Page(w.Find(WikiKind.Node, crops[0].Id), g)).Contains("With compost"), "plot: with compost");
    }

    // A "Where to get it" row for a node takes the player there, when they can get there (Wiki.CanVisit).
    static void WikiVisit()
    {
        var w = new Wiki(content);
        var g = NewGame();
        Func<Game, string, string, WikiLine> row = (game, item, label) =>
        {
            foreach (var s in w.Page(w.Find(WikiKind.Item, item), game).Sections)
                foreach (var l in s.Lines) if (l.Label == label) return l;
            return null;
        };
        var copper = row(g, "ore_copper", "Mining: Copper Rock");
        Check(copper != null && copper.Visit && copper.Link.SkillId == "mining" && copper.Link.Id == "rock_copper", "copper ore: go to the rock");
        var star = content.Node("mining", "rock_starsteel");
        Check(g.NodeLocked(star) && row(g, "ore_starsteel", "Mining: " + star.Name).Visit, "one you're too low for still shows on its page");
        var sift = row(g, Sifting.Crops(content)[0].Seed, "Farming: Sift Weeds");
        Check(sift == null || sift.Visit, "sifted seeds: go to Sift Weeds");

        // Construction is a locked door until the shack is found.
        NodeDef saw = null;
        foreach (var n in content.Skill(Home.SkillId).Nodes) if (saw == null && n.Repair == 0) saw = n;
        g.State.PoisExplored.Remove(Shack.PoiId); // NewGame has claimed it
        Check(!Wiki.CanVisit(g, saw), "not before Construction is learned");
        g.State.PoisExplored.Add(Shack.PoiId);
        Check(Wiki.CanVisit(g, saw), "then yes");
        // A hidden node only once it's found; a quest step's own node never (it shows only on its step).
        foreach (var n in content.HiddenNodes)
        {
            Check(!Wiki.CanVisit(g, n), n.Name + ": not found yet");
            g.State.MapCharted.Add(n.HiddenTile);
            Check(Wiki.CanVisit(g, n), n.Name + ": found");
        }
        foreach (var s in content.SkillList) foreach (var n in s.QuestNodes) Check(!Wiki.CanVisit(g, n), n.Id + ": a quest step");

        // With all that open every node source goes to its node, on the page of the skill that has it, and nothing else does.
        int go = 0;
        foreach (var it in content.ItemList)
            foreach (var s in w.Page(w.Find(WikiKind.Item, it.Id), g).Sections)
                foreach (var l in s.Lines)
                {
                    bool source = s.Title == "Where to get it" && l.Link != null && l.Link.Kind == WikiKind.Node;
                    Check(l.Visit == source, it.Id + ": " + s.Title + " / " + l.Label);
                    if (!l.Visit) continue;
                    go++;
                    Check(content.Skill(l.Link.SkillId).Nodes.Contains(content.Node(l.Link.SkillId, l.Link.Id)), it.Id + ": " + l.Label + " is on its skill's page");
                }
        Check(go > 100, "rows that go to a node: " + go);

        // The tutorial keeps skills, and nodes too high for now, out of sight: those rows open the wiki page as before.
        var t = NewGame();
        Tutorial.Begin(content, t.State);
        Check(!Wiki.CanVisit(t, star), "tutorial: too high, not shown");
        t.State.Tutorial.Revealed.Remove("mining");
        var rock = content.Node("mining", "rock_copper");
        Check(!Wiki.CanVisit(t, rock) && !row(t, "ore_copper", "Mining: Copper Rock").Visit, "tutorial: Mining not opened yet");
        t.State.Tutorial.Revealed.Add("mining");
        Check(Wiki.CanVisit(t, rock) && !Wiki.CanVisit(t, content.Node("mining", "rock_tin")), "tutorial: Mining shows only its copper");
        t.State.Tutorial.Done = true;
        Check(Wiki.CanVisit(t, content.Node("mining", "rock_tin")), "after it, everything");
    }

    static string DropText(Drop d)
    {
        var r = Rarity.Of(d);
        return Format.Qty(d) + (r == DropRarity.Always ? "  ·  always" : "  ·  " + Format.Percent(d.Chance) + " chance  ·  " + Rarity.Name(r));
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
        Check(p.Chips[2].Icon == WikiIcons.Xp && p.Chips[3].Icon == WikiIcons.Proficiency, "xp and proficiency xp chips");
        string text = TipText(p);
        foreach (var gone in new[] { "|Skill|", "Level needed", "Action time", "XP per action", "|Proficiency|", "Selling it all", "Proficiency 25", "you have" })
            Check(!text.Contains(gone), "node page drops " + gone);
        var speed = p.Sections[0].Lines[0];
        Check(speed.Label == "Current action time" && speed.Base == Format.Seconds(oak.ActionSeconds), "speed with its base");
        Check(p.Sections[0].Lines.Exists(l => l.Label == "Current extra resource chance" && l.Base == Format.Percent(Proficiency.ExtraChance(1)) && !l.Value.Contains("(")), "double output: percent only, with base");
        Check(text.Contains("Gives|" + Format.Qty(oak.Outputs[0]).Substring(1) + " × Oak Logs|100%"), "gives: amount, name and chance: " + text);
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
        Check(all.Contains("Sells for=" + content.Item("ore_copper").SellValue + "g"), "sell price");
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
        Check(g.State.Coins == coins + 50 + 250, "rewards paid: " + (g.State.Coins - coins));
        int n = got.Count;
        g.Tick(5);
        Check(got.Count == n, "never twice");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Achievements.ContainsKey("lvl_mining_25") && s.Achievements["lvl_mining_25"] == T0, "saved with date");
        foreach (var a in content.AchievementList) Check(a.Target > 0 && a.Value(g.State) >= 0, a.Id + " evaluates");
        // The owner's rewards (DECISIONS.md, 2026-12-27): small early on, so they don't drown what selling earns.
        Action<string, long> pays = (id, want) => Check(content.Achievement(id).RewardCoins == want, id + " pays " + content.Achievement(id).RewardCoins + ", want " + want);
        pays("lvl_mining_10", 50); pays("lvl_mining_25", 250); pays("lvl_mining_50", 2500); pays("lvl_mining_75", 15000); pays("lvl_mining_99", 100000);
        pays("act_mining_100", 25); pays("act_mining_1000", 250); pays("act_mining_10000", 2500);
        pays("total_50", 500); pays("total_100", 1000); pays("total_250", 5000); pays("total_500", 20000); pays("total_1000", 100000);
        pays("sales_1000", 10); pays("sales_100000", 1000); pays("sales_10000000", 100000);
        pays("spent_10000", 100); pays("spent_1000000", 10000);
    }

    static void AchievementsBoard()
    {
        // Every achievement hangs in exactly one place, on its category's tab.
        var seen = new Dictionary<string, int>();
        Action<AchievementDef, string> on = (a, tab) =>
        {
            int n;
            seen.TryGetValue(a.Id, out n);
            seen[a.Id] = n + 1;
            Check(a.Category == tab, a.Id + " is on the " + tab + " tab");
        };
        foreach (var tab in AchievementBoard.Categories)
        {
            var p = AchievementBoard.Page(content, tab);
            foreach (var l in p.Ladders) { foreach (var a in l.Steps) on(a, tab); foreach (var a in l.Counts) on(a, tab); }
            foreach (var a in p.Trophies) { on(a, tab); Check(content.Monster(a.MonsterId) != null, a.Id + ": a monster to mount"); }
            foreach (var a in p.Feats) on(a, tab);
        }
        foreach (var a in content.AchievementList) Check(seen.ContainsKey(a.Id) && seen[a.Id] == 1, a.Id + " hangs once on the achievements page");
        Check(AchievementBoard.Page(content, "Skills").Ladders.Count == content.SkillList.Count + 1, "a banner per skill, and total level");
        Check(AchievementBoard.Page(content, "Combat").Trophies.Count == content.MonsterList.Count, "a trophy per monster");

        // The rolled-up end hangs behind the step being worked on: the first one not unlocked, however far along it is.
        var g = NewGame();
        g.Now = () => T0;
        var mining = content.Achievement("lvl_mining_10").Ladder;
        Check(mining.Steps.Count == 5 && mining.Counts.Count == 3 && mining.Next(g.State) == 0 && mining.NextCount(g.State) == 0, "a new skill's banner is rolled up to its first step");
        foreach (var at in new[] { new[] { 9, 0 }, new[] { 10, 1 }, new[] { 11, 1 }, new[] { 24, 1 }, new[] { 25, 2 }, new[] { 38, 2 }, new[] { 49, 2 }, new[] { 98, 4 }, new[] { 99, 5 } })
        {
            g.State.Skill("mining").Xp = XpTable.XpForLevel(at[0]);
            g.CheckAchievements();
            int next = mining.Next(g.State);
            Check(next == at[1], "level " + at[0] + " works on step " + at[1] + ", not " + next);
            for (int i = 0; i < mining.Steps.Count; i++)
                Check(g.State.Achievements.ContainsKey(mining.Steps[i].Id) == i < next, "level " + at[0] + ": the banner shows what's unlocked, step " + i);
        }
        foreach (var l in content.AchievementLadders) Check(l.Next(NewGame().State) == 0, l.Id + ": starts rolled up");

        // Next up: closest first, never an unlocked one.
        var h = NewGame();
        h.State.Skill("sailing").Xp = XpTable.XpForLevel(24);
        h.State.Stats.Add(Stat.SkillActions("sailing"), 931);
        h.CheckAchievements();
        var up = AchievementBoard.NextUp(content, h.State, a => a.Value(h.State), 4);
        Check(up.Count == 4 && up[0].Id == "lvl_sailing_25" && up[1].Id == "total_50" && up[2].Id == "act_sailing_1000", "closest first: " + string.Join(",", up.ConvertAll(a => a.Id).ToArray()));
        Check(up.TrueForAll(a => !h.State.Achievements.ContainsKey(a.Id)), "only unfinished ones");
        Check(AchievementBoard.Left(up[0], 24) == "1 level" && AchievementBoard.Left(up[2], 931) == "69 actions", "what's left: " + AchievementBoard.Left(up[2], 931));
        Check(AchievementBoard.Amount(up[0], 24) == "24 / 25" && AchievementBoard.Amount(content.Achievement("items_50"), 31.7) == "31% / 50%", "how far along");
        Check(AchievementBoard.Left(content.Achievement("items_50"), 31.7) == "19%" && AchievementBoard.Left(content.Achievement("deaths_1"), 0) == "", "percent, and a yes or no");

        // Rows as even as they can be.
        Check(AchievementBoard.PerRow(24, 12) == 12 && AchievementBoard.PerRow(24, 16) == 12 && AchievementBoard.PerRow(24, 10) == 8 && AchievementBoard.PerRow(24, 5) == 5
            && AchievementBoard.PerRow(2, 12) == 2 && AchievementBoard.PerRow(0, 12) == 1 && AchievementBoard.PerRow(3, 0) == 1, "banners per row");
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

    /// <summary>The Hollow Star (Astral Rift): an endgame player charts, mines, inscribes and forges through it, beats the
    /// boss in the 90 tier, and Mining is quicker for good. Each choice pays its own reward.</summary>
    static void HollowStarQuest()
    {
        const string id = "the_hollow_star";
        var q = content.Quest(id);
        foreach (var choiceId in new[] { "seal", "claim" })
        {
            var g = NewGame(5);
            string why;
            Check(g.CanStartQuest(id) != null, "locked before the Astral Rift opens");
            g.DevOpenAllAreas();
            foreach (var r in q.Requires) if (r.Kind == RequirementKind.Skill) g.DevSetLevel(r.Id, r.Level);
            Check(g.CanStartQuest(id) != null && g.CanStartQuest(id).Contains("Combat"), "needs combat 90: " + g.CanStartQuest(id));
            foreach (var sk in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(sk, 90);
            Check(g.CanStartQuest(id) == null, "ready at the requirements: " + g.CanStartQuest(id));
            g.DevSetLevel("mining", 95);
            Check(g.StartSkill("mining", "rock_rift_vein", out why), "the Rift Vein opens by level alone: " + why);
            g.Tick(30);
            Check(g.State.Bank.Count("ore_astralite") > 0, "it gives astralite ore");

            Check(g.StartQuest(id) == null && g.QuestTalk(id) == null, "start and hear Seren out");
            IdleQuestNode(g, q); // chart the rift (Cartography)
            Check(Quests.KeyItems(g.State, q).Contains("Seren's Star Chart"), "the star chart");
            IdleQuestNode(g, q); // starstone (Mining)
            g.DevGive("glyph_soul", 300);
            IdleQuestNode(g, q); // the binding (Inscription): soul glyphs
            Check(g.State.Bank.Count("glyph_soul") == 0, "the binding uses two soul glyphs an action");
            g.DevGive("bar_astralite", 10);
            g.DevGive("bar_aurorite", 10);
            IdleQuestNode(g, q); // the anchor (Smithing)
            Check(g.State.Bank.Count("bar_astralite") == 0 && g.State.Bank.Count("bar_aurorite") == 0 && Quests.KeyItems(g.State, q).Contains("The Star Anchor"), "the anchor takes its bars");

            // The boss: a level 99 fighter in the 90 tier wins without dying.
            Check(Quests.Current(g.State, q).Kind == QuestStepKind.Boss, "boss step");
            foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) g.DevSetLevel(sk, 99);
            foreach (var piece in new[] { "sword", "helmet", "platebody", "platelegs", "gauntlets", "boots", "shield" }) g.DevGive("astralite_" + piece, 1);
            g.DevGive("starfeast", 1000);
            g.SetFood("starfeast");
            string bossWhy = g.StartQuestBoss(id);
            Check(bossWhy == null, "fight the Hollow Star: " + bossWhy);
            g.EquipBest(); // into the combat set the fight just put on (the smithing set was worn for the anchor)
            for (int i = 0; i < 720 && Quests.Current(g.State, q).Kind == QuestStepKind.Boss; i++)
            {
                if (g.IsIdle) g.StartQuestBoss(id);
                g.Tick(5);
            }
            Check(Quests.Current(g.State, q).Kind == QuestStepKind.Choice, "beat the Hollow Star within an hour");
            Check(g.State.Stats.Get(Stat.Deaths) == 0, "without dying in astralite");

            long coins = g.State.Coins;
            double smith = g.ActionSeconds(content.Node("smithing", "smelt_bronze")), mine = g.ActionSeconds(content.Node("mining", "rock_copper"));
            Check(g.QuestChoose(id, choiceId) == null && g.QuestTalk(id) == null && Quests.IsDone(g.State, id), choiceId + ": done");
            Check(g.State.Coins == coins + q.Reward.Coins, "coins paid");
            if (choiceId == "seal")
                Check(Math.Abs(g.ActionSeconds(content.Node("smithing", "smelt_bronze")) - smith / 1.05) < 1e-9 && g.State.Bank.Count("starward_aegis") == 0, "sealing: +5% Smithing speed, no shield");
            else
                Check(g.State.Bank.Count("starward_aegis") == 1 && g.CanEquip("starward_aegis") == null, "claiming: the Starward Aegis, wearable at 90+");
            Check(Math.Abs(g.ActionSeconds(content.Node("mining", "rock_copper")) - mine / 1.05) < 1e-9, "finished: +5% Mining speed for good");
        }
    }

    /// <summary>Beyond the Tear: Hale names it at the end of the tutorial; it shows locked until the Astral Rift opens,
    /// then a 90-tier fighter beats the Titan at the Threshold and meets the Reaper. Its lines quote the real stats.</summary>
    static void BeyondTheTearQuest()
    {
        const string id = "beyond_the_tear";
        var q = content.Quest(id);
        var g = NewGame(7);
        g.State.Areas.Remove("astral_rift");
        Check(g.CanStartQuest(id) != null && g.CanStartQuest(id).Contains("Astral Rift"), "locked until the Astral Rift opens: " + g.CanStartQuest(id));
        g.State.Areas.Add("astral_rift");
        Check(g.CanStartQuest(id) != null && g.CanStartQuest(id).Contains("Combat"), "and combat 90: " + g.CanStartQuest(id));
        var farewell = content.Tutorial.Steps[content.Tutorial.Steps.Count - 1];
        bool named = false;
        foreach (var l in farewell.Lines) if (l.Text.Contains("tear in the sky")) named = true;
        Check(named, "Hale points at the tear at the end of the tutorial");

        // Live stats in dialogue.
        string filled = Dialogue.Fill(content, g.State, "Combat level {combat}. I hit for {maxhit}.");
        Check(filled == "Combat level " + CombatStyle.Level(g.State) + ". I hit for " + CombatFormulas.PlayerMaxHit(content, g.State) + ".", "stats filled in: " + filled);
        Check(Dialogue.Fill(content, g.State, "No numbers here.") == "No numbers here.", "plain lines unchanged");

        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(sk, 99);
        Check(g.CanStartQuest(id) == null, "opens with the Astral Rift at combat 90: " + g.CanStartQuest(id));
        Check(g.StartQuest(id) == null && g.QuestTalk(id) == null, "start and stand under the tear");
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Boss, "boss step");
        foreach (var piece in new[] { "sword", "helmet", "platebody", "platelegs", "gauntlets", "boots", "shield" }) g.DevGive("astralite_" + piece, 1);
        g.DevGive("starfeast", 1000);
        g.SetFood("starfeast");
        string why = g.StartQuestBoss(id);
        Check(why == null, "fight the Titan: " + why);
        g.EquipBest();
        for (int i = 0; i < 720 && Quests.Current(g.State, q).Kind == QuestStepKind.Boss; i++)
        {
            if (g.IsIdle) g.StartQuestBoss(id);
            g.Tick(5);
        }
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Talk, "beat the Titan at the Threshold within an hour");
        Check(g.State.Stats.Get(Stat.Deaths) == 0, "without dying in astralite");
        long coins = g.State.Coins;
        Check(g.QuestTalk(id) == null && Quests.IsDone(g.State, id), "meet the Reaper: done");
        Check(g.State.Coins == coins + q.Reward.Coins, "coins paid");
    }

    static void HenThiefNewPlayer()
    {
        const string id = "hen_thief";
        var q = content.Quest(id);
        var g = NewGame(3);
        string why;
        Check(g.CanStartQuest(id) != null, "locked before Lemrov Outskirts: " + g.CanStartQuest(id));
        g.State.Areas.Add("town_outskirts");
        g.DevSetLevel("foraging", 5);
        Check(g.StartQuest(id) == null, "a new player can start it");
        Check(g.StartSkill("foraging", "henhouse", out why) == false && why.Contains("The Hen Thief"), "the henhouse waits for the quest: " + why);
        Check(g.QuestTalk(id) == null, "talk");
        double before = g.State.Stats.Get(Stat.SkillSeconds("foraging"));
        double foragingXp = g.State.Skill("foraging").Xp;
        long feathers = g.State.Bank.Count("feather");
        IdleQuestNode(g, q);
        Check(g.State.Stats.Get(Stat.SkillSeconds("foraging")) - before <= 10 * 60, "the feather trail takes minutes, not hours");
        Check(g.State.Skill("foraging").Xp > foragingXp, "quest node work gives its skill XP");
        Check(g.State.Bank.Count("feather") > feathers, "and a little loot (feathers)");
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

        // Node step: stops exactly at the count, gives skill XP but no proficiency, and ignores shop speed.
        g.DevGive("coins", 10000000);
        g.DevGive("bar_bronze", 100);
        Check(g.Buy("foraging_tool_bronze", out why), "buy a sickle: " + why);
        Check(g.ActionSeconds(wade) == wade.ActionSeconds, "quest nodes take their base time");
        double foragingXp = g.State.Skill("foraging").Xp;
        IdleQuestNode(g, q);
        Check(g.IsIdle && g.State.Stats.Get(Stat.NodeActions(wade.Id)) == q.Step("wade_reeds").Count, "stopped at exactly the count");
        Check(g.State.Skill("foraging").Xp > foragingXp && g.State.Skill("foraging").GetProficiencyXp(wade.Id) == 0, "skill XP, no proficiency");
        Check(Quests.KeyItems(g.State, q).Contains("Tobin's Lantern") && Quests.Journal(g.State, q).Count == 2, "key item and journal");
        Check(!g.StartSkill("foraging", wade.Id, out why), "a finished step's node closes");

        IdleQuestNode(g, q); // read glyphs: uses Silverbark
        Check(g.State.Bank.Count("bark_silver") == 300 - q.Step("read_glyphs").Count, "reading uses one Silverbark an action");
        long smoke = g.State.Bank.Count("glyph_smoke"); // reading's loot adds a few
        IdleQuestNode(g, q); // ward the lantern: sapphires and smoke glyphs
        Check(g.State.Bank.Count("sapphire") == 0 && g.State.Bank.Count("glyph_smoke") == smoke - 20, "warding uses its materials");
        IdleQuestNode(g, q); // slip past the Lightkeepers: thieving, can fail
        Check(g.State.Stats.Get(Stat.SkillFails("thieving")) > 0, "sneaking can get you caught");

        // Boss: fight once, then the fight ends.
        Check(Quests.Current(g.State, q).Kind == QuestStepKind.Boss, "boss step");
        g.DevSetAllLevels(99);
        Check(g.StartQuestBoss(Lantern) == null, "fight the boss on its step");
        // The boss's armour tier, put on once the fight wears the combat set (so the set keeps it).
        foreach (var p in new[] { "starsteel_helmet", "starsteel_platebody", "starsteel_platelegs", "starsteel_gauntlets", "starsteel_boots" }) g.State.Bank.Add(p, 1);
        g.EquipBest();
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

    static void MenuSounds()
    {
        foreach (var s in UiSounds.All)
        {
            Check(SfxExists(s), "Sfx/" + s + " (soundgen.py)");
            Check(UiSounds.Volume(s) > 0 && UiSounds.Volume(s) <= 1, s + " has a volume");
        }
        var p = new PressSound();
        Check(!p.Active && p.End() == null, "no press, no sound");
        p.Begin(UiSounds.Click);
        Check(p.Active && p.End() == UiSounds.Click && !p.Active, "a plain button clicks");
        p.Begin(null);
        Check(p.End() == null, "a press on nothing is silent");
        p.Begin(null);
        Check(!p.Offer(UiSounds.Unfold), "it waits for the rest of the press");
        Check(p.End() == UiSounds.Unfold, "a header isn't a button, but its fold sounds");
        p.Begin(UiSounds.Click);
        p.Offer(UiSounds.Close);
        p.Offer(UiSounds.Open);
        p.Offer(UiSounds.Close);
        Check(p.End() == UiSounds.Open, "a window that takes another's place: only the opening");
        p.Begin(UiSounds.Tab);
        p.Offer(UiSounds.Close);
        Check(p.Offer(UiSounds.Nav), "a menu that closes on the page it opens: the page, at once");
        Check(!p.Offer(UiSounds.Nav) && !p.Offer(UiSounds.Open) && p.End() == null, "and nothing after it");
        p.Begin(UiSounds.Click);
        p.Offer(UiSounds.On);
        Check(p.End() == UiSounds.On, "a switch replaces the click");
        p.Begin(UiSounds.Tab);
        Check(p.End() == UiSounds.Tab, "nothing is left over from the press before");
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

    static void PetRealTime()
    {
        var node = content.Node("woodcutting", "tree_normal");
        // A roll between the boosted and base chances: drops only if the base time is (wrongly) used.
        foreach (var boosted in new[] { false, true })
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 });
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

    static void ClickSkipsAtMostOneSecond()
    {
        Check(Math.Abs(GameRules.ClickPush(2) - 0.3) < 1e-12, "a 2s action: a click skips 15% (0.3s)");
        Check(GameRules.ClickPush(120) == GameRules.ActiveClickMaxSeconds, "a 2-minute action: a click skips only 1s");
        // In play: the slowest tree moves at most 1s a click.
        var g = NewGame();
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(99);
        NodeDef slow = null;
        foreach (var n in g.Content.Skill("woodcutting").Nodes) if (slow == null || n.ActionSeconds > slow.ActionSeconds) slow = n;
        string why;
        Check(g.StartSkill("woodcutting", slow.Id, out why), "start: " + why);
        double secs = g.ActionSeconds(slow);
        g.ActiveClick();
        Check(Math.Abs(g.CurrentAction.Progress01 * secs - Math.Min(1, secs * GameRules.ActiveClickFraction)) < 1e-6, "a click on a long action skips at most 1s");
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
                Check(g.KeepChance(n) == 0 && g.ExtraChance(n) == 0, n.Id + ": no shop keep/double chance");
                Check(n.Outputs.Count > 0 && n.Xp > 0, n.Id + ": quest nodes give a little loot and their skill's XP");
            }
        }
        Check(checkedNodes > 0, "there are quest nodes");
        Check(g.KeepChance(content.Node("smithing", "smelt_iron")) > 0, "ordinary recipes still get Thrift");
    }
}

static partial class Tests
{
    /// <summary>Completion.Of is memoized on the state: it must follow every change it reads at once.</summary>
    static void CompletionMemoFollowsChanges()
    {
        var g = NewGame();
        var s = g.State;
        var c0 = Completion.Of(content, s);
        Check(ReferenceEquals(c0, Completion.Of(content, s)), "asked again with nothing new: the same answer, not worked out again");

        int keys = s.Stats.KeysVersion;
        s.Stats.Add(Stat.CombatSeconds, 5);
        s.Stats.Add(Stat.CombatSeconds, 5);
        Check(s.Stats.KeysVersion == keys + 1, "a counter turning positive moves KeysVersion once, adding more doesn't");
        Check(ReferenceEquals(c0, Completion.Of(content, s)) || Completion.Of(content, s).Items.Found == c0.Items.Found, "unrelated stats change nothing");

        g.GainItem("log_normal", 3);
        var c1 = Completion.Of(content, s);
        Check(c1.Items.Found == c0.Items.Found + 1, "an item obtained shows at once");
        g.GainItem("log_normal", 3);
        Check(ReferenceEquals(c1, Completion.Of(content, s)), "more of an item already found: nothing to work out");

        s.Stats.Add(Stat.Kills("chicken"), 1);
        var c2 = Completion.Of(content, s);
        Check(c2.Monsters.Found == c1.Monsters.Found + 1, "a kill shows at once");

        s.Pets[content.PetList[0].Id] = new PetRecord();
        var c3 = Completion.Of(content, s);
        Check(c3.Pets.Found == c2.Pets.Found + 1, "a pet shows at once");

        QuestDef quest = null;
        QuestChoice giver = null, other = null;
        foreach (var q in content.QuestList)
            foreach (var st in q.Steps)
                foreach (var ch in st.Choices)
                    if (quest == null && ch.Reward.Items.Count > 0)
                    {
                        quest = q; giver = ch;
                        foreach (var o in st.Choices) if (o != ch && o.Reward.Items.Count == 0) other = o;
                    }
        Check(quest != null && other != null, "a quest answer gives an item and another doesn't");
        s.Quests[quest.Id] = new QuestProgress { Choice = other.Id };
        var c4 = Completion.Of(content, s);
        Check(c4.Items.Total == c3.Items.Total - giver.Reward.Items.Count, "picking the other answer leaves its items out at once");
        s.Quests[quest.Id].Choice = giver.Id; // changed in place
        Check(Completion.Of(content, s).Items.Total == c3.Items.Total, "and an answer changed in place puts them back");

        // A fresh state has its own memo.
        var h = NewGame();
        Check(Completion.Of(content, h.State).Items.Found == 0, "another profile's log is its own");
    }
}
