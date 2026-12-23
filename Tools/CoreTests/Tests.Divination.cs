using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>A Diviner at a level, with this much of every energy in the bank.</summary>
    static Game DivineGame(int level, int energy = 0, int seed = 1)
    {
        var g = NewGame(seed);
        g.State.Skill(Omens.SkillId).Xp = XpTable.XpForLevel(level);
        g.InvalidateStats();
        if (energy > 0) foreach (var e in Surge.Order) g.State.Bank.Add(e, energy);
        return g;
    }

    static NodeDef Omen(OmenKind kind) { return Omens.All(content).Find(n => n.Omen.Kind == kind); }

    /// <summary>Put a charged omen in the game.</summary>
    static NodeDef Charge(Game g, OmenKind kind)
    {
        var n = Omen(kind);
        g.State.OmenLeft[n.Id] = n.Omen.Uses;
        return n;
    }

    static double Draws(Game g, string node) { return g.State.Stats.Get(Stat.NodeActions(node)); }

    static void DivinationWisps()
    {
        var s = content.Skill(Omens.SkillId);
        int wisps = 0;
        var levels = new List<int>();
        foreach (var n in s.Nodes) if (n.Omen == null) { wisps++; levels.Add(n.LevelRequired); }
        levels.Sort();
        Check(wisps == 12 && Omens.All(content).Count == 6, "12 wisps, 6 omens");
        Check(levels[0] == 1 && levels[levels.Count - 1] == 99, "level 1 to 99");
        for (int i = 1; i < levels.Count; i++) Check(levels[i] - levels[i - 1] <= 20, "a new wisp by level " + levels[i]);
        foreach (var e in Surge.Order) Check(s.Nodes.Exists(n => Surge.EnergyOf(n) == e), e + " has a wisp");
        foreach (var o in Omens.All(content))
        {
            NodeDef best = null;
            foreach (var n in s.Nodes) if (n.Omen == null && n.LevelRequired <= o.LevelRequired && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
            double more = o.Xp / o.ActionSeconds / (best.Xp / best.ActionSeconds);
            Check(more > 1.05 && more < 1.35, o.Id + ": a reading pays a little more XP than drawing: " + more);
        }
        Check(Omens.ShortName(Omen(OmenKind.Vein)) == "The Vein" && Omens.ShortName(Omen(OmenKind.Plenty)) == "Plenty" && Omens.ShortName(Omen(OmenKind.Giant)) == "Ill Omen", "short names");
    }

    static void SurgeTurns()
    {
        var g = DivineGame(1);
        string first = g.State.SurgeEnergy;
        var wisp = g.BestWisp(Surge.Vital);
        Check(first == Surge.Vital && g.SurgeBonus(wisp) == 0.5 && Math.Abs(g.ExtraChance(wisp) - 0.5) < 1e-9, "Vital starts, 50% more");
        Check(g.SurgeIn(Surge.Ember) == 4 * 3600 && double.IsInfinity(g.SurgeIn(Surge.Astral)), "Ember next; Astral takes no turn yet");
        g.Tick(4 * 3600 - 1);
        Check(g.State.SurgeEnergy == Surge.Vital, "4 hours");
        g.Tick(1);
        Check(g.State.SurgeEnergy == Surge.Ember && g.SurgeBonus(wisp) == 0 && g.ExtraChance(wisp) == 0, "then Ember's, and Vital is calm");
        g.Tick(8 * 3600);
        Check(g.State.SurgeEnergy == Surge.Vital, "Shade, then Vital again: " + g.State.SurgeEnergy);
        var h = DivineGame(80);
        h.Tick(12 * 3600);
        Check(h.State.SurgeEnergy == Surge.Astral && h.SurgeIn(Surge.Vital) == 4 * 3600, "Astral joins at 80");
        // XP doesn't surge.
        var x = DivineGame(1);
        string why;
        x.StartSkill(Omens.SkillId, "wisp_dew", out why);
        x.Tick(6.001 * 20);
        Check(Math.Abs(x.State.Skill(Omens.SkillId).Xp - 17 * Draws(x, "wisp_dew")) < 1e-6, "no more XP");
        // The gloves add to it.
        var gl = Gloves.For(content, Omens.SkillId);
        x.State.Skill(Omens.SkillId).Xp = XpTable.XpForLevel(99);
        x.State.Bank.Add(ItemIds.Coins, gl.Glove.Cost);
        Check(x.BuyGloves(gl.Id, out why) && x.Equip(gl.Id, out why) && Math.Abs(x.SurgePower - 0.75) < 1e-9, "Diviner's Gloves: 75% " + why);
    }

    static void SurgeFollowed()
    {
        string why;
        Func<bool, int, Game> run = (follow, seed) =>
        {
            var g = DivineGame(45, 0, seed);
            g.StartSkill(Omens.SkillId, "wisp_fern", out why);
            g.SetFollowSurge(follow);
            return g;
        };
        var stay = run(false, 1);
        stay.Tick(5 * 3600);
        Check(((SkillAction)stay.CurrentAction).Node.Id == "wisp_fern", "off: you stay");
        var go = run(true, 1);
        go.Tick(5 * 3600);
        Check(((SkillAction)go.CurrentAction).Node.Id == "wisp_vent", "on: to the best Ember wisp");
        go.Tick(4 * 3600);
        Check(((SkillAction)go.CurrentAction).Node.Id == "wisp_grave", "then the best Shade one");
        // Away and in small steps alike.
        var a = run(true, 7);
        var b = run(true, 7);
        a.Tick(9 * 3600);
        for (int i = 0; i < 9 * 360; i++) b.Tick(10);
        foreach (var e in Surge.Order) Check(a.State.Bank.Count(e) == b.State.Bank.Count(e), e + ": one long tick is many short ones: " + a.State.Bank.Count(e) + ", " + b.State.Bank.Count(e));
        Check(a.State.Bank.Count(Surge.Ember) > 0 && a.State.Bank.Count(Surge.Shade) > 0, "and it drew from each");
        // Ticked while the surge is elsewhere: you go at once. Reading an omen or a queue's wisp isn't touched.
        var t = DivineGame(45, 1000);
        t.Tick(4 * 3600);
        t.StartSkill(Omens.SkillId, "wisp_fern", out why);
        t.SetFollowSurge(true);
        Check(((SkillAction)t.CurrentAction).Node.Id == "wisp_vent", "ticked: at once");
        t.StartSkill(Omens.SkillId, "omen_plenty", out why);
        t.State.SurgeLeft = 1;
        t.Tick(2);
        Check(((SkillAction)t.CurrentAction).Node.Omen != null, "a reading goes on");
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(t.State));
        Check(s.FollowSurge && s.SurgeEnergy == t.State.SurgeEnergy && Math.Abs(s.SurgeLeft - t.State.SurgeLeft) < 1e-6, "saved");
    }

    static void OmensCharge()
    {
        var g = DivineGame(99, 10000);
        string why;
        var plenty = Omen(OmenKind.Plenty);
        NodeDef charged = null;
        g.OmenCharged += n => charged = n;
        Check(g.StartSkill(Omens.SkillId, plenty.Id, out why), "read: " + why);
        g.Tick(g.CrewSeconds(plenty) * 10.01);
        Check(g.OmenReadings(plenty) == 10 && charged == null, "10 readings: " + g.OmenReadings(plenty));
        Check(g.State.Skill(Omens.SkillId).Xp > XpTable.XpForLevel(99), "XP for each");
        var mid = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(mid.OmenReadings(plenty) == 10, "saved half way");
        string stopped = null;
        g.ActionChanged += r => stopped = r;
        g.Tick(3600);
        Check(charged == plenty && g.OmenUsesLeft(plenty) == 1 && g.OmenReadings(plenty) == 0 && Draws(g, plenty.Id) == 40, "charged after 40: " + Draws(g, plenty.Id));
        Check(g.IsIdle && stopped == "Omen of Plenty is waiting to come true", "and it stops: " + stopped);
        Check(g.State.Bank.Count(Surge.Vital) >= 10000 - 120 && g.State.Bank.Count(Surge.Vital) < 10000, "3 Vital a reading");
        Check(g.CanStartSkill(Omens.SkillId, plenty.Id) != null, "one of each");
        Charge(g, OmenKind.Vein);
        Check(g.CanStartSkill(Omens.SkillId, Omen(OmenKind.Beast).Id) == null, "a third may come");
        Charge(g, OmenKind.Unseen);
        Check(g.CanStartSkill(Omens.SkillId, Omen(OmenKind.Beast).Id) == "3 omens are waiting already", "three at once");
        Check(!g.HoldOmen(Omen(OmenKind.Beast).Id, true) && g.HoldOmen(plenty.Id, true) && g.OmenHeld(plenty), "hold one that waits");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(back.OmensWaiting().Count == 3 && back.OmenHeld(plenty) && back.OmenUsesLeft(Omen(OmenKind.Unseen)) == 50, "saved, held too");
        // A foreman draws energy but reads nothing.
        Check(Game.ForemanCanWork(content.Node(Omens.SkillId, "wisp_dew")) && !Game.ForemanCanWork(plenty), "foremen draw, don't read");
        // Content that went away is forgotten.
        g.State.OmenLeft["omen_gone"] = 1;
        g.State.SurgeEnergy = "energy_gone";
        var n2 = new Game(content, g.State, new SystemRng(1));
        Check(!n2.State.OmenLeft.ContainsKey("omen_gone") && n2.State.SurgeEnergy == Surge.Vital, "tidied");
    }

    static void OmensPlentyVein()
    {
        string why;
        // Plenty: one harvest, twice the crop. The same seed without it for comparison; held back, nothing happens.
        long[] got = new long[3];
        for (int i = 0; i < 3; i++)
        {
            var g = NewGame(5);
            g.State.Skill("farming").Xp = XpTable.XpForLevel(20);
            g.State.Bank.Add("potato_seed", 4);
            g.Plant(0, "potato_patch", out why);
            g.Plant(1, "potato_patch", out why);
            g.Tick(100000);
            var omen = i > 0 ? Charge(g, OmenKind.Plenty) : null;
            if (i == 2) g.HoldOmen(omen.Id, true);
            string did = null;
            g.OmenCameTrue += (n, d) => did = d;
            Check(g.Harvest(0, out why), "harvest: " + why);
            got[i] = g.State.Bank.Count("potato");
            if (i == 1)
            {
                Check(did != null && g.OmensWaiting().Count == 0 && g.State.Stats.Get(Stat.OmensTrue) == 1, "came true, once: " + did);
                g.Harvest(1, out why);
                Check(g.State.Bank.Count("potato") < got[1] * 2, "the next harvest is plain");
            }
            if (i == 2) Check(did == null && g.OmensWaiting().Count == 1, "held back");
        }
        Check(got[0] > 0 && got[1] == got[0] * 2 && got[2] == got[0], "double: " + got[0] + ", " + got[1] + ", held " + got[2]);

        // The Vein: ten of the next gem.
        var m = NewGame();
        m.State.Skill("mining").Xp = XpTable.XpForLevel(40);
        Charge(m, OmenKind.Vein);
        m.StartSkill("mining", "rock_copper", out why);
        m.Tick(30);
        Check(m.OmensWaiting().Count == 1, "ore isn't a gem");
        m.StartSkill("mining", "rock_sapphire", out why);
        double one = m.CrewSeconds(content.Node("mining", "rock_sapphire"));
        m.Tick(one * 1.01);
        Check(m.State.Bank.Count("sapphire") >= 10 && m.OmensWaiting().Count == 0, "ten gems: " + m.State.Bank.Count("sapphire"));
        long ten = m.State.Bank.Count("sapphire");
        m.Tick(one);
        Check(m.State.Bank.Count("sapphire") - ten < 10, "then one at a time");
    }

    static void OmensUnseenBeast()
    {
        string why;
        var t = NewGame();
        t.State.Skill("thieving").Xp = XpTable.XpForLevel(65);
        var unseen = Charge(t, OmenKind.Unseen);
        int caught = 0;
        double at = -1;
        t.ActionCompleted += i => { if (i.Failed) { caught++; if (at < 0) at = Draws(t, "npc_knight"); } };
        t.StartSkill("thieving", "npc_knight", out why);
        Check(t.TheftChanceWorn(content.Node("thieving", "npc_knight")) < 0.9, "a knight catches you now and then");
        while (Draws(t, "npc_knight") < 50) t.Tick(1);
        Check(caught == 0 && t.OmenUsesLeft(unseen) == 0, "50 thefts, never caught: " + caught);
        t.Tick(1200);
        Check(caught > 0, "then as before");

        // The Beast: five times the rare finds over 100 of your catches.
        long finds = 0, plain = 0;
        for (int i = 0; i < 40; i++)
            foreach (bool on in new[] { true, false })
            {
                var g = NewGame(100 + i);
                g.State.Skill(Bait.SkillId).Xp = XpTable.XpForLevel(99);
                var beast = on ? Charge(g, OmenKind.Beast) : null;
                g.StartSkill(Bait.SkillId, "beast_leopard", out why);
                if (on) { g.Tick(1); Check(g.OmenUsesLeft(beast) == 100, "nothing yet"); }
                while (Caught(g, "beast_leopard") < 100) g.Tick(60);
                if (on) Check(g.OmenUsesLeft(beast) == 0, "used up after 100");
                if (on) finds += g.State.Bank.Count("ghost_pelt"); else plain += g.State.Bank.Count("ghost_pelt");
            }
        Check(finds > 38 && finds < 80, "about 57 in 4000 catches at 5 times the odds: " + finds);
        Check(plain < 26, "about 11 without: " + plain);
    }

    static void OmenGiant()
    {
        string why;
        Func<bool, Game> fight = on =>
        {
            var g = NewGame(4);
            g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
            g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(80);
            g.State.PlayerHp = PlayerHealth.Max(content, g.State);
            g.State.Bank.Add("iron_sword", 1);
            g.Equip("iron_sword", out why);
            if (on) Charge(g, OmenKind.Giant);
            Check(g.StartCombat("goblin", out why), "fight: " + why);
            return g;
        };
        var a = fight(true);
        var m = content.Monster("goblin");
        string did = null;
        a.OmenCameTrue += (n, d) => did = d;
        var ca = (CombatAction)a.CurrentAction;
        Check(!ca.Giant, "the one already there is plain");
        while (!(ca.Giant && ca.MonsterAlive)) a.Tick(0.1);
        Check(ca.MonsterMaxHp == m.Hitpoints * 5 && ca.MonsterHp > m.Hitpoints * 4, "the next is a giant: " + ca.MonsterHp);
        Check(a.OmensWaiting().Count == 1, "not used up until it falls");
        var loaded = (CombatAction)new Game(content, SaveSync(a), new SystemRng(1)).CurrentAction;
        Check(loaded.Giant && loaded.MonsterMaxHp == m.Hitpoints * 5, "a saved fight keeps it");
        long bones = a.State.Bank.Count("bones");
        int kills = ca.Kills;
        while (ca.Kills == kills) a.Tick(0.1);
        Check(a.State.Bank.Count("bones") - bones >= 50 && did != null && a.OmensWaiting().Count == 0, "50 times the loot: " + (a.State.Bank.Count("bones") - bones) + " bones, " + did);
        Check(ca.LastLoot.FindAll(l => l.ItemId == "bones").Count == 1, "in one pile");
        while (!ca.MonsterAlive) a.Tick(0.1);
        Check(!ca.Giant, "the one after is plain");

        // Away: only one you'd beat.
        var weak = NewGame();
        Charge(weak, OmenKind.Giant);
        Check(!Omens.WouldWin(content, weak.State, content.Monster("elder_drake"), 5), "a drake would beat a beginner");
        Check(Omens.WouldWin(content, fight(true).State, m, 5), "a goblin wouldn't beat a fighter");
        var off = fight(true);
        var r = OfflineProgress.Apply(off, 1800);
        Check(r.OmensTrue.Count == 1 && r.OmensTrue[0].Key.Omen.Kind == OmenKind.Giant && off.OmensWaiting().Count == 0, "came true away, and the report says so");
    }

    static GameState SaveSync(Game g) { g.SyncState(); return SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)); }

    static void OmenStarAndSiphon()
    {
        var d = content.DungeonList[0];
        long[] coins = new long[2];
        for (int i = 0; i < 2; i++)
        {
            var g = NewGame(3);
            g.DevOpenDungeons();
            var star = i == 1 ? Charge(g, OmenKind.Star) : null;
            int told = 0;
            g.OmenCameTrue += (n, did) => told++;
            var run = g.OpenChest(d, false);
            foreach (var l in run.Loot) if (l.ItemId == ItemIds.Coins) coins[i] += l.Count;
            if (i == 1) Check(told == 1 && g.OmenUsesLeft(star) == 0, "the chest opened twice");
        }
        Check(coins[1] > coins[0] * 1.3, "about twice the coins: " + coins[0] + ", " + coins[1]);

        // Siphon: a staff draws half as much again.
        var s = NewGame();
        long before = s.State.Bank.Count(Surge.Shade);
        var loot = new List<ItemStack> { new ItemStack(Surge.Shade, 10), new ItemStack("bones", 3) };
        s.SiphonEnergy(loot);
        Check(s.State.Bank.Count(Surge.Shade) - before == 5 && s.State.Bank.Count("bones") == 0, "5 more Shade, no more bones");
        foreach (var e in Surge.Order)
        {
            int from = 0;
            foreach (var m in content.MonsterList) if (m.Drops.Exists(x => x.ItemId == e)) from++;
            Check(from >= 2, e + " comes from monsters too: " + from);
        }
    }

    /// <summary>Everything at once, away and in small steps: omens charged and coming true give the same.</summary>
    static void OmensAway()
    {
        Func<Game> make = () =>
        {
            var g = DivineGame(60, 5000, 9);
            g.State.Skill("mining").Xp = XpTable.XpForLevel(60);
            g.State.QueueHoursBought = 10;
            g.Enqueue(QueueEntry.Skill(Omens.SkillId, "omen_vein", 30));
            g.Enqueue(QueueEntry.Skill("mining", "rock_emerald", 30));
            g.StartQueue();
            return g;
        };
        var a = make();
        var b = make();
        var r = OfflineProgress.Apply(a, 3600);
        for (int i = 0; i < 3600; i++) b.Tick(1);
        Check(r.OmensCharged.Count == 1 && r.OmensTrue.Count == 1 && r.OmensTrue[0].Value == "9 more Emeralds", "charged, then true: " + (r.OmensTrue.Count > 0 ? r.OmensTrue[0].Value : "no"));
        Check(a.State.Bank.Count("emerald") == b.State.Bank.Count("emerald") && a.State.Bank.Count(Surge.Ember) == b.State.Bank.Count(Surge.Ember),
            "the same as watched: " + a.State.Bank.Count("emerald") + ", " + b.State.Bank.Count("emerald"));
    }
}
