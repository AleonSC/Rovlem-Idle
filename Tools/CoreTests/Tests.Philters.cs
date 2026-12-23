using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>Opens one philter (or potion), with this many more in the bank.</summary>
    static void Drink(Game g, string id, int spare = 0)
    {
        string why;
        g.State.Bank.Add(id, 1 + spare);
        Check(g.UsePotion(id, out why), "drink " + id + ": " + why);
    }

    /// <summary>A strong fighter (sword and plate) at a monster, with a philter open or none.</summary>
    static Game PhilterFight(string philter, string monster, int level = 99, int tier = 6, int seed = 5)
    {
        var g = Fighter(level, tier, seed);
        if (philter != null) Drink(g, philter);
        string why;
        Check(g.StartCombat(monster, out why), "fight " + monster + ": " + why);
        return g;
    }

    static void PhilterContent()
    {
        var want = new[]
        {
            new { Id = "storm_philter", Level = 57, Xp = 317.0, Sells = 299, Doses = 300, Kind = PotionKind.Combat, Words = "Leftover damage from a kill strikes the next monster, for 300 attacks" },
            new { Id = "mist_philter", Level = 64, Xp = 357.0, Sells = 187, Doses = 300, Kind = PotionKind.Combat, Words = "1 in 8 enemy attacks passes through you, for 300 attacks" },
            new { Id = "mirror_philter", Level = 70, Xp = 392.0, Sells = 291, Doses = 200, Kind = PotionKind.Skilling, Words = "Your reflection does every 12th action free, for 200 actions" },
            new { Id = "midas_philter", Level = 77, Xp = 433.0, Sells = 453, Doses = 200, Kind = PotionKind.Skilling, Words = "What you gather also pays 20% of its price in coins, for 200 actions" },
            new { Id = "void_philter", Level = 84, Xp = 474.0, Sells = 666, Doses = 400, Kind = PotionKind.Combat, Words = "Monsters fall at 10% HP, for 400 attacks" },
            new { Id = "star_philter", Level = 92, Xp = 521.0, Sells = 741, Doses = 300, Kind = PotionKind.Skilling, Words = "Pets, wish orbs and rare drops are 25% likelier, for 300 actions" },
        };
        int n = 0;
        foreach (var it in content.ItemList) if (it.Potion != null && it.Potion.Philter) n++;
        Check(n == want.Length, "six philters: " + n);
        foreach (var w in want)
        {
            var it = content.Item(w.Id);
            var made = content.Node(Wells.SkillId, "distill_" + w.Id);
            Check(it.Potion.Philter && it.Potion.Kind == w.Kind && it.Potion.Doses == w.Doses, w.Id + ": kind and doses");
            Check(Potions.Describe(it.Potion) == w.Words, w.Id + " says: " + Potions.Describe(it.Potion));
            Check(made.LevelRequired == w.Level && made.Xp == w.Xp && it.SellValue == w.Sells, w.Id + ": lv " + made.LevelRequired + ", " + made.Xp + " xp, sells " + it.SellValue);
            Check(Math.Abs(made.ActionSeconds - GameRules.PotionSeconds(w.Level)) < 1e-9, w.Id + " takes a potion's time: " + made.ActionSeconds);
            Check(made.Inputs.Count == 2 && made.Inputs[0].Count == 1 && !content.Item(made.Inputs[0].ItemId).Potion.Philter && made.Inputs[1].ItemId.StartsWith("glyph_"), w.Id + ": one potion and glyphs");
        }
        // One is cast, belts it, and sharing the slot loses the potion's own boost.
        var g = ArcanaGame();
        string why;
        g.State.Bank.Add("glowcap_fury", 1);
        g.State.Bank.Add("glyph_void", 4);
        Check(g.StartSkill(Wells.SkillId, "distill_void_philter", out why), "cast it: " + why);
        g.Tick(g.ActionSeconds(content.Node(Wells.SkillId, "distill_void_philter")) + 0.01);
        Check(g.State.Bank.Count("void_philter") >= 1, "one made");
        Check(g.UsePotion("void_philter", out why), "on the belt: " + why);
        Check(Potions.Bonus(content, g.State, PotionEffect.MaxHit) == 0 && Potions.Bonus(content, g.State, PotionEffect.Fell) == 0.10, "it bends a rule and boosts nothing");
    }

    static void StormPhilter()
    {
        // Every kill: what the killing blow had left over is what the next monster starts without.
        var g = PhilterFight("storm_philter", "chicken");
        int max = CombatFormulas.PlayerMaxHit(content, g.State), hp = content.Monster("chicken").Hitpoints;
        int spills = 0, swings = 0, kills = 0;
        long dealt = 0;
        bool fromSpill = false;
        g.CombatHit += h =>
        {
            if (!h.ByPlayer) return;
            dealt += h.Damage;
            if (h.Spill) { spills++; fromSpill = true; Check(h.Hit && !h.Crit && h.Damage > 0 && h.Damage <= Math.Min(hp, 2 * max), "a spill of " + h.Damage); return; }
            fromSpill = false;
            swings++;
        };
        g.MonsterKilled += id => { kills++; };
        double xp = g.State.Skill(SkillIds.Melee).Xp;
        var slot = Potions.Slot(g.State, PotionKind.Combat);
        g.Tick(300);
        Check(max > 3 * hp, "one blow is worth several chickens: " + max);
        Check(spills > 20 && kills > swings, "leftovers kill on their own: " + kills + " kills in " + swings + " swings, " + spills + " spills");
        Check(slot.Doses == content.Item("storm_philter").Potion.Doses - swings, "a spill uses no dose: " + slot.Doses);
        Check(dealt == (long)g.State.Stats.Get(Stat.DamageDealt), "counted as damage dealt");
        Check(dealt >= kills * (long)hp && dealt < (kills + 1) * (long)hp, "every kill still takes a chicken's whole HP");
        Check(g.State.Skill(SkillIds.Melee).Xp > xp, "and pays its XP");
        Check(!fromSpill || spills > 0, "ends either way");

        // Nothing carries without one, or once it runs out.
        var plain = PhilterFight(null, "chicken");
        plain.CombatHit += h => Check(!h.Spill && !h.Fell, "no philter: no spill");
        plain.Tick(60);
        g = PhilterFight("storm_philter", "chicken");
        Potions.Slot(g.State, PotionKind.Combat).Doses = 1;
        int after = 0;
        swings = 0;
        g.CombatHit += h => { if (h.Spill) after++; else if (h.ByPlayer) swings++; if (h.Spill && swings > 1) Check(false, "a spill after the last dose"); };
        g.Tick(60);
        Check(Potions.Slot(g.State, PotionKind.Combat).Doses == 0 && swings > 1, "ran out: " + after + " spills");

        // Your own first hit on a monster the leftover reached is still your first (Ambush gear), and a save between the two keeps it.
        var before = PhilterFight("storm_philter", "troll", 60);
        var ca = (CombatAction)before.CurrentAction;
        int guard = 0;
        ActionSave a = null;
        while (guard++ < 20000 && (a == null || a.Spill <= 0 || a.RespawnTimer <= 0)) { before.Tick(0.1); a = ca.Capture(); }
        Check(a.Spill > 0 && a.RespawnTimer > 0, "a leftover waits for the next troll: " + a.Spill);
        before.SyncState();
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(before.State)), new SystemRng(9));
        int got = 0;
        loaded.CombatHit += h => { if (h.Spill) got = h.Damage; };
        loaded.Tick(a.RespawnTimer + 0.01);
        Check(got == Math.Min(a.Spill, content.Monster("troll").Hitpoints), "saved: " + got + " of " + a.Spill);
        var up = loaded.CurrentAction.Capture();
        Check(up.Spill == got && Math.Abs(up.MonsterHp - (content.Monster("troll").Hitpoints - got)) < 1e-9, "its HP starts lower, and it's remembered as the leftover's");

        // The estimate: no blow wasted.
        var one = Fighter(60, 4);
        double plainKill = CombatFormulas.SecondsPerKill(content, one.State, content.Monster("goblin"));
        Drink(one, "storm_philter");
        Check(CombatFormulas.SecondsPerKill(content, one.State, content.Monster("goblin")) <= plainKill, "estimated no slower");
    }

    static void VoidPhilter()
    {
        var troll = content.Monster("troll");
        int at = Potions.FellAt(content, PhilterFight("void_philter", "troll", 50).State, troll);
        Check(at == troll.Hitpoints / 10, "falls at " + at);
        var g = PhilterFight("void_philter", "troll", 50);
        int kills = 0, fells = 0;
        double hpLeft = troll.Hitpoints;
        g.CombatHit += h =>
        {
            if (!h.ByPlayer) return;
            if (h.Fell) { fells++; Check(h.Damage <= at && h.Damage == (int)hpLeft, "what fell away: " + h.Damage + " of " + hpLeft); }
            hpLeft -= h.Damage;
        };
        g.MonsterKilled += id => { kills++; hpLeft = troll.Hitpoints; };
        double xp = g.State.Skill(SkillIds.Hitpoints).Xp;
        g.Tick(400);
        Check(kills > 3 && fells > 0 && fells <= kills, "felled " + fells + " of " + kills);
        double hp = g.State.Skill(SkillIds.Hitpoints).Xp - xp, done = g.State.Stats.Get(Stat.DamageDealt);
        Check(done == kills * (double)troll.Hitpoints + (troll.Hitpoints - ((CombatAction)g.CurrentAction).MonsterHp) || !((CombatAction)g.CurrentAction).MonsterAlive, "a kill is worth its whole HP: " + done);
        Check(hp > 0, "and its XP");

        // A bleed does it too, and one long tick is many small ones.
        Func<double, int, Game> bleed = (dt, times) =>
        {
            var b = AbilityFight(SkillIds.Melee, "iron_sword", "arrow_wooden", new[] { "melee_rend" }, "troll", 0, new Dictionary<string, int>(), new List<CombatHitInfo>());
            Drink(b, "void_philter");
            for (int i = 0; i < times; i++) b.Tick(dt);
            return b;
        };
        var once = bleed(240, 1);
        var bits = bleed(0.25, 960);
        Check(KillsOf(once, "troll") > 0 && KillsOf(once, "troll") == KillsOf(bits, "troll"), "one tick or many: " + KillsOf(once, "troll") + ", " + KillsOf(bits, "troll"));

        var est = Fighter(50, 4);
        double plain = CombatFormulas.SecondsPerKill(content, est.State, troll);
        Drink(est, "void_philter");
        Check(CombatFormulas.SecondsPerKill(content, est.State, troll) < plain, "estimated faster");
    }

    static void MistPhilter()
    {
        var g = Fighter(50, 3);
        var troll = content.Monster("troll");
        double plain = CombatFormulas.MonsterHitChance(content, g.State, troll), took = CombatFormulas.DamageTakenPerKill(content, g.State, troll);
        Drink(g, "mist_philter");
        Check(Math.Abs(CombatFormulas.MonsterHitChance(content, g.State, troll) - plain * 0.875) < 1e-12, "1 in 8 that would hit doesn't");
        Check(CombatFormulas.DamageTakenPerKill(content, g.State, troll) < took, "and the estimate knows");
    }

    static void MirrorPhilter()
    {
        // 24 actions of yours... the reflection does one more after every 11th: no time, materials, dose or totem charge.
        var g = NewGame();
        var smelt = content.Node("smithing", "smelt_copper");
        g.DevSetLevel("smithing", 99);
        g.State.Bank.Add(smelt.Inputs[0].ItemId, 100000);
        Drink(g, "mirror_philter");
        int yours = 0, mirrored = 0, kept = 0;
        g.ActionCompleted += i =>
        {
            if (i.Mirrored) { mirrored++; Check(yours % 11 == 0 && i.Xp == smelt.Xp && i.Gained.Count > 0 && !i.Preserved && i.Member == 0, "its own go, right after your 11th: " + yours); }
            else { yours++; if (i.Preserved) kept++; }
        };
        string why;
        Check(g.StartSkill("smithing", smelt.Id, out why), "smelt: " + why);
        long ore = g.State.Bank.Count(smelt.Inputs[0].ItemId);
        double seconds = g.ActionSeconds(smelt);
        while (yours < 66) g.Tick(seconds / 2);
        Check(mirrored == 6, "66 of yours, 6 of its: " + mirrored);
        Check(Potions.Slot(g.State, PotionKind.Skilling).Doses == content.Item("mirror_philter").Potion.Doses - yours, "it uses no dose");
        Check(ore - g.State.Bank.Count(smelt.Inputs[0].ItemId) == (yours - kept) * smelt.Inputs[0].Count, "nor ore");
        Check(g.State.Stats.Get(Stat.SkillActions("smithing")) == yours + mirrored, "both count as done");

        // Hired hands neither use it nor get one of their own; quest work leaves it alone; a well isn't overfilled.
        var w = NewGame();
        w.DevSetLevel("woodcutting", 99);
        Drink(w, "mirror_philter");
        w.State.Upgrades["woodcutting_worker2"] = w.State.Upgrades["woodcutting_worker3"] = 1;
        w.InvalidateStats();
        int hands = 0, own = 0, shadow = 0;
        w.ActionCompleted += i => { if (i.Mirrored) shadow++; else if (i.Member > 0) hands++; else own++; };
        w.StartSkill("woodcutting", "tree_normal", out why);
        w.Tick(400);
        Check(hands > own / 2 && shadow == Math.Min(own, 200) / 11, "only yours count: " + own + " yours, " + hands + " theirs, " + shadow + " reflected");
        var cast = ArcanaGame();
        var hydrate = content.Node(Wells.SkillId, "cast_hydrate_plots");
        cast.State.Bank.Add("glyph_water", 5000);
        Drink(cast, "mirror_philter", 5);
        cast.StartSkill(Wells.SkillId, hydrate.Id, out why);
        for (int i = 0; i < 100000 && cast.CurrentAction != null; i++) cast.Tick(1);
        Check(cast.CurrentAction == null && cast.WellHeld(hydrate.Well) <= hydrate.Well.Cap + 1e-6, "a full well stops both");

        // Every kind of work, reflected, for a good while: nothing breaks, nothing goes negative.
        foreach (var s in content.SkillList)
        {
            if (s.Kind == SkillKind.Combat) continue;
            foreach (var n in s.Nodes)
            {
                if (n.Plot || n.Animal || n.QuestId != null || n.Repair > 0) continue;
                var all = NewGame(3);
                all.DevSetLevel(s.Id, 99);
                foreach (var i in all.Inputs(n)) all.State.Bank.Add(i.ItemId, i.Count * 200L);
                Drink(all, "mirror_philter");
                if (!all.StartSkill(s.Id, n.Id, out why)) continue; // hidden or tied to a place: its own tests start it
                int seen = 0;
                all.ActionCompleted += i => { if (i.Mirrored) seen++; };
                for (int k = 0; k < 200 && all.CurrentAction != null && seen == 0; k++) all.Tick(all.ActionSeconds(n));
                Check(seen > 0 || all.CurrentAction == null, n.Id + ": reflected");
            }
        }
    }

    static void MidasAndStarPhilters()
    {
        // Midas: 20% of the price in coins, on average, for you and the hired hands; not on what's made from materials.
        string why;
        var g = NewGame();
        g.DevSetLevel("woodcutting", 99);
        Drink(g, "midas_philter", 50);
        g.State.Upgrades["woodcutting_worker2"] = 1;
        g.InvalidateStats();
        double worth = 0, coins = 0;
        g.ActionCompleted += i => { foreach (var s in i.Gained) if (s.ItemId == ItemIds.Coins) coins += s.Count; else worth += content.Item(s.ItemId).SellValue * (double)s.Count; };
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(6 * 3600);
        Check(worth > 5000 && Math.Abs(coins / worth - 0.20) < 0.01, "a fifth of the price: " + coins + " for " + worth);
        Check(g.State.Bank.Count(ItemIds.Coins) >= coins, "in the bank");
        var smelt = content.Node("smithing", "smelt_copper");
        g = NewGame();
        g.DevSetLevel("smithing", 99);
        g.State.Bank.Add(smelt.Inputs[0].ItemId, 1000);
        Drink(g, "midas_philter");
        int made = 0;
        g.ActionCompleted += i => { made++; Check(!i.Gained.Exists(x => x.ItemId == ItemIds.Coins), "smelting pays nothing"); };
        g.StartSkill("smithing", smelt.Id, out why);
        g.Tick(600);
        Check(made > 10, "smelted " + made);

        // Star: drops under 5% are a quarter likelier, the rest as before; pets and wish orbs too.
        var drops = new List<Drop> { new Drop("log_normal", 1, 1, 1.0), new Drop("feather", 1, 1, 0.5), new Drop("ruby", 1, 1, 0.04) };
        var more = Gloves.Likelier(drops, 0.25, GameRules.HallRareBelow);
        Check(more[0].Chance == 1 && more[1].Chance == 0.5 && Math.Abs(more[2].Chance - 0.05) < 1e-12 && drops[2].Chance == 0.04, "only the rare one");
        // A roll a tenth too high for the plain odds comes up with the philter.
        foreach (var orb in new[] { false, true })
            foreach (var philter in new[] { false, true })
            {
                var rng = new FixedRng { Value = 0.99 };
                var s = new Game(content, GameState.CreateNew("p", "T", T0), rng);
                s.DevSetLevel("mining", 99);
                if (philter) Drink(s, "star_philter");
                Check(s.StartSkill("mining", "rock_copper", out why), "mine: " + why);
                double seconds = s.ActionSeconds(content.Node("mining", "rock_copper"));
                rng.Value = 1.1 * (orb ? Game.WishOrbChance(seconds) : PetChance.PerAction(seconds));
                s.Tick(seconds + 0.001);
                bool found = orb ? s.State.Stats.Get(Stat.WishOrbsFound) > 0 : s.State.Pets.ContainsKey(content.PetForSkill("mining").Id);
                Check(found == philter, (orb ? "wish orb" : "pet") + (philter ? " found with it" : " not found without"));
            }
        g = NewGame();
        Drink(g, "star_philter");
        foreach (var n in content.Skill("mining").Nodes)
        {
            var now = g.QueueDrops(new QueueEntry { SkillId = "mining", NodeId = n.Id });
            for (int i = 0; i < n.Outputs.Count; i++)
                if (n.Outputs[i].OneOf == null && n.Outputs[i].Chance < GameRules.HallRareBelow)
                    Check(now.Exists(d => d.ItemId == n.Outputs[i].ItemId && Math.Abs(d.Chance - n.Outputs[i].Chance * 1.25) < 1e-9), n.Id + ": the queue knows of " + n.Outputs[i].ItemId);
        }
    }

    static double KillsOf(Game g, string monster) { return g.State.Stats.Get(Stat.Kills(monster)); }

    /// <summary>One long tick (offline) gives what many short ones do, for each philter.</summary>
    static void PhiltersOffline()
    {
        string why;
        foreach (var id in new[] { "storm_philter", "mist_philter", "void_philter" })
        {
            var once = PhilterFight(id, "goblin", 60, 4, 11);
            var many = PhilterFight(id, "goblin", 60, 4, 11);
            once.Tick(300);
            for (int i = 0; i < 1200; i++) many.Tick(0.25);
            Check(KillsOf(once, "goblin") > 10 && KillsOf(once, "goblin") == KillsOf(many, "goblin")
                && Potions.Slot(once.State, PotionKind.Combat).Doses == Potions.Slot(many.State, PotionKind.Combat).Doses, id + ": " + KillsOf(once, "goblin") + " kills and " + KillsOf(many, "goblin"));
        }
        foreach (var id in new[] { "mirror_philter", "midas_philter", "star_philter" })
        {
            var games = new Game[2];
            for (int k = 0; k < 2; k++)
            {
                var g = games[k] = NewGame(11);
                g.DevSetLevel("woodcutting", 99);
                Drink(g, id);
                Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
                if (k == 0) g.Tick(300); else for (int i = 0; i < 1200; i++) g.Tick(0.25);
            }
            Check(games[0].State.Bank.Count("log_normal") == games[1].State.Bank.Count("log_normal") && games[0].State.Bank.Count(ItemIds.Coins) == games[1].State.Bank.Count(ItemIds.Coins),
                id + ": the same logs and coins");
        }
        // Loading halfway through a bottle doesn't lose your place towards the reflection's turn.
        var m = NewGame(4);
        m.DevSetLevel("woodcutting", 99);
        Drink(m, "mirror_philter");
        m.StartSkill("woodcutting", "tree_normal", out why);
        int own = 0;
        m.ActionCompleted += i => { if (!i.Mirrored) own++; };
        while (own < 7) m.Tick(0.2);
        m.SyncState();
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(m.State)), new SystemRng(4));
        int first = -1;
        own = 7;
        back.ActionCompleted += i => { if (!i.Mirrored) own++; else if (first < 0) first = own; };
        while (first < 0 && own < 40) back.Tick(0.2);
        Check(first == 11, "after your 11th, 4 of them since loading: " + first);
    }
}
