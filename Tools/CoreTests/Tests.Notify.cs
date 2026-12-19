using System;
using System.Collections.Generic;
using System.Diagnostics;
using Lemrov;
using Lemrov.Save;

static partial class Tests
{
    static PlannedNotice Notice(List<PlannedNotice> list, NotifyKind k)
    {
        foreach (var n in list) if (n.Kind == k) return n;
        return null;
    }

    static void NotifyPrefsSaved()
    {
        var g = NewGame();
        Check(!g.State.Notify.Asked && !g.State.Notify.Any, "a new profile hasn't been asked and wants nothing");
        Check(NotifyPlanner.Plan(content, g.State, T0).Count == 0, "nothing planned before the question is answered");
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State).Replace("\"notify\"", "\"_gone\""));
        Check(!old.Notify.Asked, "a save from before notifications will be asked");

        g.State.Notify.Answer(true);
        g.State.Notify.Set(NotifyKind.Death, false);
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Notify;
        Check(back.Asked && back.On(NotifyKind.QueueDone) && back.On(NotifyKind.OfflineCap) && back.On(NotifyKind.CropsRipe)
            && !back.On(NotifyKind.Death), "choices survive a save");

        g.State.Notify.Answer(false);
        back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Notify;
        Check(back.Asked && !back.Any, "no: asked, and every kind off");
        Check(NotifyPlanner.Plan(content, g.State, T0).Count == 0, "opted out: nothing planned");
    }

    static void NotifyPlans()
    {
        // Idle: only the offline limit, after the cap plus any time owed for a clock change.
        var g = NewGame();
        g.State.Notify.Answer(true);
        g.SyncState();
        var plan = NotifyPlanner.Plan(content, g.State, T0);
        Check(plan.Count == 1 && plan[0].Kind == NotifyKind.OfflineCap && plan[0].Seconds == GameRules.OfflineCapHours * 3600,
            "idle: only the offline limit at the cap");
        g.State.ClockDebtSeconds = 600;
        Check(Notice(NotifyPlanner.Plan(content, g.State, T0), NotifyKind.OfflineCap).Seconds == GameRules.OfflineCapHours * 3600 + 600,
            "time owed moves the limit later");
        g.State.ClockDebtSeconds = 0;

        // Queue: a one-hour woodcutting step ends about an hour in.
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60));
        g.StartQueue();
        g.SyncState();
        long bankBefore = g.State.Bank.Count("log_normal");
        var q = Notice(NotifyPlanner.Plan(content, g.State, T0), NotifyKind.QueueDone);
        Check(q != null && q.Seconds >= 3600 && q.Seconds <= 3660, "queue finished after its hour: " + (q == null ? "none" : q.Seconds.ToString()));
        Check(q != null && q.Body.StartsWith("Test"), "the body names the adventurer: " + (q == null ? "" : q.Body));
        Check(g.State.Bank.Count("log_normal") == bankBefore && g.State.QueueActive != null, "planning runs a copy: the profile didn't move");
        g.State.Notify.Set(NotifyKind.QueueDone, false);
        Check(Notice(NotifyPlanner.Plan(content, g.State, T0), NotifyKind.QueueDone) == null, "a kind turned off isn't planned");
        g.ClearQueue();
        g.StopAction();

        // Crops: your own plot ripens after its grow time (a farmhand's plot never waits, so it never notifies).
        string why;
        g.DevGive("potato_seed", 5);
        Check(g.Plant(0, "potato_patch", out why), "planted: " + why);
        g.SyncState();
        double grow = g.PlotSecondsLeft(0);
        var c = Notice(NotifyPlanner.Plan(content, g.State, T0), NotifyKind.CropsRipe);
        Check(c != null && c.Seconds >= grow && c.Seconds <= grow + 60 && c.Body.Contains(content.Node("farming", "potato_patch").Name),
            "crop ripe after " + grow + "s: " + (c == null ? "none" : c.Seconds + " " + c.Body));

        // Death: an hour-long fight you can't win.
        var d = NewGame(7);
        d.State.Notify.Answer(true);
        d.StartCombat("goblin", out why);
        d.State.Skill(SkillIds.Hitpoints).Xp = 0;
        d.SyncState();
        var sw = Stopwatch.StartNew();
        var death = Notice(NotifyPlanner.Plan(content, d.State, T0, 60000), NotifyKind.Death);
        Check(death != null && death.Seconds < 3600 && death.Body.Contains("Goblin"), "defeated by the goblin: " + (death == null ? "none" : death.Seconds + " " + death.Body));
        Console.WriteLine("    (death plan took " + sw.ElapsedMilliseconds + " ms)");
    }

    static void NotifyPlanSpeed()
    {
        // A fight you never lose runs the whole 24 hours: the worst case a phone pays when it goes to the background.
        var g = NewGame(9);
        g.State.Notify.Answer(true);
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(99);
        foreach (var s in new[] { SkillIds.Melee }) g.State.Skill(s).Xp = XpTable.XpForLevel(99);
        g.DevGive("shrimp", 100000);
        g.State.FoodItemId = "shrimp";
        string why;
        g.StartCombat("goblin", out why);
        g.SyncState();
        var sw = Stopwatch.StartNew();
        var plan = NotifyPlanner.Plan(content, g.State, T0, 60000);
        Console.WriteLine("    (24h fight plan took " + sw.ElapsedMilliseconds + " ms; " + plan.Count + " notices)");
        sw.Restart();
        NotifyPlanner.Plan(content, g.State, T0, 1);
        Check(sw.ElapsedMilliseconds < 500, "the budget stops a long plan: " + sw.ElapsedMilliseconds + " ms");
    }
}
