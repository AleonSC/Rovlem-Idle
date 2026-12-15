using System;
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
        Check(g.AnimalNeed(0, Need.Fed) > fed + GameRules.TendAmount * 0.9 && g.AnimalNeed(0, Need.Fed) < fed + GameRules.TendAmount, "Fed rises a little an action: " + g.AnimalNeed(0, Need.Fed));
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

    static void PensHarvest()
    {
        Game g; NodeDef hen;
        PenHen(out g, out hen);
        string why;
        g.PlaceAnimal(0, hen.Id, out why);
        // Needs fall: Fed empties in 4 hours.
        double fed = g.AnimalNeed(0, Need.Fed);
        g.Tick(360);
        Check(Math.Abs(fed - g.AnimalNeed(0, Need.Fed) - 360 * 100.0 / (GameRules.NeedEmptyHours[0] * 3600)) < 1e-6, "Fed falls over 4 hours");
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
        h.Tick(9 * 3600);
        before = h.State.Bank.Count("feather");
        h.Tick(GameRules.PenHarvestSeconds);
        Check(h.PenHappiness(0) == 0 && h.State.Bank.Count("feather") == before, "neglected animals give nothing");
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
}
