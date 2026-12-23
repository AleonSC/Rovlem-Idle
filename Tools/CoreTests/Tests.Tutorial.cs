using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>A brand-new profile (through ProfileManager, as the game makes one): the tutorial running, its offer
    /// accepted unless <paramref name="accept"/> is false.</summary>
    static Game TutorialGame(int seed = 1, bool accept = true)
    {
        var pm = new ProfileManager(new MemorySaveStorage(), content, new FakeClock(T0));
        var g = new Game(content, pm.Create("New"), new SystemRng(seed));
        if (accept) g.AcceptTutorial();
        return g;
    }

    static void TutorialOffer()
    {
        var g = TutorialGame(1, false);
        var t = g.State.Tutorial;
        Check(Tutorial.Active(g.State) && Tutorial.OfferDue(content, g.State) && !Tutorial.DialogDue(content, g.State),
            "a new profile: Hale's offer first, not step 1's dialog");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(!back.Tutorial.Accepted && Tutorial.OfferDue(content, back), "the offer survives a reload");
        var d = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(g.State));
        ((Dictionary<string, object>)d["tutorial"]).Remove("accepted");
        Check(SaveSerializer.FromJson(Lemrov.Util.Json.Write(d, false, null)).Tutorial.Accepted, "a save from before the offer loads accepted");
        g.AcceptTutorial();
        Check(t.Accepted && !Tutorial.OfferDue(content, g.State) && Tutorial.DialogDue(content, g.State) && t.Step == 0, "accepted: step 1's dialog is due");

        var no = TutorialGame(2, false);
        long coins = no.State.Bank.Count(ItemIds.Coins);
        no.SkipTutorial(); // Decline
        Check(!Tutorial.Active(no.State) && !Tutorial.OfferDue(content, no.State) && no.State.Tutorial.Skipped, "declined: no tutorial, no offer");
        Check(no.State.Bank.Count(ItemIds.Coins) == coins && Tutorial.Reached(content, no.State, "mining"), "nothing paid, everything open");

        long total = 0;
        foreach (var st in content.Tutorial.Steps) total += st.Coins;
        Check(Tutorial.TotalCoins(content) == total && total > 0, "total coins: " + total);
        Check(total == 1000 && content.Tutorial.Steps[content.Tutorial.Steps.Count - 1].Coins == 400, "1,000 coins, 400 of them for finishing: " + total);
        Check(content.Tutorial.Keeps.Exists(i => i.ItemId == "shrimp" && i.Count == 9) && content.Tutorial.Keeps.Exists(i => i.ItemId == Burning.ItemId && i.Count == 1),
            "the offer lists what the work leaves: 9 Shrimp, 1 Burnt Food");
    }

    /// <summary>The player collects only what a step needs (the job stops, extra drops are cut), the first shrimp
    /// burns and the rest don't, and Mining and Smithing hide what First Day doesn't use.</summary>
    static void TutorialCollectOnly()
    {
        string why;
        for (int seed = 1; seed <= 5; seed++)
        {
            var g = TutorialGame(seed);
            g.TutorialContinue();
            Check(g.StartSkill("woodcutting", "tree_normal", out why), why);
            for (int i = 0; i < 600 && !g.IsIdle; i++) g.Tick(5);
            Check(g.IsIdle && g.State.Bank.Count("log_normal") == 10, "logs: the job stops at exactly 10: " + g.State.Bank.Count("log_normal"));
            Check(!g.StartSkill("woodcutting", "tree_normal", out why) && why != null, "the tree can't be worked again before the hand-in");
            Check(g.StartSkill("woodcutting", "tree_oak", out why) || why != null, "other nodes follow their own rules");

            // On to the food step.
            g.StopAction();
            while (g.State.Tutorial.Step < 3) g.DevTutorialStep();
            g.TutorialContinue();
            Check(g.StartSkill("fishing", "spot_shrimp", out why), why);
            for (int i = 0; i < 2000 && !g.IsIdle; i++) g.Tick(5);
            Check(g.State.Bank.Count("raw_shrimp") == 10, "shrimp: exactly 10 caught: " + g.State.Bank.Count("raw_shrimp"));
            Check(g.StartSkill("cooking", "cook_shrimp", out why), why);
            long burnt0 = g.State.Bank.Count(Burning.ItemId);
            for (int i = 0; i < 20 && g.State.Bank.Count("shrimp") + g.State.Bank.Count(Burning.ItemId) == burnt0; i++) g.Tick(0.25);
            Check(g.State.Bank.Count(Burning.ItemId) == burnt0 + 1 && g.State.Bank.Count("shrimp") == 0, "the first shrimp burns");
            for (int i = 0; i < 600 && !g.IsIdle; i++) g.Tick(5);
            Check(g.State.Bank.Count("shrimp") == 9 && g.State.Bank.Count(Burning.ItemId) == burnt0 + 1 && g.State.Bank.Count("raw_shrimp") == 0,
                "the rest cook clean: 9 shrimp, 1 burnt: " + g.State.Bank.Count("shrimp"));
            Check(Tutorial.StepMet(content, g.State), "ten cooks: hand it in");
            g.TutorialContinue();
            Check(Tutorial.ForcedBurn(content, g.State, content.Node("cooking", "cook_shrimp")) == null, "after the step: burning as usual");
        }
        var t = TutorialGame();
        Check(Tutorial.HidesNode(content, t.State, "rock_tin") && Tutorial.HidesNode(content, t.State, "rock_clay") && Tutorial.HidesNode(content, t.State, "smith_copper_sword")
            && !Tutorial.HidesNode(content, t.State, "rock_copper"), "tutorial: tin, clay and the copper sword hidden");
        t.SkipTutorial();
        Check(!Tutorial.HidesNode(content, t.State, "rock_tin"), "after it: everything shows");
    }

    /// <summary>Idle a node until the tutorial's step moves on (or a time limit). With <paramref name="step"/> past the
    /// current one, the step is handed in to Hale once its goals are met, after checking it waited for that.</summary>
    static void WorkUntilStep(Game g, string skillId, string nodeId, int step)
    {
        string why;
        g.StopAction(); // the last step's job is still running
        int from = g.State.Tutorial.Step;
        for (int i = 0; i < 600 && !Tutorial.StepMet(content, g.State); i++)
        {
            if (g.IsIdle && Tutorial.NodeFull(content, g.State, content.Node(skillId, nodeId)) != null) break; // this goal's done
            if (g.IsIdle) Check(g.StartSkill(skillId, nodeId, out why), "start " + nodeId + ": " + why);
            g.Tick(5);
        }
        if (step != from + 1 || !Tutorial.StepMet(content, g.State)) return;
        g.Tick(60);
        Check(g.State.Tutorial.Step == from, "goals met: the step waits for Hale");
        g.TutorialContinue();
    }

    static void TutorialPlaythrough()
    {
        var def = content.Tutorial;
        var g = TutorialGame();
        var t = g.State.Tutorial;
        int ready = 0;
        g.TutorialStepReady += st => ready++;
        Check(Tutorial.Active(g.State) && t.Step == 0 && Tutorial.DialogDue(content, g.State), "a new profile starts the tutorial with Hale's dialog");
        Check(Tutorial.Reached(content, g.State, Tutorial.Bank) && Tutorial.Reached(content, g.State, "woodcutting"), "Bank and Woodcutting show");
        Check(!Tutorial.Reached(content, g.State, "mining") && !Tutorial.Reached(content, g.State, Tutorial.Shop)
            && !Tutorial.Reached(content, g.State, Tutorial.Combat), "the rest waits");
        Check(Tips.Due(content, g.State) == null, "no tips while Hale talks");

        g.TutorialContinue();
        Check(!Tutorial.DialogDue(content, g.State) && t.Step == 0, "Let's go: dialog seen, still on the logs (a goal step)");
        Check(Tutorial.Wants(content, g.State, "tree_normal", null), "the Normal Tree is the one it wants");
        long coins0 = g.State.Bank.Count(ItemIds.Coins);
        WorkUntilStep(g, "woodcutting", "tree_normal", 1);
        Check(t.Step == 1 && Tutorial.Reached(content, g.State, "mining") && Tutorial.DialogDue(content, g.State), "10 logs: on to Mining, its dialog due");
        Check(g.State.Bank.Count(ItemIds.Coins) == coins0 + def.Steps[0].Coins, "step coins paid");
        Check(!Tutorial.Wants(content, g.State, "tree_normal", null), "the tree's tag goes");

        g.TutorialContinue();
        Check(def.Steps[1].Goals.Count == 1, "the ore step asks for copper only");
        WorkUntilStep(g, "mining", "rock_copper", 2);
        Check(t.Step == 2 && Tutorial.Reached(content, g.State, "smithing"), "copper ore: Smithing opens");

        WorkUntilStep(g, "smithing", "smelt_copper", 3);
        Check(t.Step == 3 && Tutorial.Reached(content, g.State, "fishing") && Tutorial.Reached(content, g.State, "cooking"), "bars: Fishing and Cooking");
        WorkUntilStep(g, "fishing", "spot_shrimp", 99); // fishing alone doesn't finish it
        Check(t.Step == 3 && Tutorial.GoalDone(content, g.State, 0) >= 5 && Tutorial.GoalDone(content, g.State, 1) == 0, "one goal met, one to go");
        g.StopAction();
        WorkUntilStep(g, "cooking", "cook_shrimp", 4);
        Check(t.Step == 4 && Tutorial.Reached(content, g.State, Tutorial.Combat) && Tutorial.Reached(content, g.State, SkillIds.Melee), "shrimp: Combat and its skills");
        Check(g.State.Bank.Count("shrimp") == 9 && g.State.Bank.Count(Burning.ItemId) == 1, "nine shrimp and one burnt");

        // The sword: shown only now, and only one can be made.
        Check(!Tutorial.HidesNode(content, g.State, "smith_copper_sword"), "the sword step shows the copper sword");
        WorkUntilStep(g, "smithing", "smith_copper_sword", 5);
        Check(t.Step == 5 && g.State.Bank.Count("copper_sword") == 1 && g.State.Bank.Count("bar_copper") == 4, "one sword, four bars left: "
            + g.State.Bank.Count("copper_sword") + " / " + g.State.Bank.Count("bar_copper"));
        Check(Tutorial.HidesNode(content, g.State, "smith_copper_sword"), "handed in: the sword hides again");

        string why;
        g.StopAction();
        Check(Tutorial.Wants(content, g.State, null, "straw_dummy"), "the dummy is the one it wants");
        Check(Tutorial.ShowsMonster(content, g.State, "straw_dummy") && !Tutorial.ShowsMonster(content, g.State, "wooden_dummy"),
            "dummy step: only the Straw Dummy shows");
        for (int i = 0; i < 200 && !Tutorial.StepMet(content, g.State); i++)
        {
            if (g.IsIdle) Check(g.StartCombat("straw_dummy", out why), "fight: " + why);
            g.Tick(5);
        }
        Check(t.Step == 5 && !Tutorial.Wants(content, g.State, null, "straw_dummy"), "three dummies: waiting for Hale, the tag gone");
        Check(!Tutorial.ShowsMonster(content, g.State, "wooden_dummy"), "waiting for Hale: still only the Straw Dummy");
        g.TutorialContinue();
        Check(t.Step == 6 && Tutorial.Reached(content, g.State, Tutorial.Shop), "three dummies: the Shop opens");
        Check(Tutorial.ShowsMonster(content, g.State, "wooden_dummy"), "handed in: every monster shows");
        g.StopAction();
        g.SellItem("log_normal", 1);
        g.Tick(1.5);
        Check(t.Step == 6 && Tutorial.StepMet(content, g.State), "a sale: hand it in");
        g.TutorialContinue();
        Check(t.Step == 7 && Tutorial.Reached(content, g.State, "husbandry") && Tutorial.Wants(content, g.State, "hen", null), "a sale: Husbandry opens, the hen wanted");
        Check(g.BuySupply("hen", 1, out why), "buy a hen: " + why);
        Check(g.PlaceAnimal(0, "hen", out why), "place the hen: " + why);
        Check(!Tutorial.StepMet(content, g.State) && Tutorial.GoalDone(content, g.State, 0) == 1, "a hen: one goal of two");
        Check(g.StartTending(0, CareKind.Play, out why), "tend: play: " + why);
        for (int i = 0; i < 60 && !Tutorial.StepMet(content, g.State); i++) g.Tick(1);
        g.StopAction();
        Check(t.Step == 7 && Tutorial.StepMet(content, g.State), "played and groomed: hand it in");
        g.TutorialContinue();
        Check(t.Step == 8 && !t.Done && Tutorial.Current(content, g.State).IsTalk, "the hen: the farewell waits");
        g.Tick(3600);
        Check(t.Step == 8, "a Talk step never finishes by itself");
        Check(ready == 8, "each goal step announced ready once: " + ready);
        long before = g.State.Bank.Count(ItemIds.Coins);
        g.TutorialContinue();
        Check(t.Done && !t.Skipped && !Tutorial.Active(g.State) && !Tutorial.DialogDue(content, g.State), "farewell: done");
        Check(g.State.Bank.Count(ItemIds.Coins) == before + def.Steps[8].Coins, "the farewell pays");
        long paid = 0;
        foreach (var s in def.Steps) paid += s.Coins;
        Check(g.State.Stats.Get(Stat.CoinsFromTutorial) == paid, "every step's coins counted");
        Check(Tutorial.Reached(content, g.State, "herblore") && Tutorial.Reached(content, g.State, Tutorial.Daily), "everything shows now");
        Check(!Tutorial.Reached(content, g.State, Tutorial.Pets) && !Tutorial.Reached(content, g.State, Tutorial.Achievements) || g.State.Achievements.Count > 0,
            "Pets waits for a pet, Achievements for one unlocked");
    }

    static void TutorialSkip()
    {
        var g = TutorialGame();
        long coins = g.State.Bank.Count(ItemIds.Coins);
        g.SkipTutorial();
        var t = g.State.Tutorial;
        Check(t.Done && t.Skipped && !Tutorial.DialogDue(content, g.State) && Tutorial.Current(content, g.State) == null, "skipped: over, no dialog");
        Check(g.State.Bank.Count(ItemIds.Coins) == coins, "no rewards for skipping");
        foreach (var sk in content.SkillList)
            Check(Tutorial.Reached(content, g.State, sk.Id) == (sk.Id != SkillIds.Slayer), sk.Id + " shows after skipping (Slayer once there is something to hunt)");
        Check(Tutorial.Reached(content, g.State, Tutorial.Shop) && Tutorial.Reached(content, g.State, Tutorial.Combat), "Shop and Combat show");
        Check(Tutorial.Reached(content, g.State, SkillIds.Questing), "Quests show before one can be started");
        g.DevGive("log_normal", 50);
        g.Tick(2);
        Check(g.State.Stats.Get(Stat.CoinsFromTutorial) == 0, "nothing pays later either");
        g.TutorialContinue();
        Check(t.Done && t.Skipped, "Continue after a skip does nothing");

        // Dev tools: start over, and skip a step without doing it.
        g.DevRestartTutorial();
        Check(Tutorial.Active(g.State) && t.Step == 0 && !t.Skipped && !Tutorial.Reached(content, g.State, "mining"), "restart: back to the logs, Mining hidden");
        Check(Tutorial.OfferDue(content, g.State), "restart: Hale offers it again");
        g.AcceptTutorial();
        g.DevTutorialStep();
        Check(t.Step == 1 && Tutorial.Reached(content, g.State, "mining") && Tutorial.DialogDue(content, g.State), "next step: on to Mining");
    }

    static void TutorialSaveAndOffline()
    {
        var g = TutorialGame();
        g.TutorialContinue();
        string why;
        Check(g.StartSkill("woodcutting", "tree_normal", out why), why);
        g.Tick(9); // a few logs
        long done = Tutorial.GoalDone(content, g.State, 0);
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var t = back.Tutorial;
        Check(!t.Done && t.Step == 0 && t.Seen == 0 && t.Revealed.SetEquals(g.State.Tutorial.Revealed), "round trip keeps the step and what's open");
        Check(Tutorial.GoalDone(content, back, 0) == done && done > 0, "and the goal's progress");

        // Offline: the logs finish while away, through the same tick as play.
        var g2 = new Game(content, back, new SystemRng(2));
        var report = OfflineProgress.Apply(g2, 3600);
        Check(report != null && g2.State.Tutorial.Step == 0 && Tutorial.StepMet(content, g2.State), "offline: the logs are done, waiting for Hale");
        int ready = 0;
        g2.TutorialStepReady += st => ready++;
        g2.Tick(2);
        g2.Tick(2);
        Check(ready == 0, "ready was announced during the catch-up, not again");
        g2.TutorialContinue();
        Check(g2.State.Tutorial.Step == 1 && Tutorial.DialogDue(content, g2.State), "handed in: Mining's dialog waits for the player");

        // A profile from before the tutorial loads finished, every tip already seen.
        var old = NewGame();
        var dict = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(old.State));
        dict.Remove("tutorial");
        old.State.Pets["pet_mining"] = new PetRecord();
        var loaded = SaveSerializer.FromJson(Lemrov.Util.Json.Write(dict, false, null));
        Check(loaded.Tutorial.Done && !Tutorial.Active(loaded) && !Tutorial.DialogDue(content, loaded), "an old save: no tutorial");
        Check(loaded.Tutorial.TipsSeen.Count == Tips.All.Count, "and no tips");
        Check(Tutorial.Reached(content, loaded, "mining") && Tutorial.Reached(content, loaded, Tutorial.Shop), "everything it had shows");

        // A save from before the "pen" step (order 1): on the farewell, it stays on the farewell.
        var mid = TutorialGame();
        mid.State.Tutorial.Step = 6;
        mid.State.Tutorial.Seen = 6;
        var md = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(mid.State));
        ((Dictionary<string, object>)md["tutorial"]).Remove("order");
        var m = SaveSerializer.FromJson(Lemrov.Util.Json.Write(md, false, null)).Tutorial;
        Check(m.Step == 8 && m.Seen == 8 && content.Tutorial.Steps[m.Step].IsTalk, "an order-1 save on the farewell stays on it: " + m.Step);
        mid.State.Tutorial.Step = 5;
        mid.State.Tutorial.Seen = 4;
        md = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(mid.State));
        ((Dictionary<string, object>)md["tutorial"]).Remove("order");
        m = SaveSerializer.FromJson(Lemrov.Util.Json.Write(md, false, null)).Tutorial;
        Check(m.Step == 6 && m.Seen == 5, "an order-1 save on the fight: moved past the new sword step");
        md = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(mid.State));
        ((Dictionary<string, object>)md["tutorial"]).Remove("order");
        mid.State.Tutorial.Step = 3;
        md = Lemrov.Util.Json.ParseObject(SaveSerializer.ToJson(mid.State));
        ((Dictionary<string, object>)md["tutorial"])["order"] = 2L;
        m = SaveSerializer.FromJson(Lemrov.Util.Json.Write(md, false, null)).Tutorial;
        Check(m.Step == 3 && m.Seen == 5, "an order-2 save: steps before the sword don't move, those from it do");
        mid.State.Tutorial.Step = 5;
        m = SaveSerializer.FromJson(SaveSerializer.ToJson(mid.State)).Tutorial;
        Check(m.Step == 5, "a current save isn't remapped");
    }

    static void TutorialTips()
    {
        var g = NewGame(); // no tutorial (as an old save, minus the seen tips)
        Check(Tips.Due(content, g.State) == null, "nothing due at first");
        Tips.MarkSeen(g.State, Tips.ClickSpeed);
        g.State.Stats.Add(Stat.Deaths, 1);
        var tip = Tips.Due(content, g.State);
        Check(tip != null && tip.Id == Tips.Death, "a death: its tip");
        Check(Tips.MarkSeen(g.State, tip.Id) && !Tips.MarkSeen(g.State, tip.Id), "marked once");
        Check(Tips.Due(content, g.State) == null, "seen: not again");
        g.State.Pets["pet_mining"] = new PetRecord();
        Check(Tips.Due(content, g.State).Id == Tips.Pets && Tutorial.Reached(content, g.State, Tutorial.Pets), "a pet: its tip, and Pets shows");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.Tutorial.TipsSeen.Contains(Tips.Death) && !back.Tutorial.TipsSeen.Contains(Tips.Pets), "seen tips are saved");
        foreach (var t in Tips.All)
            Check(!string.IsNullOrEmpty(t.Title) && !string.IsNullOrEmpty(t.Body) && (t.WikiKind == null) == (t.WikiId == null), t.Id + ": tip needs a title and text");
        foreach (var t in Tips.All) // the key words, in red ink: at least one pair of tags, each closed
            Check(System.Text.RegularExpressions.Regex.IsMatch(t.Body, "^([^<>]*<b>[^<>]+</b>)+[^<>]*$"), t.Id + ": tip needs its key words in <b></b>");

        var chop = TutorialGame();
        chop.TutorialContinue();
        Check(Tips.Due(content, chop.State) == null, "tutorial, nothing started: no tip");
        string why; Check(chop.StartSkill("woodcutting", "tree_normal", out why), "start chopping: " + why);
        Check(Tips.Due(content, chop.State) != null && Tips.Due(content, chop.State).Id == Tips.ClickSpeed, "chopping the first tree: the click tip");

        var fresh = TutorialGame();
        Tips.MarkSeen(fresh.State, Tips.ClickSpeed);
        fresh.State.Stats.Add(Stat.Deaths, 1);
        fresh.State.Pets["pet_mining"] = new PetRecord();
        Check(Tips.Due(content, fresh.State).Id == Tips.Death, "during the tutorial only the death tip shows");
    }
}

