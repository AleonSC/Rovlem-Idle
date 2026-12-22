using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>Count goals: items gained and items used stop the step; gains from outside the action don't count.</summary>
    /// <summary>A Used goal starts on the picked material, and counts the offering a pyre burns.</summary>
    static void UsedGoalsCount()
    {
        foreach (var sk in content.SkillList)
            foreach (var n in sk.Nodes)
            {
                if (n.Materials.Count < 2 || n.QuestId != null) continue;
                var m = NewGame();
                m.DevSetAllLevels(99);
                string pick = n.Materials[1].ItemId;
                m.SetMaterial(sk.Id, n.Id, pick);
                m.Enqueue(QueueEntry.Skill(sk.Id, n.Id, 60));
                m.SetQueuedGoal(0, QueueLimit.Used);
                Check(m.State.Queue[0].ItemId == pick, n.Id + ": the goal is the picked " + pick + ", not " + m.State.Queue[0].ItemId);
            }

        var g = NewGame();
        g.DevSetAllLevels(99);
        var god = content.GodList[0];
        g.State.Patron = god.Id;
        foreach (var it in content.ItemList) if (!it.Unique) g.State.Bank.Add(it.Id, 5000);
        NodeDef pyre = null;
        foreach (var n in content.Skill(Devotion.SkillId).Nodes) if (n.Pyre != null) { pyre = n; break; }
        g.Enqueue(QueueEntry.Skill(Devotion.SkillId, pyre.Id, 600));
        string offering = g.QueueInputs(g.State.Queue[0])[g.QueueInputs(g.State.Queue[0]).Count - 1].ItemId;
        g.SetQueuedGoal(0, QueueLimit.Used, offering);
        g.SetQueuedAmount(0, 20);
        long had = g.State.Bank.Count(offering);
        g.StartQueue();
        g.Tick(3600);
        Check(had - g.State.Bank.Count(offering) == 20 && g.State.QueueActive == null, "stops once 20 " + offering + " burnt: " + (had - g.State.Bank.Count(offering)));
    }

    static void QueueGoalCounts()
    {
        var g = NewGame();
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60));
        g.SetQueuedGoal(0, QueueLimit.Gained, "log_normal");
        Check(g.State.Queue[0].Limit == QueueLimit.Gained && g.State.Queue[0].Amount == 100, "gained goal starts at 100");
        g.SetQueuedAmount(0, 20);
        g.State.Bank.Add("ore_copper", 10);
        g.State.Bank.Add("ore_tin", 10);
        g.DevSetLevel("smithing", 10); // bronze smelts at 10
        g.Enqueue(QueueEntry.Skill("smithing", "smelt_bronze", 60));
        g.SetQueuedGoal(1, QueueLimit.Used);
        Check(g.State.Queue[1].ItemId == "ore_copper", "used goal starts on the first input");
        UsedGoalsCount();
        g.SetQueuedAmount(1, 3);
        Check(g.QueueAllMaterials(g.State.Queue[1]) == 10, "all mats: 10 copper ore");
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 60));
        g.StartQueue();
        g.GainItem("log_normal", 500); // not from the action: doesn't count
        Check(g.State.QueueActive.Done == 0, "gains outside the action don't count");
        long before = g.State.Bank.Count("log_normal");
        for (int i = 0; i < 600 && g.State.QueueActive != null && g.State.QueueActive.NodeId == "tree_normal"; i++) g.Tick(0.5);
        long got = g.State.Bank.Count("log_normal") - before;
        Check(got >= 20 && got < 20 + PerAction("log_normal") + 2, "stopped at 20 logs: " + got);
        Check(g.State.QueueActive != null && g.State.QueueActive.NodeId == "smelt_bronze", "moved on to smelting");
        for (int i = 0; i < 600 && g.State.QueueActive != null && g.State.QueueActive.NodeId == "smelt_bronze"; i++) g.Tick(0.5);
        Check(g.State.Bank.Count("ore_copper") == 7, "used exactly 3 copper ore: " + g.State.Bank.Count("ore_copper"));
        Check(g.State.QueueActive != null && g.State.QueueActive.NodeId == "rock_copper", "then mining");
    }

    /// <summary>Until found: counts drops, skips a one-of-a-kind piece you own, saves its item, estimates odds.</summary>
    static void QueueGoalFound()
    {
        var g = NewGame();
        g.State.QueueHoursBought = GameRules.QueueMaxHours - GameRules.QueueBaseHours;
        g.Enqueue(QueueEntry.Skill("thieving", "npc_farmer", 120));
        g.SetQueuedGoal(0, QueueLimit.Found);
        var e = g.State.Queue[0];
        Check(e.ItemId == "burlap_hood", "until found starts on the rarest drop: " + e.ItemId);
        Check(e.OnlyNew && e.Amount == 1, "stealth gear is one of a kind: only new");
        Check(e.GoalText(content) == "a new Burlap Hood found", "goal text: " + e.GoalText(content));
        double p = g.QueueFindChance(e);
        Check(p > 0 && p < 0.1, "a rare find per attempt: " + p);
        double mean = g.QueueStopSeconds(e);
        Check(Math.Abs(mean - g.QueueSecondsPerAction(e) / p) < 1e-6, "average wait: 1/p attempts");
        double t90 = g.QueueFindSeconds(e, 0.9);
        Check(Math.Abs(g.QueueFindOdds(e, t90) - 0.9) < 0.01 && t90 > mean, "90% takes longer than the average: " + t90);
        Check(g.QueueFindOdds(e, mean) > 0.6 && g.QueueFindOdds(e, mean) < 0.66, "one average wait: 1 - 1/e");
        Check(g.FitQueuedTime(0) && e.Minutes % 15 == 0 && e.Minutes * 60.0 >= t90, "fit time for 90%: " + e.Minutes);

        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.Queue[0].ItemId == "burlap_hood" && s.Queue[0].OnlyNew && s.Queue[0].Limit == QueueLimit.Found, "item goal saved");

        g.GainItem("burlap_hood", 1);
        var msgs = new List<string>();
        g.QueueMessage += m => msgs.Add(m);
        g.StartQueue();
        Check(g.State.QueueActive == null && msgs.Exists(m => m.Contains("already have Burlap Hood")), "own it: skipped");

        // A plain find counts every one, and the step ends once found.
        var h = NewGame(5);
        h.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60));
        h.SetQueuedGoal(0, QueueLimit.Found, "log_normal");
        h.SetQueuedAmount(0, 2);
        h.StartQueue();
        for (int i = 0; i < 200 && h.QueueRunning; i++) h.Tick(0.5);
        Check(!h.QueueRunning && h.State.Bank.Count("log_normal") >= 2 && h.State.Bank.Count("log_normal") <= 2 + PerAction("log_normal"), "found 2 logs, then done");

        // Any gear: matches equipment only.
        var any = QueueEntry.Combat("bandit", 60, QueueLimit.Found, 1);
        any.ItemId = QueueEntry.AnyGear;
        Check(any.Matches(content, "iron_sword") && !any.Matches(content, "bones"), "any gear matches swords, not bones");
        Check(g.QueueFindChance(any) > 0.05, "bandit gear chance: " + g.QueueFindChance(any));
        Check(g.QueueFindChance(QueueEntry.Combat("bandit", 15, QueueLimit.Found, 5)) == 0, "no item picked: no chance");
    }
}
