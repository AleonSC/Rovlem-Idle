using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void QueueSteps()
    {
        var g = NewGame();
        g.DevSetLevel("smithing", 10); // bronze smelts at 10
        g.State.Bank.Add("ore_copper", 3);
        g.State.Bank.Add("ore_tin", 3);
        var msgs = new List<string>();
        g.QueueMessage += m => msgs.Add(m);
        g.Enqueue(QueueEntry.Skill("smithing", "smelt_bronze", 60));
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 5));
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 1));
        g.StartQueue();
        Check(g.QueueRunning && ((SkillAction)g.CurrentAction).Node.Id == "smelt_bronze", "starts the first step");
        g.Tick(3 * content.Node("smithing", "smelt_bronze").ActionSeconds + 0.01); // 3 bars, then out of ores
        Check(g.State.Bank.Count("bar_bronze") >= 3, "smelted everything");
        Check(((SkillAction)g.CurrentAction).Node.Id == "tree_normal", "moved on when out of materials");
        for (int i = 0; i < 17; i++) g.Tick(1);
        long chop = PerAction("log_normal");
        Check(g.State.Bank.Count("log_normal") == 5 * chop || g.State.Bank.Count("log_normal") == 6 * chop, "5 chops then moved on: " + g.State.Bank.Count("log_normal"));
        Check(((SkillAction)g.CurrentAction).Node.Id == "rock_copper", "now mining");
        for (int i = 0; i < 70; i++) g.Tick(1);
        Check(g.IsIdle && !g.QueueRunning && g.State.Queue.Count == 0, "idle after the last step");
        Check(msgs.Contains("Queue finished"), "finished message");
    }

    static Game QueueGame()
    {
        var g = NewGame(3);
        g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 5));
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 1));
        g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 60, QueueLimit.Actions, 1000));
        g.StartQueue();
        return g;
    }

    static void QueueTickSize()
    {
        var small = QueueGame();
        for (int i = 0; i < 1500; i++) small.Tick(0.1);
        var big = QueueGame();
        big.Tick(150);
        var mixed = QueueGame();
        mixed.Tick(13.7); mixed.Tick(61); mixed.Tick(75.3);
        foreach (var id in new[] { "log_normal", "ore_copper" })
        {
            long a = small.State.Bank.Count(id), b = big.State.Bank.Count(id), c = mixed.State.Bank.Count(id);
            long one = PerAction(id); // a finishing action can land on either side of a step change
            Check(a > 0 && Math.Abs(a - b) <= one && Math.Abs(a - c) <= one, id + ": small " + a + ", big " + b + ", mixed " + c);
        }
        Check(Math.Abs(small.State.Stats.Get(Stat.SkillSeconds("fishing")) - big.State.Stats.Get(Stat.SkillSeconds("fishing"))) < 3.01,
            "the leftover goes on to the third step");
        double total = 0;
        foreach (var sk in new[] { "woodcutting", "mining", "fishing" }) total += big.State.Stats.Get(Stat.SkillSeconds(sk));
        Check(Math.Abs(total - 150) < 1e-6, "no time lost between steps: " + total);
        Check(Math.Abs(big.State.Stats.Get(Stat.SkillSeconds("mining")) - 60) < 1e-6, "minutes step runs exactly its minute");

        // Offline (60 s chunks) loses nothing at step changes either.
        var off = QueueGame();
        OfflineProgress.Apply(off, 150);
        Check(Math.Abs(off.State.Bank.Count("ore_copper") - small.State.Bank.Count("ore_copper")) <= PerAction("ore_copper"), "offline matches live");
    }

    /// <summary>The most one action of the queue's gathering nodes gives of an item (gathering yields several).</summary>
    static long PerAction(string itemId)
    {
        var n = itemId == "log_normal" ? content.Node("woodcutting", "tree_normal") : content.Node("mining", "rock_copper");
        return n.Outputs[0].Max;
    }

    static void QueueEdit()
    {
        var g = NewGame();
        int changed = 0;
        g.QueueChanged += () => changed++;
        g.Enqueue(QueueEntry.DefaultFor(content.Node("woodcutting", "tree_normal")));
        Check(g.State.Queue[0].Limit == QueueLimit.UntilStops && g.State.Queue[0].Minutes == 60, "gathering default: 1 hour");
        g.Enqueue(QueueEntry.DefaultFor(content.Node("smithing", "smelt_bronze")));
        Check(g.State.Queue[1].Limit == QueueLimit.UntilStops && g.State.Queue[1].Minutes == 60, "processing default: 1 hour");
        g.Enqueue(QueueEntry.DefaultFor(content.Monster("chicken")));
        Check(g.State.Queue[2].IsCombat && g.State.Queue[2].Minutes == 60 && g.State.Queue[2].Amount == 50, "combat default: 1 hour or 50 kills");
        Check(g.State.Queue[2].LimitText() == "1h or 50 kills", "limit text: " + g.State.Queue[2].LimitText());
        changed = 0;
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.Actions && g.State.Queue[1].Amount == 100 && changed == 1, "cycle to actions, event fired");
        g.StepQueuedAmount(1, +1);
        Check(g.State.Queue[1].Amount == 150 && changed == 2, "+50 from 100");
        for (int i = 0; i < 20; i++) g.StepQueuedAmount(1, -1);
        Check(g.State.Queue[1].Amount == 10, "clamped at one step");
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.Level && g.State.Queue[1].Amount == 6, "level limit starts 5 above");
        g.CycleQueuedLimit(1);
        Check(g.State.Queue[1].Limit == QueueLimit.UntilStops, "back to no early stop");
        g.CycleQueuedLimit(2);
        Check(g.State.Queue[2].Limit == QueueLimit.UntilStops, "combat skips the level limit");
        changed = 0;
        g.StepQueuedAmount(99, 1);
        g.CycleQueuedLimit(-1);
        Check(changed == 0, "bad index ignored");
    }

    static void QueueHoursBuy()
    {
        var g = NewGame();
        string why;
        Check(g.QueueHours == GameRules.QueueBaseHours && g.QueueMinutesFree == GameRules.QueueBaseHours * 60, "starts at 4 hours");
        Check(g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 10 * 60), out why) && g.State.Queue[0].Minutes == 4 * 60, "shortened to 4 hours");
        Check(!g.BuyQueueHour(out why) && why.Contains("coins"), "needs coins: " + why);
        long all = 0;
        for (int n = 1; n <= GameRules.QueueMaxHours - GameRules.QueueBaseHours; n++) all += GameRules.QueueHourCost(n);
        Check(GameRules.QueueHourCost(1) == 500 && all == 1435000, "500 × n², 1.435M for all: " + all);
        g.State.Bank.Add(ItemIds.Coins, all);
        Check(g.BuyQueueHour(out why) && g.QueueHours == 5 && g.QueueMinutesFree == 60, "+1 hour");
        while (g.BuyQueueHour(out why)) { }
        Check(g.QueueHours == 24 && g.State.Coins == 0 && why.Contains("24 hours"), "up to 24: " + why);
        Check(g.State.Stats.Get(Stat.QueueHourCoins) == all, "counted");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).QueueHoursBought == 20, "hours saved");

        // Steps planned past a smaller cap (an old save) keep their time; nothing new fits until they run down.
        var h = NewGame();
        h.State.Queue.Add(QueueEntry.Skill("mining", "rock_copper", 10 * 60));
        Check(h.QueueMinutesFree == 0 && h.State.Queue[0].Minutes == 600 && !h.Enqueue(QueueEntry.Skill("mining", "rock_copper", 15)), "over the cap: kept, full");
    }

    static void QueueDay()
    {
        var g = NewGame();
        g.State.QueueHoursBought = GameRules.QueueMaxHours - GameRules.QueueBaseHours; // every hour bought
        string why;
        Check(g.QueueMinutesFree == 24 * 60, "empty queue: 24h free");
        Check(g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 23 * 60), out why), "23h of mining");
        Check(g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 120), out why) && g.State.Queue[1].Minutes == 60, "shortened to the free hour");
        Check(!g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 15), out why) && why.Contains("24 hours") && g.State.Queue.Count == 2, "full: " + why);
        g.StepQueuedMinutes(1, +1);
        Check(g.State.Queue[1].Minutes == 60, "can't grow past 24h");
        g.StepQueuedMinutes(0, -1);
        Check(g.State.Queue[0].Minutes == 22 * 60 && g.QueueMinutesFree == 60, "−1h");
        g.StepQueuedMinutes(1, 0);
        Check(g.State.Queue[1].Minutes == 120 && g.QueueMinutesFree == 0, "Max takes the free time");
        g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 60, "1h steps down to an hour: " + g.State.Queue[1].Minutes);
        g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 45, "then 15 min");
        for (int i = 0; i < 10; i++) g.StepQueuedMinutes(1, -1);
        Check(g.State.Queue[1].Minutes == 15, "at least 15 min");
        g.StepQueuedMinutes(1, +1);
        Check(g.State.Queue[1].Minutes == 30, "+15 under an hour");
        g.StepQueuedMinutes(1, 0);

        // The running step only counts what is left of it, so time frees up as it runs.
        g.StartQueue();
        Check(g.QueueMinutesFree == 0, "still full when it starts");
        g.Tick(3600);
        Check(g.QueueMinutesFree == 60, "an hour done, an hour free: " + g.QueueMinutesFree);
        Check(g.Enqueue(QueueEntry.Skill("fishing", "spot_shrimp", 60), out why), "room again");
        Check(Format.Minutes(90) == "1h 30m" && Format.Minutes(45) == "45m" && Format.Minutes(1440) == "24h", "minutes text");
    }

    static void QueueStopWarning()
    {
        var g = NewGame();
        var near = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Level, 5);
        Check(g.QueueStopWarning(near) == null, "level 5 fits in an hour");
        var far = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Level, 99);
        string w = g.QueueStopWarning(far);
        Check(w != null && w.StartsWith("Level 99 needs about ") && w.EndsWith("this step ends after 1h"), "level 99 won't: " + w);
        Check(g.QueueStopSeconds(far) > 24 * 3600, "level 99 takes days");
        var acts = QueueEntry.Skill("woodcutting", "tree_normal", 1, QueueLimit.Actions, 1000);
        Check(g.QueueStopWarning(acts) != null && g.QueueStopWarning(acts).StartsWith("1000 actions"), "1000 actions won't fit in a minute");
        Check(g.QueueStopWarning(QueueEntry.Skill("woodcutting", "tree_normal", 60)) == null, "no early stop, no warning");
        double kills = g.QueueStopSeconds(QueueEntry.Combat("chicken", 60, QueueLimit.Actions, 100));
        Check(Math.Abs(kills - 100 * CombatFormulas.SecondsPerKill(content, g.State, content.Monster("chicken"))) < 1e-6, "combat: kills × time per kill");
        var thief = QueueEntry.Skill("thieving", "npc_farmer", 60, QueueLimit.Actions, 100);
        Check(g.QueueStopSeconds(thief) > 100 * 2.5, "theft counts failed attempts' stuns");

        // Checked against the real game: the estimate for 10 actions matches running them.
        var ten = QueueEntry.Skill("woodcutting", "tree_normal", 60, QueueLimit.Actions, 10);
        double est = g.QueueStopSeconds(ten);
        g.Enqueue(ten);
        g.StartQueue();
        double t = 0;
        while (g.QueueRunning && t < 600) { g.Tick(0.1); t += 0.1; }
        Check(Math.Abs(t - est) < 1, "estimate " + est + "s, took " + t + "s");
    }

    static void QueueRunCount()
    {
        var g = NewGame();
        for (int i = 0; i < 3; i++) g.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 1));
        g.StartQueue();
        Check(g.QueueStep == 1 && g.QueueSteps == 3, "step 1/3: " + g.QueueStep + "/" + g.QueueSteps);
        Check(g.QueueRunProgress < 0.01, "nothing used yet");
        for (int i = 0; i < 61; i++) g.Tick(1);
        Check(g.QueueStep == 2 && g.QueueSteps == 3, "step 2/3: " + g.QueueStep + "/" + g.QueueSteps);
        Check(Math.Abs(g.QueueRunProgress - 1 / 3.0) < 0.05, "a third done: " + g.QueueRunProgress);
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.QueueRunDone == 1 && Math.Abs(back.QueueRunSeconds - 60) < 1.01, "run saved");
        g.Enqueue(QueueEntry.Skill("mining", "rock_copper", 1));
        Check(g.QueueSteps == 4, "a step added joins the run");
        g.PauseQueue();
        g.StartQueue();
        Check(g.QueueStep == 1 && g.QueueSteps == 2 && g.QueueRunProgress < 0.01, "a restart begins a new run: " + g.QueueStep + "/" + g.QueueSteps);
    }
}
