using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;

static partial class Tests
{
    static void PenHen(out Game g, out NodeDef hen)
    {
        g = NewGame();
        hen = content.Node("husbandry", "hen");
        g.DevGive(hen.Stock, 2);
    }

    static void PensPlaceAndCare()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        Check(g.PenSlotUnlocked(0) && !g.PenSlotUnlocked(1), "a new game has the small pen's first slot open");
        Check(!g.PlaceAnimal(4, hen.Id, out why), "a locked slot takes no animal");
        Check(g.PlaceAnimal(0, hen.Id, out why), "place a hen: " + why);
        Check(g.State.Bank.Count(hen.Stock) == 1 && g.PenAnimal(0) == hen, "placing takes one from stock");
        Check(Math.Abs(g.AnimalNeed(0, Need.Fed) - GameRules.NewAnimalNeed) < 1e-9, "a new animal starts at " + GameRules.NewAnimalNeed);
        Check(!g.StartTending(0, CareKind.Feed, out why) && why.Contains(content.ItemName(hen.Feed)), "feeding needs its crop: " + why);
        g.DevGive(hen.Feed, 100);
        double xp = g.State.Skill("husbandry").Xp, fed = g.AnimalNeed(0, Need.Fed);
        Check(g.StartTending(0, CareKind.Feed, out why) && g.TendingSlot == 0 && g.TendingCare == CareKind.Feed, "tend: feed the hen: " + why);
        Check(g.CurrentAction.Describe.Contains("Feeding") && g.CurrentAction is SkillAction, "tending is a skill action on the animal");
        g.Tick(g.TendSeconds(hen) + 1e-6);
        Check(g.State.Bank.Count(hen.Feed) == 99, "each feeding action uses one crop");
        Check(g.AnimalNeed(0, Need.Fed) > fed + GameRules.FeedAmount * 0.9 && g.AnimalNeed(0, Need.Fed) < fed + GameRules.FeedAmount, "Fed rises a little an action: " + g.AnimalNeed(0, Need.Fed));
        Check(g.State.Skill("husbandry").Xp > xp, "tending gives xp");
        for (int t = 0; t < 600 && !g.NeedMaxed(0, Need.Fed); t++) g.Tick(1);
        Check(g.NeedMaxed(0, Need.Fed) && g.AnimalNeed(0, Need.Fed) == 100, "tended to 100, Fed is maxed");
        Check(g.TendingCare == CareKind.Play && !g.IsIdle, "a maxed need moves the tending on to the next one");
        Check(!g.StartTending(0, CareKind.Feed, out why), "a maxed need can't be tended: " + why);
        g.Tick(60);
        Check(g.AnimalNeed(0, Need.Fed) == 100, "a maxed need doesn't fall");
        for (int t = 0; t < 900 && !g.IsIdle; t++) g.Tick(1);
        Check(g.MaxedNeeds(0) == 3 && g.IsIdle, "with every need maxed the tending stops");
        Check(Math.Abs(g.AnimalBonus(0) - 3 * GameRules.MaxedBonus) < 1e-9, "each maxed need adds produce");
        long feathers = g.State.Bank.Count("feather");
        g.Tick(GameRules.PenHarvestSeconds - g.State.PenClock + 1e-6);
        Check(g.State.Bank.Count("feather") - feathers == (long)Math.Floor(20 * (1 + 3 * GameRules.MaxedBonus)), "the harvest gets the maxed bonus: " + (g.State.Bank.Count("feather") - feathers));
        Check(g.MaxedNeeds(0) == 0, "the harvest ends the lock");
        g.Tick(60);
        Check(g.AnimalNeed(0, Need.Fed) < 100, "after the harvest needs fall again");
        Check(g.StartTending(0, CareKind.Groom, out why), "groom: " + why);
        g.Tick(1);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.TendingSlot == 0 && back.TendingCare == CareKind.Groom, "tending is saved");
        Check(g.RemoveAnimal(0, out why) && g.IsIdle, "back to stock stops the tending");
        Check(g.PlaceAnimal(0, hen.Id, out why), "place her again: " + why);
        Check(!g.PlaceAnimal(0, hen.Id, out why), "a slot holds one animal");
        Check(g.RemoveAnimal(0, out why) && g.PenAnimal(0) == null && g.State.Bank.Count(hen.Stock) == 2, "back to stock");
        var goat = content.Node("husbandry", "goat");
        g.DevGive(goat.Stock, 1);
        Check(!g.PlaceAnimal(0, goat.Id, out why), "a goat doesn't fit the small pen: " + why);
    }

    /// <summary>An animal taken out and put back has the needs it left with; a new one starts fresh.</summary>
    static void PensKeepNeeds()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        g.PlaceAnimal(0, hen.Id, out why);
        g.State.PenClock = 0;
        var needs = g.State.Pens[0].Needs;
        needs[0] = 12; needs[1] = 100; needs[2] = 40;
        g.State.Pens[0].Maxed[1] = true;
        Check(g.RemoveAnimal(0, out why), "back to stock: " + why);
        g.Tick(300);
        g = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        needs = g.State.Pens[0].Needs;
        Check(g.PlaceAnimal(0, hen.Id, out why) && needs[0] == 12 && needs[1] == 100 && needs[2] == 40 && g.NeedMaxed(0, Need.Fun) && !g.NeedMaxed(0, Need.Fed),
            "her needs waited as they were, saved too, and she goes in before the hen that never lived in a pen: " + needs[0] + " " + needs[1] + " " + needs[2]);
        Check(g.State.Stocked.ByItem.Count == 0, "nothing kept twice");

        // A harvest ends a maxed need in the bank as in a pen.
        g.RemoveAnimal(0, out why);
        g.State.Pens[1].Open = true;
        g.PlaceAnimal(0, hen.Id, out why);  // her
        g.PlaceAnimal(1, hen.Id, out why);  // the new one
        Check(g.AnimalNeed(1, Need.Fed) == GameRules.NewAnimalNeed && g.AnimalNeed(0, Need.Fed) == 12, "a new one starts at " + GameRules.NewAnimalNeed);
        g.RemoveAnimal(0, out why);
        g.Tick(GameRules.PenHarvestSeconds + 1);
        g.PlaceAnimal(0, hen.Id, out why);
        Check(!g.NeedMaxed(0, Need.Fun) && g.AnimalNeed(0, Need.Fed) == 12, "the harvest ended her maxed need");

        // Sold: her needs go with her, so the next one bought is new.
        g.RemoveAnimal(0, out why);
        g.State.Bank.Take(hen.Stock, 1);
        g.DevGive(hen.Stock, 1);
        Check(g.PlaceAnimal(0, hen.Id, out why) && g.AnimalNeed(0, Need.Fed) == GameRules.NewAnimalNeed, "a sold animal's needs are forgotten");
        g.RemoveAnimal(0, out why);
        g.State.Bank.Infinite = true;
        for (int i = 0; i < 3; i++) { g.PlaceAnimal(0, hen.Id, out why); g.RemoveAnimal(0, out why); }
        Check(g.State.Stocked.ByItem[hen.Stock].Count <= g.State.Bank.Count(hen.Stock), "never more kept than in the bank");
    }

    static void PensHarvest()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        g.PlaceAnimal(0, hen.Id, out why);
        // Needs fall: Fed empties in 12 hours.
        double fed = g.AnimalNeed(0, Need.Fed);
        g.Tick(360);
        Check(Math.Abs(fed - g.AnimalNeed(0, Need.Fed) - 360 * 100.0 / (GameRules.NeedEmptyHours[0] * 3600)) < 1e-6, "Fed falls over 12 hours");
        double share = g.PenProduce(0);
        long before = g.State.Bank.Count("feather");
        g.Tick(GameRules.PenHarvestSeconds - 360 + 0.001);
        long got = g.State.Bank.Count("feather") - before;
        long expect = (long)Math.Floor(20 * share);
        Check(got > 0 && got % expect == 0, "a harvest gives floor(20 × happiness) feathers: " + got + " vs " + expect);
        Check(g.State.Stats.Get(Stat.NodeActions(hen.Id)) >= 1, "a harvest counts as the animal's action");

        // Empty slots don't count: a second, happier hen in another slot of the pen raises the average, an empty one doesn't.
        g.DevGive("coins", 1000);
        g.State.Skill("husbandry").Xp = XpTable.XpForLevel(5);
        Check(g.UnlockPenSlot(1, out why), "unlock slot 2: " + why);
        double alone = g.PenHappiness(0);
        Check(Math.Abs(alone - g.AnimalHappiness(0)) < 1e-9, "an empty slot doesn't lower the pen");
        g.PlaceAnimal(1, hen.Id, out why);
        Check(Math.Abs(g.PenHappiness(0) - (g.AnimalHappiness(0) + g.AnimalHappiness(1)) / 2) < 1e-9, "the pen is the average of its animals");

        // Unhappy animals give nothing.
        var h = NewGame();
        h.DevGive(hen.Stock, 1);
        h.PlaceAnimal(0, hen.Id, out why);
        h.Tick(19 * 3600);
        before = h.State.Bank.Count("feather");
        h.Tick(GameRules.PenHarvestSeconds);
        Check(h.PenHappiness(0) == 0 && h.State.Bank.Count("feather") == before, "neglected animals give nothing");
    }

    static void PensCarryOver()
    {
        const double Happy = 97;
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.999 }); // no lucky doubles
        g.DevOpenAllAreas();
        AllMasters(g);
        g.State.Skill("husbandry").Xp = XpTable.XpForLevel(60);
        string why;
        // One harvest with every need at Happy when it comes. They fall on the way there, so set them just before.
        Action harvest = () =>
        {
            g.Tick(GameRules.PenHarvestSeconds - g.State.PenClock - 0.001);
            foreach (var p in g.State.Pens) for (int k = 0; k < 3; k++) if (p.AnimalId != null) p.Needs[k] = Happy;
            g.Tick(0.002);
        };
        var pig = content.Node("husbandry", "pig");
        var ram = content.Node("husbandry", "golden_ram");
        int slot = GameRules.PenSlotsPerTier;
        foreach (int s in new[] { slot, slot + 1 }) g.State.Pens[s].Open = true;
        g.DevGive(pig.Stock, 1);
        Check(g.PlaceAnimal(slot, pig.Id, out why), "a pig: " + why);
        long truffles = g.State.Bank.Count("truffle");
        for (int i = 0; i < 51; i++) harvest();
        Check(g.State.Bank.Count("truffle") - truffles == 98, "51 harvests of 2 truffles at 97% happy give 98, not 51: " + (g.State.Bank.Count("truffle") - truffles));

        // The Golden Fleece: one every 18 harvests at full happiness, 19 at 97%.
        g.RemoveAnimal(slot, out why);
        g.DevGive(ram.Stock, 1);
        Check(g.PlaceAnimal(slot, ram.Id, out why), "a golden ram: " + why);
        int fleece = ram.Outputs.FindIndex(d => d.ItemId == "golden_fleece");
        Check(ram.Outputs[fleece].Harvests == 18 && Math.Abs(ram.Outputs[fleece].PerHarvest - 1 / 18.0) < 1e-12, "a fleece takes 18 harvests");
        long had = g.State.Bank.Count("golden_fleece");
        for (int i = 0; i < 9; i++) harvest();
        Check(g.State.Bank.Count("golden_fleece") == had && Math.Abs(g.AnimalGrown(slot, fleece) - 9 * Happy / 100 / 18) < 1e-6, "half grown after 9: " + g.AnimalGrown(slot, fleece));
        Check(g.AnimalYield(slot, fleece) == 0 && g.AnimalYield(slot, 0) >= 34, "wool next harvest, no fleece yet");

        // It keeps through a save, and through a stay in the bank (and a save there).
        double grown = g.AnimalGrown(slot, fleece);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Math.Abs(back.AnimalGrown(slot, fleece) - grown) < 1e-9, "saved in the pen");
        Check(back.RemoveAnimal(slot, out why) && back.AnimalGrown(slot, fleece) == 0, "taken out");
        back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(back.State)));
        Check(back.PlaceAnimal(slot + 1, ram.Id, out why) && Math.Abs(back.AnimalGrown(slot + 1, fleece) - grown) < 1e-9, "and in the bank: " + back.AnimalGrown(slot + 1, fleece));
        for (int i = 0; i < 9; i++) harvest();
        Check(g.State.Bank.Count("golden_fleece") == had && g.AnimalYield(slot, fleece) == 1, "18 at 97%: not quite, the next one has it");
        harvest();
        Check(g.State.Bank.Count("golden_fleece") == had + 1 && g.AnimalGrown(slot, fleece) < 0.03, "the 19th gives the fleece");
        // Saves from before, and bad numbers, start at nothing.
        var json = SaveSerializer.ToJson(g.State);
        Check(json.Contains("\"grown\""), "written");
        var old = SaveSerializer.FromJson(json.Replace("\"grown\"", "\"gone\""));
        Check(old.Pens[slot].AnimalId == ram.Id && old.Pens[slot].Grown[fleece] == 0, "an older save loads with nothing grown");
    }

    static void PensSaveAndOffline()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        g.PlaceAnimal(0, hen.Id, out why);
        g.Tick(100);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.PenAnimal(0) == hen && Math.Abs(back.AnimalNeed(0, Need.Fun) - g.AnimalNeed(0, Need.Fun)) < 1e-9
            && Math.Abs(back.State.PenClock - 100) < 1e-9 && back.PenSlotUnlocked(0) && !back.PenSlotUnlocked(1), "pens are saved");

        // Offline catches up through the same Tick: two harvests in 20 minutes, the same as online.
        var a = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        var b = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        long fa = a.State.Bank.Count("feather");
        OfflineProgress.Apply(a, 1200);
        for (int i = 0; i < 1200; i++) b.Tick(1);
        Check(a.State.Bank.Count("feather") - fa > 0, "offline harvests the pens");
        Check(Math.Abs(a.AnimalNeed(0, Need.Clean) - b.AnimalNeed(0, Need.Clean)) < 1e-6, "offline needs fall the same as online");

        // The Husbandry gloves slow the fall.
        var c = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        c.State.Skill("husbandry").Xp = XpTable.XpForLevel(99);
        c.DevGive("gloves_husbandry", 1);
        Check(c.EquipTo("husbandry", 0, "gloves_husbandry", out why), "wear the herdsman's gloves: " + why);
        double n0 = c.AnimalNeed(0, Need.Fed);
        c.Tick(600);
        var d = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        double d0 = d.AnimalNeed(0, Need.Fed);
        d.Tick(600);
        Check(Math.Abs((n0 - c.AnimalNeed(0, Need.Fed)) - 0.75 * (d0 - d.AnimalNeed(0, Need.Fed))) < 1e-6, "gloves: needs fall 25% slower");
        Check(g.CanStartSkill(hen.SkillId, hen.Id) != null, "an animal can't be started as an action");
    }

    /// <summary>A small pen of hens, each with its needs (fed, fun, clean) at what is given.</summary>
    static Game HenPen(NodeDef hen, params double[] needs)
    {
        var g = NewGame();
        string why;
        for (int i = 0; i < needs.Length; i++)
        {
            g.State.Pens[i].Open = true;
            g.DevGive(hen.Stock, 1);
            Check(g.PlaceAnimal(i, hen.Id, out why), "hen " + i + ": " + why);
            for (int k = 0; k < 3; k++) g.State.Pens[i].Needs[k] = needs[i];
        }
        return g;
    }

    /// <summary>A round of the pens: every animal in turn, the unhappiest first, then it stops; by hand, saved, and in the queue.</summary>
    static void PensRound()
    {
        var hen = content.Node("husbandry", "hen");
        string why;
        Check(!NewGame().StartRound(out why) && why == "No animals in your pens", "nothing to tend: " + why);

        var g = HenPen(hen, 60, 20, 40);
        g.DevGive(hen.Feed, 1000);
        var order = new List<int>();
        g.ActionChanged += r => { if (g.TendingSlot >= 0 && (order.Count == 0 || order[order.Count - 1] != g.TendingSlot)) order.Add(g.TendingSlot); };
        Check(g.StartRound(out why) && g.OnRound, "start a round: " + why);
        double t = 0;
        while (!g.IsIdle && t < 7200) { g.Tick(1); t++; }
        Check(order.Count >= 3 && order[0] == 1 && order[1] == 2 && order[2] == 0, "the unhappiest first: " + string.Join(",", order.ConvertAll(i => i.ToString()).ToArray()));
        Check(g.IsIdle && g.MaxedNeeds(0) == 3 && g.MaxedNeeds(1) == 3 && g.MaxedNeeds(2) == 3, "it stops once every animal is maxed, after " + t + "s");
        Check(!g.StartRound(out why) && why.Contains("maxed"), "nothing left to raise: " + why);
        Check(g.CanResume && g.State.LastAction.Round, "the idle bar goes on another round");

        // The button's count: every animal, down to the last, though a harvest passes.
        var left = HenPen(hen, 60, 20, 40, 95);
        left.DevGive(hen.Feed, 1000);
        Check(left.RoundLeft == 3 && !left.EveryAnimalMaxed, "three to visit, the one at 95 counts as done: " + left.RoundLeft);
        left.StartRound(out why);
        int most = left.RoundLeft, last = most;
        bool up = false;
        while (!left.IsIdle) { left.Tick(1); if (left.OnRound) { up |= left.RoundLeft > last; last = left.RoundLeft; } }
        Check(most == 3 && last == 1 && !up && left.RoundLeft == 0 && left.EveryAnimalMaxed, "counts 3 down to 1, then all happy: " + most + " to " + last + (up ? ", went up" : ""));
        Check(!NewGame().EveryAnimalMaxed && NewGame().RoundLeft == 0, "no animals: neither");

        // Offline (a minute at a time) goes round as live play does, give or take the last swing.
        Game one = HenPen(hen, 60, 20, 40), many = HenPen(hen, 60, 20, 40);
        foreach (var x in new[] { one, many }) { x.DevGive(hen.Feed, 1000); x.StartRound(out why); }
        OfflineProgress.Apply(one, 420);
        for (int i = 0; i < 420; i++) many.Tick(1);
        Check(one.TendingSlot == many.TendingSlot && Math.Abs(one.State.Bank.Count(hen.Feed) - many.State.Bank.Count(hen.Feed)) <= 1 && Math.Abs(one.State.Stats.Get(Stat.AnimalCare) - many.State.Stats.Get(Stat.AnimalCare)) <= 1,
            "offline goes round the same: slot " + one.TendingSlot + " vs " + many.TendingSlot + ", fed " + one.State.Bank.Count(hen.Feed) + " vs " + many.State.Bank.Count(hen.Feed)
            + ", actions " + one.State.Stats.Get(Stat.AnimalCare) + " vs " + many.State.Stats.Get(Stat.AnimalCare));

        // Without a crop it still plays with and grooms everyone, and says what was missing.
        var n = HenPen(hen, 80, 80);
        string stopped = null;
        n.ActionChanged += r => { if (r != null) stopped = r; };
        Check(n.StartRound(out why), "a round without food: " + why);
        for (int i = 0; i < 3600 && !n.IsIdle; i++) n.Tick(1);
        Check(n.IsIdle && n.MaxedNeeds(0) == 2 && n.MaxedNeeds(1) == 2 && stopped != null && stopped.Contains(content.ItemName(hen.Feed)), "all but the food: " + stopped);

        // Saved part-way: it goes on, to the next animal if this one is gone.
        var s = HenPen(hen, 60, 20, 40);
        s.StartRound(out why);
        s.Tick(10);
        s.SyncState();
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(s.State)));
        Check(back.OnRound && back.TendingSlot == 1 && back.State.LastAction.Round, "a round is saved");
        back.SyncState();
        back.State.Pens[1].AnimalId = null;
        back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(back.State)));
        Check(back.OnRound && back.TendingSlot == 2, "goes on with the next: " + back.TendingSlot);
        Check(s.StartTending(0, CareKind.Play, out why) && !s.OnRound, "tending one animal is no round");

        // Queued: ends by itself once everyone is maxed, then the next step.
        var q = HenPen(hen, 90, 90);
        q.DevGive(hen.Feed, 100);
        Check(q.Enqueue(QueueEntry.PenRound("husbandry")) && q.Enqueue(QueueEntry.Skill("woodcutting", "tree_normal", 30)), "queued");
        Check(q.QueueProblem(q.State.Queue[0]) == null && q.State.Queue[0].What(content) == "Husbandry: Tend every animal", "the step reads well: " + q.State.Queue[0].What(content));
        q = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(q.State)));
        q.StartQueue();
        Check(q.OnRound && q.QueueRunning, "the queue goes on a round");
        q.Tick(300);
        var act = q.CurrentAction as SkillAction;
        Check(q.QueueRunning && act != null && act.Node.Id == "tree_normal" && q.MaxedNeeds(0) == 3 && q.MaxedNeeds(1) == 3, "then to the trees");
        Check(q.QueueProblem(QueueEntry.PenRound("husbandry")) == null, "maxed now is no problem for a later step");
        Check(NewGame().QueueProblem(QueueEntry.PenRound("husbandry")) != null, "no animals is");

        // The queue panel's estimates know no node for it, and say nothing.
        foreach (QueueLimit limit in Enum.GetValues(typeof(QueueLimit)))
        {
            var e = QueueEntry.PenRound("husbandry");
            Check(q.Enqueue(e), "queue it again");
            int at = q.State.Queue.Count - 1;
            q.SetQueuedGoal(at, limit);
            Check(q.QueueStopWarning(e) == null || limit == QueueLimit.Found, "no estimate for " + limit + ": " + q.QueueStopWarning(e));
            q.QueueStopSeconds(e); q.QueueFindOdds(e, 60); q.QueueAllMaterials(e); q.QueueInputs(e); q.QueueDrops(e);
            q.RemoveQueued(at);
        }

        // A goal of N actions counts every animal's, and stops there.
        var c = HenPen(hen, 20, 20);
        var step = QueueEntry.PenRound("husbandry");
        step.Limit = QueueLimit.Actions;
        step.Amount = 100;
        c.Enqueue(step);
        c.StartQueue();
        c.Tick(3600);
        Check(c.IsIdle && c.State.Stats.Get(Stat.AnimalCare) == 100, "100 actions over both hens: " + c.State.Stats.Get(Stat.AnimalCare));
    }

    /// <summary>What the owner asked for (2026-12-25): looking in twice a day is worth it, and a farm can feed a full pen.</summary>
    static void PensFitADay()
    {
        var hen = content.Node("husbandry", "hen");
        string why;
        foreach (int hours in new[] { 12, 24 })
        {
            var g = HenPen(hen, 75, 75, 75, 75);
            g.DevGive(hen.Feed, 100000);
            double sum = 0;
            int n = 0;
            for (int minute = 0; minute < 4 * 24 * 60; minute++)
            {
                if (minute % (hours * 60) == 0) g.StartRound(out why);
                g.Tick(60);
                if (minute >= 24 * 60) { sum += g.PenProduce(0); n++; }
            }
            double share = sum / n, least = hours == 12 ? 0.6 : 0.35;
            Check(share >= least && share < 0.8, "a round every " + hours + " hours gives " + Math.Round(share * 100) + "% of the produce");
        }
        foreach (var a in content.Skill("husbandry").Nodes)
        {
            if (!a.Animal) continue;
            NodeDef plot = null;
            foreach (var p in content.Skill("farming").Nodes) if (p.Plot && p.Outputs[0].ItemId == a.Feed) plot = p;
            double eats = 100 / GameRules.NeedEmptyHours[0] / GameRules.FeedAmount * GameRules.PenSlotsPerTier;
            double grows = (plot.Outputs[0].Min + plot.Outputs[0].Max) / 2.0 * 3600 / plot.ActionSeconds;
            Check(eats / grows <= GameRules.FarmPlotsPerTier, "a pen of " + a.Id + "s eats what " + Math.Round(eats / grows, 1) + " " + plot.Name + "s grow");
        }
    }

    /// <summary>Animals that get unhappy are news once: a toast in play, a line in the Welcome back report, a notification while away.</summary>
    static void PensUnhappyNews()
    {
        var hen = content.Node("husbandry", "hen");
        string why;
        var g = HenPen(hen, 52, 100);
        var said = new List<string>();
        g.AnimalsUnhappy += said.Add;
        g.Tick(60);
        Check(said.Count == 0 && g.UnhappyText() == null, "happy enough: no news");
        for (int i = 0; i < 60; i++) g.Tick(60);
        Check(said.Count == 1 && said[0] == "Your Hen is hungry", "news once, when it falls under half: " + said.Count + " " + g.UnhappyText());
        for (int i = 0; i < 12 * 60; i++) g.Tick(60);
        Check(said.Count == 1 && g.UnhappyText() == "Your Hen is hungry and 1 more animal needs care", "still the same news: " + said.Count + " " + g.UnhappyText());
        g.DevGive(hen.Feed, 1000);
        g.StartRound(out why);
        while (!g.IsIdle) g.Tick(5);
        Check(g.UnhappyText() == null, "tended: fine again");
        for (int i = 0; i < 10 * 60; i++) g.Tick(60);
        Check(said.Count == 2, "and news again the next time: " + said.Count);
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        loaded.AnimalsUnhappy += said.Add;
        loaded.Tick(60);
        Check(said.Count == 2, "loading a profile that already was unhappy is no news");

        // Welcome back: a line, but no report of its own.
        var away = HenPen(hen, 80);
        var r = OfflineProgress.Apply(away, 10 * 3600);
        Check(r.Notes.Exists(x => x.Kind == OfflineNoteKind.PenCare && x.Text == "Your Hen is hungry"), "the report says so");
        Check(!OfflineProgress.Apply(HenPen(hen, 0), 60).HasAnything, "nothing else happened: no report");

        // Phone: when it happens, not when it already had, and not if turned off.
        var p = HenPen(hen, 80);
        p.State.Notify.Answer(true);
        p.SyncState();
        var plan = Notice(NotifyPlanner.Plan(content, p.State, T0, 60000), NotifyKind.AnimalsCare);
        Check(plan != null && plan.Seconds > 4 * 3600 && plan.Seconds < 6 * 3600 && plan.Body.Contains("hungry"), "told in about 5 hours: " + (plan == null ? "none" : plan.Seconds + " " + plan.Body));
        var sad = HenPen(hen, 10);
        sad.State.Notify.Answer(true);
        sad.SyncState();
        Check(Notice(NotifyPlanner.Plan(content, sad.State, T0), NotifyKind.AnimalsCare) == null, "already unhappy: no notice");
        p.State.Notify.Set(NotifyKind.AnimalsCare, false);
        var json = SaveSerializer.ToJson(p.State);
        Check(!SaveSerializer.FromJson(json).Notify.On(NotifyKind.AnimalsCare), "off stays off");
        Check(Notice(NotifyPlanner.Plan(content, p.State, T0), NotifyKind.AnimalsCare) == null, "turned off: no notice");
        Check(SaveSerializer.FromJson(json.Replace("\"kinds\"", "\"_gone\"")).Notify.On(NotifyKind.AnimalsCare), "a save from before follows its crops choice");
    }

    static void PensBreeding()
    {
        var g = NewGame();
        var hen = content.Node("husbandry", "hen");
        var duck = content.Node("husbandry", "duck");
        int a = GameRules.BreedTier * GameRules.PenSlotsPerTier, b = a + 1;
        string why;
        Check(GameRules.IsBreedSlot(a) && GameRules.IsBreedSlot(b) && b == GameRules.PenSlotCount - 1, "the breeding pen is the last two slots");
        Check(g.CanUnlockPenSlot(a) != null, "the breeding pen needs a level");
        g.State.Skill("husbandry").Xp = XpTable.XpForLevel(30);
        g.DevGive("coins", 100000);
        Check(g.UnlockPenSlot(a, out why) && g.UnlockPenSlot(b, out why), "a Stablehand at 30 opens the breeding pen: " + why);
        g.DevGive(hen.Stock, 2);
        g.DevGive(duck.Stock, 1);
        Check(g.PlaceAnimal(a, hen.Id, out why), "a hen in the breeding pen: " + why);
        Check(g.BreedSecondsLeft() == -1 && g.BreedProgress01() == 0, "one animal can't breed");
        Check(!g.PlaceAnimal(b, duck.Id, out why), "a pair must be one kind: " + why);
        Check(g.PlaceAnimal(b, hen.Id, out why), "a second hen: " + why);
        NodeDef pa, pb;
        Check(g.BreedingPair(out pa, out pb), "a pair");
        Check(g.RareBirthChance() == 0.15 && g.RareBirthChance() < GameRules.RareBirthOneParent, "a plain pair: 15% rare, less than with a rare parent: " + g.RareBirthChance());
        Check(g.BreedSecondsLeft() > 5 * 3600 && g.BreedSecondsLeft() <= 6 * 3600, "a new pair (75% happy): a baby in about 6 hours: " + g.BreedSecondsLeft());
        Check(g.AnimalYield(a, 0) == 0, "the breeding pen gives no produce");
        long feathers = g.State.Bank.Count("feather");
        long hens = g.State.Bank.Count(hen.Stock), coins = g.State.Bank.Count("coins");
        int born = 0, rare = 0;
        g.ActionCompleted += i => { if (i.Bred) { born++; if (i.RareBirth) rare++; } };
        // Hours to the next baby with every need held at need (maxed: tended to 100 before each harvest, as tending would).
        Func<double, bool, double> hours = (need, maxed) =>
        {
            int before = born;
            for (int h = 1; h <= 200; h++)
            {
                foreach (var s in new[] { a, b }) for (int k = 0; k < 3; k++) { g.State.Pens[s].Needs[k] = need; g.State.Pens[s].Maxed[k] = maxed; }
                double left = g.BreedSecondsLeft();
                Check(!maxed || Math.Abs(left - (4 * 3600 - (h - 1) * GameRules.PenHarvestSeconds)) < 1, "counts down to the baby: " + left);
                g.Tick(GameRules.PenHarvestSeconds);
                if (born > before) return h * GameRules.PenHarvestSeconds / 3600;
            }
            return -1;
        };
        double best = hours(100, true), happy = hours(100, false), sad = hours(0, false);
        Check(Math.Abs(best - 4) < 1e-9, "a happy pair maxed at every harvest: 4 hours: " + best);
        Check(happy > 5 - 1e-9 && happy < 5.4, "a happy pair: about 5 hours: " + happy);
        Check(Math.Abs(sad - GameRules.BreedHours) < 1e-9, "a neglected pair: 12 hours: " + sad);
        Check(born == 3 && g.State.Bank.Count(hen.Stock) + g.State.Bank.Count("golden_hen") - hens == born, "babies go to the bank as stock: " + born);

        // One big tick (offline) breeds as many small ones do.
        var json = SaveSerializer.ToJson(g.State);
        Game one = new Game(content, SaveSerializer.FromJson(json)), many = new Game(content, SaveSerializer.FromJson(json));
        one.Tick(20 * 3600);
        for (int i = 0; i < 20 * 60; i++) many.Tick(60);
        Check(one.State.Stats.Get(Stat.AnimalsBred) == many.State.Stats.Get(Stat.AnimalsBred) && one.State.Stats.Get(Stat.AnimalsBred) > born
            && Math.Abs(one.State.BreedProgress - many.State.BreedProgress) < 1e-6, "offline breeds the same: " + one.State.BreedProgress + " vs " + many.State.BreedProgress);
        Check(g.State.Bank.Count("coins") >= coins, "breeding is free: " + (g.State.Bank.Count("coins") - coins));
        Check(g.State.Bank.Count("feather") == feathers, "breeding animals don't produce: " + (g.State.Bank.Count("feather") - feathers));
        Check(g.State.Stats.Get(Stat.AnimalsBred) == born && g.State.Stats.Get(Stat.RaresBred) == rare, "births are counted");

        // A rare: lives in its plain kind's pen, twice the produce; two rare parents always have a rare.
        var golden = content.Node("husbandry", "golden_hen");
        Check(golden.RareOf == hen.Id && hen.Rare == golden.Id && content.Item(golden.Stock).ShopPrice == 0, "the golden hen is the hen's rare, never sold");
        Check(golden.Outputs[0].Min == 2 * hen.Outputs[0].Min, "a rare gives twice the produce");
        var ram = content.Node("husbandry", "golden_ram");
        Check(ram.RareOf == "sheep" && content.Item("golden_ram").ShopPrice == 0, "the Golden Ram is the Sheep's rare, never sold");
        g.Tick(3600);
        Check(g.State.BreedProgress > 0.08 && g.State.BreedProgress < 0.25, "an hour on the way: " + g.State.BreedProgress);
        Check(Math.Abs(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).BreedProgress - g.State.BreedProgress) < 1e-9, "the wait is saved");
        g.RemoveAnimal(a, out why);
        Check(g.State.BreedProgress == 0, "taking a parent out starts over (no swapping rares in at the last moment)");
        g.RemoveAnimal(b, out why);
        g.DevGive(golden.Stock, 3);
        Check(g.PlaceAnimal(a, golden.Id, out why) && g.PlaceAnimal(b, hen.Id, out why), "a golden hen and a hen are one kind: " + why);
        Check(g.RareBirthChance() == GameRules.RareBirthOneParent, "one rare parent: " + g.RareBirthChance());
        g.RemoveAnimal(b, out why);
        Check(g.PlaceAnimal(b, golden.Id, out why) && g.RareBirthChance() == 1, "two rare parents: always rare");
        Check(g.PlaceAnimal(0, golden.Id, out why) || g.PenAnimal(0) != null, "a rare lives in the small pen too: " + why);
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.PenAnimal(a) == golden && back.PenAnimal(b) == golden && back.PenSlotUnlocked(b), "the breeding pen is saved");
    }

    static void PensFairShare()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        g.DevGive("coins", 1000000000);
        g.DevSetLevel("husbandry", 99);
        foreach (var u in content.UpgradesForSkill("husbandry")) if (u.Kind == UpgradeKind.Worker) { Check(g.Buy(u.Id, out why), "hire a stablehand: " + why); break; }
        Check(g.BuyOvertime("husbandry", out why), "book overtime: " + why);
        double overtime = g.State.OvertimeLeft("husbandry");
        g.DevGive(hen.Feed, 1000);
        Check(g.PlaceAnimal(0, hen.Id, out why), "place a hen: " + why);
        var key = Stat.SkillSeconds("husbandry");
        double trained = g.State.Stats.Get(key);
        g.Tick(30);
        Check(Math.Abs(g.State.Stats.Get(key) - trained - 30) < 1e-6, "pen time counts as training");
        Check(g.StartTending(0, CareKind.Feed, out why), "tend: " + why);
        trained = g.State.Stats.Get(key);
        for (int i = 0; i < 30; i++) g.Tick(1);
        Check(Math.Abs(g.State.Stats.Get(key) - trained - 30) < 1e-6, "while tending, pen time isn't counted twice: " + (g.State.Stats.Get(key) - trained));
        Check(Math.Abs(g.State.OvertimeLeft("husbandry") - overtime) < 1e-9, "tending spends no overtime (it gets none)");
        for (int day = 0; day < 60; day++)
            foreach (var t in Dailies.Generate(g, day))
                Check(!(t.Kind == DailyKind.Train && t.SkillId == "husbandry"), "no Train Husbandry daily: pens would fill it by themselves");
        g.StopAction();
        g.State.Bank.Add("totem_normal", 1);
        Check(g.Equip("totem_normal", EquipSlot.Pocket, out why), "pocket a totem: " + why);
        var stack = Totems.Stack(g.State, EquipSlot.Pocket);
        int charges = stack.Charges;
        double totemXp = g.State.Stats.Get(Stat.TotemXp), xp = g.State.Skill("husbandry").Xp;
        g.Tick(GameRules.PenHarvestSeconds - g.State.PenClock + 1e-6);
        Check(g.State.Skill("husbandry").Xp > xp, "the harvest gives XP");
        Check(g.State.Stats.Get(Stat.TotemXp) == totemXp && stack.Charges == charges, "a pen harvest spends no totem charge, so gets no totem XP");
    }
}