static partial class Tests
{
    /// <summary>The guide points at one thing: the first open goal's card, then the next, none once all are met.</summary>
    static void TutorialGuide()
    {
        var g = TutorialGame();
        g.TutorialContinue();
        Check(Tutorial.NextGoal(content, g.State) == 0 && Tutorial.Guides(content, g.State, "tree_normal", null), "step 1: the Normal Tree");
        Check(Tutorial.GoalPlace(Tutorial.Current(content, g.State), Tutorial.Current(content, g.State).Goals[0]) == "woodcutting", "worked in Woodcutting");
        WorkUntilStep(g, "woodcutting", "tree_normal", 1);
        g.TutorialContinue();
        Check(Tutorial.Guides(content, g.State, "rock_copper", null), "step 2: copper glows");
        Check(Tutorial.GuidedBuy(content, g.State) == null && !Tutorial.GuidesCare(content, g.State), "mining: no buy, no care");
        WorkUntilStep(g, "mining", "rock_copper", 2);
        WorkUntilStep(g, "smithing", "smelt_copper", 3);
        g.TutorialContinue();
        Check(Tutorial.Guides(content, g.State, "spot_shrimp", null) && !Tutorial.Guides(content, g.State, "cook_shrimp", null)
            && Tutorial.Wants(content, g.State, "cook_shrimp", null), "food step: fishing glows, cooking only tagged");
        WorkUntilStep(g, "fishing", "spot_shrimp", 99);
        Check(Tutorial.NextGoal(content, g.State) == 1 && Tutorial.Guides(content, g.State, "cook_shrimp", null)
            && !Tutorial.Guides(content, g.State, "spot_shrimp", null), "shrimp caught: the guide moves to cooking");
        g.StopAction();
        WorkUntilStep(g, "cooking", "cook_shrimp", 99);
        Check(Tutorial.StepMet(content, g.State) && Tutorial.NextGoal(content, g.State) == -1
            && !Tutorial.Guides(content, g.State, "cook_shrimp", null), "all met: no card (the tracker: talk to Hale)");
        Check(!Tutorial.GuidesSale(content, g.State), "not a sale");
        var sell = content.Tutorial.Steps.Find(s => s.Id == "sell");
        Check(Tutorial.GoalPlace(sell, sell.Goals[0]) == Tutorial.Shop, "the sale is in the Shop");
        var fight = content.Tutorial.Steps.Find(s => s.Id == "fight");
        Check(Tutorial.GoalPlace(fight, fight.Goals[0]) == Tutorial.Combat, "dummies are in Combat");
        var pen = content.Tutorial.Steps.Find(s => s.Id == "pen");
        Check(Tutorial.GoalPlace(pen, pen.Goals[0]) == Tutorial.Shop && Tutorial.GoalPlace(pen, pen.Goals[1]) == "husbandry",
            "the hen: bought in the Shop, tended in Husbandry");
        g.DevTutorialStep(); g.DevTutorialStep(); g.DevTutorialStep(); g.DevTutorialStep();
        Check(Tutorial.Current(content, g.State) == pen, "dev steps reach the pen: " + Tutorial.Current(content, g.State).Id);
        g.MarkTutorialSeen();
        Check(Tutorial.GuidedBuy(content, g.State) == "hen" && !Tutorial.GuidesCare(content, g.State), "pen step: buy a hen first");
        g.State.Stats.Add(Stat.ItemGained("hen"), 1);
        Check(Tutorial.GuidedBuy(content, g.State) == null && Tutorial.GuidesCare(content, g.State), "bought: now tend her");
        g.SkipTutorial();
        Check(Tutorial.NextGoal(content, g.State) == -1, "skipped: nothing to point at");
    }
}

static partial class Tests
{
    static void UiTourOffer()
    {
        var g = TutorialGame();
        Check(!UiTour.OfferDue(g.State), "no tour offer while First Day runs");
        for (int i = 0; i < 50 && Tutorial.Active(g.State); i++) g.DevTutorialStep();
        Check(!Tutorial.Active(g.State) && UiTour.OfferDue(g.State), "First Day finished: the tour is offered");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(UiTour.OfferDue(back), "the waiting offer survives a reload");
        Check(Tips.Due(content, g.State) == null || Tips.Due(content, g.State).Id != UiTour.Pending, "the offer is not a tip");
        UiTour.Offered(g.State);
        Check(!UiTour.OfferDue(g.State), "offered once, not again");
        Check(!UiTour.OfferDue(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State))), "and not after a reload");

        var skip = TutorialGame();
        skip.SkipTutorial();
        Check(UiTour.OfferDue(skip.State), "skipping First Day: the tour is offered too");
        var declined = TutorialGame(1, false);
        declined.SkipTutorial();
        Check(UiTour.OfferDue(declined.State), "declining First Day: the tour is offered too");
        Check(UiTour.Steps.Count == 3, "three stops");
    }
}
