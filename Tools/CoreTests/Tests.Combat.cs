using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void CombatIdle()
    {
        var g = NewGame(7);
        int kills = 0, hits = 0;
        g.MonsterKilled += m => kills++;
        g.CombatHit += h => { if (h.ByPlayer && h.Hit) hits++; };
        g.State.Bank.Add("shrimp", 500); // no HP regen: a level 1 fighter needs food for chickens
        g.SetFood("shrimp");
        string why;
        double xp0 = g.State.Skill(SkillIds.Melee).Xp + g.State.Skill(SkillIds.Hitpoints).Xp;
        Check(g.StartCombat("chicken", out why), "start combat");
        g.Tick(600);
        var ca = (CombatAction)g.CurrentAction;
        double partial = ca.MonsterAlive ? ca.Monster.Hitpoints - ca.MonsterHp : 0;
        double gained = g.State.Skill(SkillIds.Melee).Xp + g.State.Skill(SkillIds.Hitpoints).Xp - xp0;
        double expect = kills * CombatFormulas.XpPerKill(ca.Monster)
                        + partial * (CombatFormulas.StyleXpPerDamage + CombatFormulas.HitpointsXpPerDamage);
        Check(Math.Abs(gained - expect) < 1e-6, "XpPerKill matches xp gained: " + gained + " vs " + expect);
        Check(kills > 10, "kills in 10 min: " + kills);
        // Feathers: 60% for 3-7 (3 a kill on average); allow for an unlucky seed.
        Check(g.State.Bank.Count("feather") >= kills * 1.25 && g.State.Bank.Count("bones") == kills, "loot per kill");
        Check(g.State.Skill(SkillIds.Melee).Xp > 0, "melee xp");
        Check(g.State.Skill(SkillIds.Hitpoints).Xp > 0, "hitpoints xp");
        Check(!g.IsIdle, "still fighting chickens");
    }

    static void AreasOpenInOrder()
    {
        // A new player starts in the Training Yard; the outskirts are locked.
        var g = new Game(content, GameState.CreateNew("p", "T", T0), new SystemRng(4));
        string why;
        Check(Areas.IsOpen(g.State, content.Area("training_yard")) && !Areas.IsOpen(g.State, content.Area("town_outskirts")), "only the yard is open");
        Check(!g.StartCombat("chicken", out why) && why.Contains("Lemrov Outskirts is locked") && why.Contains("defeat 20 enemies in the Training Yard (0/20)"), "chicken locked: " + why);
        Check(g.QueueProblem(QueueEntry.DefaultFor(content.Monster("chicken"))) != null, "queue warns about a locked area");
        Check(g.StartCombat("straw_dummy", out why), "dummies are open: " + why);
        Check(content.Monster("straw_dummy").MaxHit < content.Monster("chicken").MaxHit, "dummies barely hit back");

        // Beat 20 of any yard enemy (straw dummies here; with the tutorial's shrimp: no HP regen) and the outskirts open, live or offline, with an event.
        g.State.Bank.Add("shrimp", 50); g.SetFood("shrimp");
        var opened = new List<string>();
        g.AreaOpened += a => opened.Add(a.Id);
        Check(g.StartCombat("straw_dummy", out why), "straw dummy: " + why);
        for (int i = 0; i < 3600 && !Areas.IsOpen(g.State, content.Area("town_outskirts")); i++) g.Tick(1);
        Check(Areas.IsOpen(g.State, content.Area("town_outskirts")) && opened.Count == 1 && opened[0] == "town_outskirts", "outskirts opened: " + string.Join(",", opened.ToArray()));
        Check(Areas.KillsIn(g.State, content.Area("training_yard")) >= 20 && g.State.Stats.Get(Stat.Kills("armoured_dummy")) == 0 && g.State.Stats.Get(Stat.Deaths) == 0, "any yard kills count; no deaths at the dummies");
        Check(!Areas.IsOpen(g.State, content.Area("forest_road")), "one area at a time");
        Check(g.StartCombat("chicken", out why), "chicken now: " + why);

        // Saved; and an old save with kills deep in the list opens everything up to there.
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(Areas.IsOpen(back.State, content.Area("town_outskirts")), "open areas saved");
        var old = GameState.CreateNew("p", "T", T0);
        old.Stats.Add(Stat.Kills("troll"), 3);
        var og = new Game(content, old);
        Check(Areas.IsOpen(og.State, content.Area("troll_hills")) && Areas.IsOpen(og.State, content.Area("town_outskirts")) && !Areas.IsOpen(og.State, content.Area("wyvern_crags")), "old save keeps the areas it reached");
        Check(Areas.Progress(g.State, content.Area("forest_road")) == 0 && Areas.Progress(g.State, content.Area("town_outskirts")) == 20, "progress capped at the target");
    }

    static void CombatLevelFormula()
    {
        var g = NewGame();
        Check(CombatStyle.Level(g.State) == 1, "fresh profile is combat 1: " + CombatStyle.Level(g.State));
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, 99);
        Check(CombatStyle.Level(g.State) == 99, "all 99 is combat 99: " + CombatStyle.Level(g.State));
        g = NewGame();
        g.DevSetLevel(SkillIds.Melee, 50);
        g.DevSetLevel(SkillIds.Hitpoints, 50);
        int spec = CombatStyle.Level(g.State);
        Check(spec == 35, "Melee 50 + Hitpoints 50 is combat 35: " + spec);
        Check(CombatStyle.BestLevel(g.State) == 50, "best style still 50");
        g.DevSetLevel(SkillIds.Magic, 30);
        Check(CombatStyle.Level(g.State) > spec, "a second style raises combat level");
        g.DevSetLevel(SkillIds.Hitpoints, 70);
        Check(CombatStyle.Level(g.State) > spec + 4, "Hitpoints raises combat level");
    }

    static void MonsterWeakness()
    {
        var g = NewGame();
        var st = g.State;
        g.DevSetLevel(SkillIds.Melee, 20);
        var goblin = content.Monster("goblin");
        Check(goblin.Weakness == SkillIds.Melee, "goblins are weak to Melee");
        // The same goblin with no weakness: the bonus is the only difference.
        var plain = new MonsterDef { Id = goblin.Id, Name = goblin.Name, Hitpoints = goblin.Hitpoints, MaxHit = goblin.MaxHit,
            AttackLevel = goblin.AttackLevel, DefenceLevel = goblin.DefenceLevel, AttackSeconds = goblin.AttackSeconds };
        var lo = CombatLoadout.Of(content, st);
        int baseHit = CombatFormulas.PlayerMaxHit(content, st, lo);
        Check(CombatFormulas.PlayerMaxHit(content, st, lo, plain) == baseHit, "no weakness, no bonus");
        Check(CombatFormulas.PlayerMaxHit(content, st, lo, goblin) == (int)Math.Floor(baseHit * (1 + GameRules.WeaknessBonus) + 1e-9), "weak: more max hit");
        Check(CombatFormulas.PlayerHitChance(content, st, goblin, lo) > CombatFormulas.PlayerHitChance(content, st, plain, lo), "weak: more accuracy");
        Check(CombatFormulas.SecondsPerKill(content, st, goblin, lo) <= CombatFormulas.SecondsPerKill(content, st, plain, lo)
            && CombatFormulas.AverageHit(content, st, lo, goblin) > CombatFormulas.AverageHit(content, st, lo, plain), "weak: harder hits, kills no slower");
        // Another style is not punished: fighting it with a bow is as if it had no weakness.
        st.Bank.Add("bow_normal", 1);
        st.Bank.Add("arrow_wooden", 10);
        Check(g.Equip("bow_normal"), "bow on");
        lo = CombatLoadout.Of(content, st);
        Check(CombatFormulas.PlayerMaxHit(content, st, lo, goblin) == CombatFormulas.PlayerMaxHit(content, st, lo, plain)
            && CombatFormulas.PlayerHitChance(content, st, goblin, lo) == CombatFormulas.PlayerHitChance(content, st, plain, lo), "other styles: no penalty");
        // Every style is the weakness of at least one monster.
        foreach (var style in CombatStyle.Skills)
        {
            bool any = false;
            foreach (var m in content.MonsterList) if (m.Weakness == style) any = true;
            Check(any, "some monster is weak to " + style);
        }
    }

    /// <summary>Melee plate of each armour tier (ArmourTiers): copper (tier 1) ... astralite (tier 10), at [tier - 1].</summary>
    static readonly string[] PlateTiers = { "copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite" };

    /// <summary>A player at <paramref name="level"/> in every combat skill wearing a full plate set of
    /// <paramref name="tier"/> (sword, helmet, body, legs, gauntlets, boots, shield), or nothing at <see cref="ArmourTiers.None"/>.</summary>
    static Game Fighter(int level, int tier, int seed = 1)
    {
        var g = NewGame(seed);
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, level);
        if (tier > ArmourTiers.None)
        {
            foreach (var piece in new[] { "sword", "helmet", "platebody", "platelegs", "gauntlets", "boots", "shield" }) g.State.Bank.Add(PlateTiers[tier - 1] + "_" + piece, 1);
            g.EquipBest();
        }
        return g;
    }

    static bool IsBoss(MonsterDef m) { var d = content.DungeonOf(m.Id); return d != null && d.BossId == m.Id; }

    static void MonsterLevelMatchesPlayer()
    {
        // At its own combat level: armour of its suggested tier keeps it Fair at most; one tier behind costs more food
        // but isn't Deadly; each tier further behind costs more again. No armour is Deadly from the Bandit on;
        // monsters that suggest tier 1 or none are fine bare.
        foreach (var m in content.MonsterList)
        {
            Check(m.CombatLevel >= 1 && m.CombatLevel <= XpTable.MaxLevel, m.Id + " combat level in range: " + m.CombatLevel);
            var bare = Fighter(m.CombatLevel, ArmourTiers.None);
            Check(CombatStyle.Level(bare.State) == m.CombatLevel, m.Id + ": player built at its level");
            Check(CombatFormulas.MatchupOf(bare.State, m) == Matchup.Within, m.Id + " is within reach at its level");
            int t = m.ArmourTier;
            Check(t < 2 || CombatFormulas.ThreatOf(content, bare.State, m) == Threat.Deadly, m.Id + ": Deadly with no armour (suggests tier " + t + ")");
            if (t <= 1) Check(CombatFormulas.ThreatOf(content, bare.State, m) != Threat.Deadly, m.Id + ": suggests no more than tier 1, so fine bare");
            if (t == ArmourTiers.None) continue;
            var on = Fighter(m.CombatLevel, t);
            Check(ArmourTiers.Of(content, on.State) == t, m.Id + ": the set is tier " + t);
            Check(!CombatFormulas.IsDangerous(content, on.State, m) && CombatFormulas.ThreatOf(content, on.State, m) <= (IsBoss(m) ? Threat.Hard : Threat.Fair),
                m.Id + ": its tier's set makes it Fair at most (a dungeon's boss Hard): " + CombatFormulas.ThreatOf(content, on.State, m));
            if (t < 2) continue;
            var behind = Fighter(m.CombatLevel, t - 1);
            Check(CombatFormulas.ThreatOf(content, behind.State, m) != Threat.Deadly, m.Id + ": one tier behind isn't Deadly");
            Check(CombatFormulas.HpLostPerKill(content, behind.State, m) > CombatFormulas.HpLostPerKill(content, on.State, m), m.Id + ": one tier behind costs more food");
            if (t >= 3) Check(CombatFormulas.HpLostPerKill(content, Fighter(m.CombatLevel, t - 2).State, m) > CombatFormulas.HpLostPerKill(content, behind.State, m), m.Id + ": two behind costs more again");
        }
        var weak = NewGame();
        var top = content.MonsterList[content.MonsterList.Count - 1];
        Check(CombatFormulas.MatchupOf(weak.State, top) == Matchup.Beyond, "a fresh profile sees the last monster as beyond reach");
    }

    /// <summary>An hour of real fighting at each monster's level with level-fitting fish: its tier's plate set lives
    /// through it; no armour dies (from the Bandit on). Food is eaten one bite every GameRules.EatSeconds.</summary>
    static void AnHourAtItsTier()
    {
        string[] fish = { "shrimp", "perch", "trout", "mackerel", "salmon", "pike", "sea_bass", "catfish", "glimmerfin", "sturgeon", "moonray", "anglerfish" };
        int[] cook = { 1, 10, 20, 30, 40, 45, 50, 55, 60, 70, 80, 90 };
        foreach (var m in content.MonsterList)
        {
            if (m.ArmourTier < 2 || content.DungeonOf(m.Id) != null) continue; // dungeons: DungeonHour
            string food = fish[0];
            for (int i = 0; i < fish.Length; i++) if (cook[i] <= m.CombatLevel) food = fish[i];
            foreach (bool armour in new[] { true, false })
            {
                var g = Fighter(m.CombatLevel, armour ? m.ArmourTier : ArmourTiers.None);
                g.State.Bank.Add(food, 100000);
                g.SetFood(food);
                string why;
                Check(g.StartCombat(m.Id, out why), m.Id + ": fight: " + why);
                for (int min = 0; min < 60 && g.State.Stats.Get(Stat.Deaths) == 0; min++) g.Tick(60);
                double deaths = g.State.Stats.Get(Stat.Deaths);
                if (armour) Check(deaths == 0 && g.State.Stats.Get(Stat.Kills(m.Id)) > 0, m.Id + ": an hour in its tier's plate, no deaths");
                else Check(deaths > 0, m.Id + ": no armour dies within the hour, food or not");
            }
        }
    }

    /// <summary>Leather (Archery) and robes (Sorcery) of each tier, worst first, as set names (null: the style
    /// has no set of that tier).</summary>
    static readonly string[][] StyleArmourTiers = {
        new[] { "leather", "hardleather", "snakeskin", "pigskin", "crocskin", "frostfur", "stonehide", "shadowhide", "mammoth", "rifthide" },
        new[] { "linen", "cotton", "wool", "thistledown", "lotus", "seasilk", "mothsilk", "nightbloom", "emberweave", "astral" } };

    /// <summary>Leather and robes block less than plate, but with a shield neither makes a monster Deadly at its
    /// suggested tier; plate still blocks the most.</summary>
    static void StyleArmourAtItsTier()
    {
        foreach (var m in content.MonsterList)
        {
            if (m.ArmourTier < 1) continue;
            int t = m.ArmourTier;
            var plate = Fighter(m.CombatLevel, t);
            for (int k = 0; k < StyleArmourTiers.Length; k++)
            {
                string n = StyleArmourTiers[k][t - 1];
                if (n == null) continue;
                var pieces = k == 0 ? new[] { n + "_coif", n + "_body", n + "_chaps", n + "_gloves", n + "_boots" } : new[] { n + "_hat", n + "_robe_top", n + "_robe_bottom", n + "_gloves", n + "_boots" };
                var g = Fighter(m.CombatLevel, ArmourTiers.None);
                foreach (var id in pieces) g.State.Bank.Add(id, 1);
                g.State.Bank.Add(PlateTiers[t - 1] + "_shield", 1);
                g.EquipBest();
                Check(ArmourTiers.Of(content, g.State) == t, n + ": tier " + t);
                Check(CombatFormulas.ThreatOf(content, g.State, m) != Threat.Deadly, m.Id + ": " + n + " and a shield aren't Deadly ("
                    + CombatFormulas.MonsterMaxHit(content, g.State, m) + " of " + PlayerHealth.Max(g.Content, g.State) + ")");
                Check(CombatFormulas.DamageReduction(content, g.State, m) < CombatFormulas.DamageReduction(content, plate.State, m), n + ": plate still blocks more");
            }
        }
    }

    /// <summary>Armour tiers are set on the items (copper, leather and linen tier 1 ... astralite, rifthide and astral
    /// tier 10; rare pieces their own; non-armour none). Your tier is the average of helmet, body and legs (gloves and boots don't count; a gap counts
    /// as none), rounded down. A monster's tier is a suggestion only: it never changes its hits.</summary>
    static void ArmourTierLabel()
    {
        for (int t = 1; t <= ArmourTiers.Max; t++)
        {
            foreach (var id in new[] { PlateTiers[t - 1] + "_helmet", StyleArmourTiers[0][t - 1] + "_body", StyleArmourTiers[1][t - 1] + "_robe_bottom",
                PlateTiers[t - 1] + "_gauntlets", StyleArmourTiers[0][t - 1] + "_boots", StyleArmourTiers[1][t - 1] + "_gloves" })
                if (!id.StartsWith("_")) Check(content.Item(id).Equip.ArmourTier == t, id + " is tier " + t);
            Check(content.Item(PlateTiers[t - 1] + "_shield").Equip.ArmourTier == ArmourTiers.None && content.Item(PlateTiers[t - 1] + "_sword").Equip.ArmourTier == ArmourTiers.None, "shields and weapons have no tier");
        }
        Check(content.Item("golem_helm").Equip.ArmourTier == 5 && content.Item("frostplate").Equip.ArmourTier == 7, "rare pieces carry their own tier");
        Check(content.Item("outfit_mining").Equip.ArmourTier == ArmourTiers.None && content.Item("burlap_hood").Equip.ArmourTier == ArmourTiers.None, "skilling and thieving gear has no tier");
        var g = Fighter(30, 4);
        Check(ArmourTiers.Of(content, g.State) == 4, "full steel is tier 4");
        Check(g.Unequip(EquipSlot.Head), "helmet off");
        Check(ArmourTiers.Of(content, g.State) == 2, "a missing helmet pulls steel down to tier 2");
        var hands = Fighter(40, 4);
        Check(hands.Unequip(EquipSlot.Gloves) && hands.Unequip(EquipSlot.Boots) && ArmourTiers.Of(content, hands.State) == 4, "gauntlets and boots don't count: an effect pair keeps your tier");
        Check(content.Item("mirecroc_boots").Equip.ArmourTier == ArmourTiers.None && content.Item("gloves_mining").Equip.ArmourTier == ArmourTiers.None, "gloves and boots without defence have no tier");
        Check(ArmourTiers.Of(content, NewGame().State) == ArmourTiers.None, "nothing worn: none");
        var skel = content.Monster("skeleton");
        Check(skel.ArmourTier == 3 && ArmourTiers.Behind(skel, 3) == 0 && ArmourTiers.Behind(skel, 1) == 2 && ArmourTiers.Behind(skel, 6) == 0, "tiers behind");
        Check(ArmourTiers.Behind(content.Monster("chicken"), ArmourTiers.None) == 0, "a monster with no tier suggests none");
        Check(ArmourTiers.Describe(skel, 3) == "Tier 3 (yours: tier 3)" && ArmourTiers.Describe(skel, 2).Contains("1 tier behind") && ArmourTiers.Describe(content.Monster("chicken"), 0) == null, "described: " + ArmourTiers.Describe(skel, 2));
        Check(ArmourTiers.Hint(skel, 3).Contains("enough") && ArmourTiers.Hint(skel, 2).Contains("blocks less") && ArmourTiers.Hint(skel, 1).Contains("faster than you can eat")
            && ArmourTiers.Hint(content.Monster("chicken"), 0) == null, "the card tag's hover: " + ArmourTiers.Hint(skel, 2));
        var bare = NewGame();
        Check(CombatFormulas.MonsterMaxHit(content, bare.State, skel) == skel.MaxHit, "no armour: its full max hit, not raised for the tiers behind");
        // Two sets with the same defence but different tiers take the same hits.
        var lo = CombatLoadout.Of(content, Fighter(30, 3).State, false);
        var lower = lo;
        lower.ArmourTier = 1;
        Check(CombatFormulas.MonsterMaxHit(skel, lo) == CombatFormulas.MonsterMaxHit(skel, lower), "the tier alone changes nothing");
    }

    /// <summary>Armour soaks defence / (defence + GameRules.ArmourSoakPerLevel x the monster's combat level): the same set
    /// blocks less of a stronger monster's hits. At the Elder Drake, plenty of food and no armour still dies; a full
    /// starforged set (a tier behind) doesn't.</summary>
    static void ArmourSoaksLateHits()
    {
        var bare = NewGame();
        var drake = content.Monster("elder_drake");
        Check(CombatFormulas.DamageReduction(content, bare.State, drake) == 0, "no armour soaks nothing");
        Check(CombatFormulas.MonsterMaxHit(content, bare.State, drake) == drake.MaxHit, "no armour: full hits");
        var steel = Fighter(30, 3);
        Check(CombatFormulas.DamageReduction(content, steel.State, content.Monster("skeleton")) > CombatFormulas.DamageReduction(content, steel.State, drake), "the same set blocks less of a stronger monster");
        Func<bool, Game> fight = armour =>
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new SystemRng(5));
            foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, 90);
            g.DevOpenAllAreas();
            g.State.Bank.Add("starforged_sword", 1);
            if (armour) foreach (var id in new[] { "starforged_helmet", "starforged_platebody", "starforged_platelegs", "starforged_gauntlets", "starforged_boots", "starforged_shield" }) g.State.Bank.Add(id, 1);
            g.EquipBest();
            g.State.Bank.Add("moonray", 100000);
            g.SetFood("moonray");
            for (int i = 0; i < 6 && g.State.Stats.Get(Stat.Deaths) == 0; i++)
            {
                string why;
                g.StartCombat("elder_drake", out why);
                g.Tick(600);
            }
            return g;
        };
        var naked = fight(false);
        Check(naked.State.Stats.Get(Stat.Deaths) > 0, "no armour: the Elder Drake kills you, food or not");
        var armoured = fight(true);
        double soak = CombatFormulas.DamageReduction(content, armoured.State, drake);
        Check(soak > 0.4 && soak < 0.6, "a starforged set soaks about half of a drake's hits: " + soak);
        Check(armoured.State.Stats.Get(Stat.Deaths) == 0 && armoured.State.Stats.Get(Stat.Kills("elder_drake")) > 0, "starforged (a tier behind): an hour of drakes, no deaths");
    }

    /// <summary>A monster's hit rolls from its min hit (a share of the max, 10% at level 1 rising to 40% at 99) to its
    /// max; the forecasts use that average.</summary>
    static void MonsterMinHit()
    {
        var chicken = content.Monster("chicken");
        var titan = content.Monster("astral_titan");
        Check(Math.Abs(CombatFormulas.MinHitShare(chicken) - GameRules.MinHitShareLow) < 1e-9, "level 1: the low share");
        Check(Math.Abs(CombatFormulas.MinHitShare(new MonsterDef { Id = "x", AttackLevel = 99, DefenceLevel = 99 }) - GameRules.MinHitShareHigh) < 1e-9, "level 99: the high share");
        Check(CombatFormulas.MinHitShare(titan) > CombatFormulas.MinHitShare(content.Monster("skeleton")), "stronger monsters hit more steadily");
        var bare = NewGame();
        int min = CombatFormulas.MonsterMinHit(content, bare.State, titan), max = CombatFormulas.MonsterMaxHit(content, bare.State, titan);
        Check(min == (int)Math.Floor(max * CombatFormulas.MinHitShare(titan) + 1e-9) && min > 1 && min < max, "titan hits " + min + "-" + max);
        Check(CombatFormulas.MonsterMinHit(content, bare.State, chicken) >= 1, "a hit does at least 1");
        // Real hits stay in range.
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "brute", Name = "Brute", Hitpoints = 100000, MaxHit = 50, AttackLevel = 99, DefenceLevel = 99, AttackSeconds = 1 });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(4));
        g.DevSetLevel(SkillIds.Hitpoints, 99);
        int lo = int.MaxValue, hi = 0;
        g.CombatHit += h => { if (!h.ByPlayer && h.Hit && h.Damage > 0) { lo = Math.Min(lo, h.Damage); hi = Math.Max(hi, h.Damage); } };
        string why;
        g.StartCombat("brute", out why);
        g.Tick(30);
        var brute = c.Monster("brute");
        Check(lo >= CombatFormulas.MonsterMinHit(c, g.State, brute) && hi <= 50 && lo < hi, "hits rolled " + lo + "-" + hi + ", min " + CombatFormulas.MonsterMinHit(c, g.State, brute));
    }

    /// <summary>In a fight auto-eat and Steady Breath wait GameRules.EatSeconds after a bite, the Eat button only
    /// GameRules.ManualEatSeconds; a bite by hand makes auto-eat wait again.</summary>
    static void EatCap()
    {
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "pest", Name = "Pest", Hitpoints = 100000, MaxHit = 1, AttackLevel = 1, DefenceLevel = 99, AttackSeconds = 1 });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(4));
        g.State.Bank.Add("shrimp", 100);
        g.SetFood("shrimp");
        string why;
        g.StartCombat("pest", out why);
        PlayerHealth.Ensure(c, g.State);
        g.State.PlayerHp = 1; // far below the line: unlimited eating would take several bites at once
        g.Tick(1.01);
        Check(g.State.Stats.Get(Stat.FoodEaten) == 1, "one bite at the first swing: " + g.State.Stats.Get(Stat.FoodEaten));
        var fight = (CombatAction)g.CurrentAction;
        Check(fight.EatCooldownLeft > 0 && g.EatFood() != null && g.State.Stats.Get(Stat.FoodEaten) == 1, "the Eat button waits too: " + g.EatFood());
        for (int i = 0; i < GameRules.EatSeconds * 10; i++) { g.State.PlayerHp = 10; g.Tick(1); } // kept below the line
        double eaten = g.State.Stats.Get(Stat.FoodEaten) - 1;
        Check(eaten >= 9 && eaten <= 11, "about one bite every " + GameRules.EatSeconds + "s: " + eaten);

        // The Eat button: ready ManualEatSeconds after any bite, long before auto-eat is.
        g.State.PlayerHp = 10;
        while (fight.EatCooldownLeft > 0) g.Tick(0.1);
        while (fight.EatCooldownLeft <= 0) { g.State.PlayerHp = 10; g.Tick(0.1); } // auto-eat just took a bite
        Check(g.EatFood() != null, "just after auto-eat's bite the button waits");
        g.Tick(GameRules.ManualEatSeconds + 0.1);
        g.State.PlayerHp = 10;
        double before = g.State.Stats.Get(Stat.FoodEaten);
        Check(fight.EatCooldownLeft > 0 && g.EatFood() == null && g.State.Stats.Get(Stat.FoodEaten) == before + 1, "soon after it eats, though auto-eat still waits");
        Check(fight.EatCooldownLeft == GameRules.EatSeconds && fight.ManualEatCooldownLeft == GameRules.ManualEatSeconds, "a bite by hand starts both waits over");
        g.State.PlayerHp = 10;
        g.Tick(GameRules.ManualEatSeconds - 0.1);
        Check(g.EatFood() != null && g.State.Stats.Get(Stat.FoodEaten) == before + 1, "not before its wait is over");
        g.Tick(0.2);
        g.State.PlayerHp = 10;
        Check(g.EatFood() == null && g.State.Stats.Get(Stat.FoodEaten) == before + 2, "again once it is");
    }

    static void CombatDeath()
    {
        var c = ContentDb.CreateDefault();
        c.AddMonster(new MonsterDef { Id = "dragon", Name = "Dragon", Hitpoints = 100000, MaxHit = 500, AttackLevel = 99, AttackSeconds = 1 });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(3));
        string stop = null, why;
        g.ActionChanged += r => stop = r;
        g.StartCombat("dragon", out why);
        g.Tick(60);
        Check(g.IsIdle && stop != null && stop.Contains("defeated"), "died: " + stop);
        Check(g.State.PlayerHp == 100, "hp refilled to max (" + g.State.PlayerHp + ")");

        // Auto-eat keeps you alive longer: with food, a goblin at level 1 shouldn't kill you in 30s.
        var g2 = NewGame(5);
        g2.State.Bank.Add("shrimp", 100);
        g2.State.FoodItemId = "shrimp";
        g2.StartCombat("goblin", out why);
        g2.Tick(300);
        Check(g2.State.Bank.Count("shrimp") < 100, "ate food");
    }

    static void HitpointsStartAndMaxHp()
    {
        var g = NewGame();
        Check(g.State.Level(SkillIds.Hitpoints) == 1, "hitpoints starts at 1: " + g.State.Level(SkillIds.Hitpoints));
        Check(PlayerHealth.Max(g.Content, g.State) == 100, "100 HP at level 1");
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(5);
        Check(PlayerHealth.Max(g.Content, g.State) == 140, "10 HP a level after the first: " + PlayerHealth.Max(g.Content, g.State));
    }

    static void CombatTimersSaved()
    {
        var g = NewGame();
        string why;
        g.StartCombat("goblin", out why);
        var c = (CombatAction)g.CurrentAction;
        g.Tick(1.3); // half-way through the goblin's 2.6 s swing
        double swing = c.MonsterSwing01;
        g.SyncState();
        var c2 = (CombatAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State))).CurrentAction;
        Check(Math.Abs(c2.MonsterSwing01 - swing) < 1e-6 && swing > 0.4, "monster swing kept: " + c2.MonsterSwing01 + " vs " + swing);
        // Kill a chicken, save while it respawns.
        var g3 = NewGame();
        g3.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
        g3.StartCombat("chicken", out why);
        var c3 = (CombatAction)g3.CurrentAction;
        for (int i = 0; i < 2000 && c3.MonsterAlive; i++) g3.Tick(0.01);
        Check(!c3.MonsterAlive, "chicken died");
        g3.Tick(0.5);
        g3.SyncState();
        var c4 = (CombatAction)new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g3.State))).CurrentAction;
        Check(!c4.MonsterAlive && Math.Abs(c4.Respawn01 - c3.Respawn01) < 1e-6, "still respawning after load");
        // Old saves without the fields: full swing, live monster.
        var old = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g3.State).Replace("\"respawn\"", "\"x1\"").Replace("\"monsterTimer\"", "\"x2\"")));
        var c5 = (CombatAction)old.CurrentAction;
        Check(c5.MonsterAlive && c5.MonsterSwing01 == 0, "older save defaults");
    }

    static void HpFloor()
    {
        var s = GameState.CreateNew("hp", "H", T0);
        PlayerHealth.Hurt(content, s, 1e9);
        Check(s.PlayerHp == 0 && PlayerHealth.Current(content, s) == 0, "lethal hit reads as 0, not full");
    }

    static void FoodEatenEvent()
    {
        var g = NewGame(5);
        g.State.Bank.Add("shrimp", 50);
        Check(g.SetFood("shrimp"), "shrimp is food");
        int eaten = 0;
        g.FoodEaten += f => { if (f.Id == "shrimp") eaten++; };
        PlayerHealth.Ensure(g.Content, g.State);
        g.State.PlayerHp = 1;
        Check(PlayerHealth.AutoEat(g) && PlayerHealth.AutoEat(g), "two bites (outside a fight, nothing makes you wait)");
        Check(eaten == 2 && eaten == 50 - g.State.Bank.Count("shrimp") && eaten == g.State.Stats.Get(Stat.FoodEaten), "one event per food eaten: " + eaten);
    }

    static void EatFoodNow()
    {
        var g = NewGame(5);
        PlayerHealth.Ensure(g.Content, g.State);
        Check(g.EatFood() != null, "no food chosen: can't eat");
        g.State.Bank.Add("shrimp", 2);
        g.SetFood("shrimp");
        Check(g.EatFood() != null && g.State.Bank.Count("shrimp") == 2, "full HP: nothing eaten");
        double max = PlayerHealth.Max(g.Content, g.State);
        g.State.PlayerHp = 1;
        Check(g.EatFood() == null && g.State.Bank.Count("shrimp") == 1, "eats one");
        Check(g.State.PlayerHp == System.Math.Min(max, 1 + content.Item("shrimp").Heal), "heals by the food, capped at max");
        Check(g.State.Stats.Get(Stat.FoodEaten) == 1, "counted as food eaten");
        g.State.PlayerHp = 1;
        g.EatFood();
        Check(g.EatFood() != null && g.State.Bank.Count("shrimp") == 0, "none left: refused");
    }

    static void FoodFightsEstimate()
    {
        var g = NewGame(5);
        var m = content.Monster("bandit");
        Check(CombatFormulas.KillsOnFood(content, g.State, m) == 0, "no food, no fights on food");
        // High levels, so the stats barely move over the test fight; moonray refills you, so nobody dies.
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(20);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(40);
        g.State.Bank.Add("moonray", 1000);
        g.SetFood("moonray");
        double taken = CombatFormulas.DamageTakenPerKill(content, g.State, m), lost = CombatFormulas.HpLostPerKill(content, g.State, m);
        Check(taken > 0 && Math.Abs(lost - taken) < 1e-6, "no regen: HP lost = damage taken: " + taken + " vs " + lost);
        if (lost > 0) Check(CombatFormulas.KillsOnFood(content, g.State, m) == Math.Floor(1000 * content.Item("moonray").Heal / lost), "kills = food healing / HP lost per kill");
        string why;
        g.StartCombat("bandit", out why);
        g.Tick(900);
        double kills = g.State.Stats.Get(Stat.Kills("bandit")), real = kills > 0 ? g.State.Stats.Get(Stat.DamageTaken) / kills : 0;
        Check(kills > 20 && real > taken * 0.75 && real < taken * 1.33, "damage estimate near a real fight: " + kills + " kills, " + taken + " est vs " + real + " per kill");
        Check(CombatFormulas.KillsOnFood(content, g.State, content.Monster("straw_dummy")) < double.PositiveInfinity, "no regen: even the straw dummy costs food");
    }

    static void MeleeTraining()
    {
        Func<int, double> swingsIn10Min = levels =>
        {
            var g = NewGame(9);
            g.State.Bank.Add(ItemIds.Coins, 100000000);
            string why;
            for (int i = 0; i < levels; i++) Check(g.Buy("melee_knowhow", out why), "buy training " + i + ": " + why);
            Check(Math.Abs(CombatFormulas.AttackSeconds(content, g.State) - CombatStyle.AttackSeconds(SkillIds.Melee, g.State.Level(SkillIds.Melee)) / (1 + 0.05 * levels)) < 1e-9, "swing time at " + levels);
            g.StartCombat("chicken", out why);
            g.Tick(600);
            return g.State.Stats.Get(Stat.SkillActions(SkillIds.Melee));
        };
        double slow = swingsIn10Min(0), fast = swingsIn10Min(20);
        Check(fast > slow * 1.6, "20 levels swing about twice as often: " + slow + " -> " + fast);
        var t = NewGame(9);
        Check(t.CanBuy("melee_knowhow") != null && content.UpgradesForSkill(SkillIds.Hitpoints).Count == 0, "costs coins; hitpoints has no shop line");
        var sk = content.Monster("skeleton");
        double before = CombatFormulas.SecondsPerKill(content, t.State, sk);
        t.State.Upgrades["melee_knowhow"] = 20;
        Check(CombatFormulas.SecondsPerKill(content, t.State, sk) < before, "kill estimate uses the swing time");
    }

    static void CombatSettings()
    {
        var g = NewGame(5);
        string why;
        g.StartCombat("chicken", out why);
        g.Tick(120);
        var first = (CombatAction)g.CurrentAction;
        Check(first.Kills > 0 && first.Kills == (int)g.State.Stats.Get(Stat.Kills("chicken")), "kills counted for the fight");
        g.Enqueue(QueueEntry.Combat("chicken", 60, QueueLimit.Actions, 3));
        g.StartQueue();
        Check(((CombatAction)g.CurrentAction).Kills == 0, "a queued fight starts its own count");

        Check(!g.SetFood("log_normal") && g.State.FoodItemId == null, "logs aren't food");
        g.State.Bank.Add("shrimp", 2);
        g.State.Bank.Add("bread", 1);
        g.CycleFood();
        string firstFood = g.State.FoodItemId;
        g.CycleFood();
        Check(firstFood != null && g.State.FoodItemId != null && g.State.FoodItemId != firstFood, "cycles through owned food");
        g.CycleFood();
        Check(g.State.FoodItemId == null, "then back to none");
        Check(PlayerHealth.Current(g.Content, g.State) <= PlayerHealth.Max(g.Content, g.State), "current hp");
    }

    static readonly string[] Fish = { "shrimp", "perch", "trout", "mackerel", "salmon", "pike", "sea_bass", "catfish", "glimmerfin", "sturgeon", "moonray" };

    static void FoodLadder()
    {
        int prevHeal = 0, prevLevel = 0;
        foreach (var f in Fish)
        {
            var food = content.Item(f);
            var spot = content.Node("fishing", "spot_" + f);
            var cook = content.Node("cooking", "cook_" + f);
            Check(food != null && spot != null && cook != null, f + ": spot, recipe and food");
            if (food == null || spot == null || cook == null) continue;
            Check(spot.Outputs[0].ItemId == "raw_" + f && cook.Inputs[0].ItemId == "raw_" + f && cook.Outputs[0].ItemId == f, f + " chain: fish raw, cook it");
            Check(food.Heal > prevHeal && spot.LevelRequired > prevLevel - 1 && cook.LevelRequired == spot.LevelRequired, f + " heals more and unlocks later");
            prevHeal = food.Heal;
            prevLevel = spot.LevelRequired + 1;
        }
        // Fish it, cook it, eat it in a fight.
        var g = NewGame();
        g.State.Skill("fishing").Xp = XpTable.XpForLevel(80);
        g.State.Skill("cooking").Xp = XpTable.XpForLevel(80);
        string why;
        Check(g.StartSkill("fishing", "spot_moonray", out why), "fish moonray: " + why);
        g.Tick(250);
        Check(g.State.Bank.Count("raw_moonray") >= 10, "moonray caught");
        Check(g.StartSkill("cooking", "cook_moonray", out why), "cook it");
        g.Tick(600);
        Check(g.IsIdle && g.State.Bank.Count("moonray") >= 10, "cooked until out: " + g.State.Bank.Count("moonray"));
        Check(g.SetFood("moonray") && g.FoodChoices().Exists(it => it.Id == "moonray"), "moonray is combat food");
    }

    static void LateMonsters()
    {
        // At the monster's level with starsteel (starforged for the drake: a tier behind it) and the best fish, an hour of fighting has no deaths;
        // with no gear and no food you lose. Every late monster has a rare gear drop only it gives.
        foreach (var m in new[] { "stone_golem", "wraith", "frost_giant", "elder_drake" })
        {
            var md = content.Monster(m);
            Check(md != null, m + " exists");
            if (md == null) continue;
            int lvl = md.AttackLevel;
            Func<bool, Game> make = geared =>
            {
                var g = NewGame(11);
                foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) g.State.Skill(sk).Xp = XpTable.XpForLevel(lvl);
                if (geared)
                {
                    foreach (var p in new[] { "sword", "gauntlets", "helmet", "boots", "shield", "platelegs", "platebody" }) g.State.Bank.Add((m == "elder_drake" ? "starforged_" : "starsteel_") + p, 1);
                    g.EquipBest();
                    g.State.Bank.Add("moonray", 100000);
                    g.SetFood("moonray");
                }
                return g;
            };
            var good = make(true);
            string why;
            good.StartCombat(m, out why);
            good.Tick(3600);
            Check(good.State.Stats.Get(Stat.Deaths) == 0 && good.State.Stats.Get(Stat.Kills(m)) >= 15, m + ": geared and fed, no deaths: " + good.State.Stats.Get(Stat.Kills(m)) + " kills");
            var bad = make(false);
            bad.StartCombat(m, out why);
            bad.Tick(3600);
            Check(bad.State.Stats.Get(Stat.Deaths) > 0, m + ": no gear and no food loses");
            bool unique = false;
            foreach (var d in md.Drops)
            {
                var it = content.Item(d.ItemId);
                if (it != null && it.Equip != null && Rarity.Of(d) == DropRarity.VeryRare) unique = true;
            }
            Check(unique, m + " has a very rare gear drop");
        }
    }

    static void CombatStances()
    {
        var g = NewGame(5);
        var st = g.State;
        st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        double baseSpeed = CombatFormulas.AttackSeconds(content, st);
        int baseHit = CombatFormulas.PlayerMaxHit(content, st);
        var m = content.Monster("goblin");
        double baseTaken = CombatFormulas.MonsterHitChance(content, st, m);

        Check(g.SetStance(SkillIds.Melee, "quick") != null, "a ranged stance can't go on melee");
        Check(g.SetStance(SkillIds.Melee, "fast") == null, "pick faster");
        Check(CombatFormulas.AttackSeconds(content, st) < baseSpeed && CombatFormulas.PlayerMaxHit(content, st) < baseHit, "faster: quicker, weaker");
        g.SetStance(SkillIds.Melee, "strong");
        Check(CombatFormulas.AttackSeconds(content, st) > baseSpeed && CombatFormulas.PlayerMaxHit(content, st) > baseHit, "stronger: slower, harder");
        g.SetStance(SkillIds.Melee, "cautious");
        Check(CombatFormulas.MonsterHitChance(content, st, m) < baseTaken, "cautious raises defence");
        int counters = 0, plain = 0, enemy = 0;
        g.CombatHit += h => { if (!h.ByPlayer) enemy++; else if (h.Counter) counters++; else plain++; };
        string why;
        Check(g.StartCombat("goblin", out why), "fight: " + why);
        st.PlayerHp = 1e9; // don't get knocked out mid-test
        g.Tick(60);
        Check(counters > 0 && plain == 0, "cautious only attacks after the enemy: " + counters + " counters, " + plain + " plain");
        Check(counters <= enemy && counters >= enemy - 1, "one counter per enemy attack: " + counters + " / " + enemy);
        Check(st.Stats.Get(Stat.Counters) == counters, "counters counted");
        Check(Math.Abs(CombatFormulas.AttackSecondsVs(content, st, m) - m.AttackSeconds) < 1e-9, "cautious attacks at the enemy's speed");
        g.StopAction();
        st.Bank.Clear(); // the goblin's loot may hold weapons
        g.SetStance(SkillIds.Melee, null);
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - baseSpeed) < 1e-9 && !Stances.Counter(content, st), "clearing goes back to plain attacks");

        // Picking a style wears its best weapon; ranged stances only apply with a bow.
        g.SetStance(SkillIds.Ranged, "sniper");
        Check(Math.Abs(CombatFormulas.MonsterAttackSeconds(content, st, m) - m.AttackSeconds) < 1e-9, "a ranged stance doesn't apply to melee");
        Check(g.UseStyle(SkillIds.Ranged) != null, "no bow, no ranged");
        st.Bank.Add("bow_normal", 1);
        Check(g.UseStyle(SkillIds.Ranged) == null && CombatStyle.Of(content, st) == SkillIds.Ranged, "picking ranged wears the bow");
        Check(CombatFormulas.MonsterAttackSeconds(content, st, m) > m.AttackSeconds, "sniper slows enemies");
        Check(g.UseStyle(SkillIds.Melee) == null && CombatStyle.Of(content, st) == SkillIds.Melee && g.CombatSet == SkillIds.Melee
            && g.GearSet(SkillIds.Ranged).Presets[0][EquipSlot.Weapon] == "bow_normal", "melee with no sword: fists; the bow stays in the Archery loadout");

        // Saved.
        var loaded = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Stances.Picked(loaded, SkillIds.Ranged) == Stances.Get("sniper") && Stances.Picked(loaded, SkillIds.Melee) == null, "stances round-trip");
    }

    static void CombatStyles()
    {
        var g = NewGame(3);
        string why;
        Check(CombatStyle.Of(content, g.State) == SkillIds.Melee, "bare hands are melee");
        foreach (var id in new[] { "bow_normal", "staff_normal", "copper_sword" }) g.State.Bank.Add(id, 1);
        g.State.Bank.Add("arrow_wooden", 1000); g.State.Bank.Add("glyph_air", 1000); // Archery and Sorcery need ammo
        g.State.Bank.Add("shrimp", 500); g.SetFood("shrimp"); // and food: no HP regen
        Check(g.Equip("bow_normal", out why), "wear a bow at Archery 1: " + why);
        Check(CombatStyle.Of(content, g.State) == SkillIds.Ranged, "a bow is ranged");
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, g.State) - CombatStyle.AttackSeconds(SkillIds.Ranged, 1)) < 1e-9 && Math.Abs(CombatStyle.AttackSeconds(SkillIds.Ranged, 1) - GameRules.RangedAttackSeconds * 1.25) < 1e-9, "ranged attack speed");
        int swings = 0;
        g.CombatHit += h => { if (h.ByPlayer) { swings++; Check(h.StyleId == CombatStyle.Of(content, g.State), "hit names its style"); } };
        g.StartCombat("chicken", out why);
        g.Tick(300);
        var st = g.State;
        Check(st.Skill(SkillIds.Ranged).Xp > 0 && st.Skill(SkillIds.Hitpoints).Xp > 0, "ranged and hitpoints train");
        Check(st.Skill(SkillIds.Melee).Xp == 0 && st.Skill(SkillIds.Magic).Xp == 0, "the other styles don't");
        Check(st.Stats.Get(Stat.SkillActions(SkillIds.Ranged)) == swings && st.Stats.Get(Stat.SkillActions(SkillIds.Melee)) == 0, "attacks counted for the style");
        double trained = st.Stats.Get(Stat.SkillSeconds(SkillIds.Ranged)); // each swing at its level's speed, quicker as Archery levels
        Check(trained <= swings * CombatStyle.AttackSeconds(SkillIds.Ranged, 1) + 1e-6 && trained >= swings * CombatStyle.AttackSeconds(SkillIds.Ranged, st.Level(SkillIds.Ranged)) - 1e-6,
            "time trained uses the style's speed");
        // Swap to a staff mid-fight: the fight goes on in Sorcery.
        double ranged = st.Skill(SkillIds.Ranged).Xp;
        Check(g.Equip("staff_normal"), "wear a staff");
        g.Tick(300);
        Check(st.Skill(SkillIds.Magic).Xp > 0 && st.Skill(SkillIds.Ranged).Xp == ranged && !g.IsIdle, "now magic trains");
        var ca = (CombatAction)g.CurrentAction;
        Check(Math.Abs(ca.AttackSeconds - CombatStyle.AttackSeconds(SkillIds.Magic, st.Level(SkillIds.Magic))) < 1e-9 && ca.PlayerSwing01 >= 0 && ca.PlayerSwing01 <= 1, "magic attack speed");
        // A quicker weapon doesn't wait out the slow one's swing (the bow is held by the Archery loadout).
        Check(g.UseStyle(SkillIds.Ranged) == null && Gear.Worn(st, EquipSlot.Weapon) == "bow_normal", "back to the bow: Archery's set goes on");
        g.Tick(0.01);
        Check(ca.PlayerSwing01 >= 0 && ca.PlayerSwing01 <= 1, "swing bar stays in range after a swap");
        // Equip best never switches style; with no weapon it picks one.
        g.EquipBest();
        Check(Gear.Worn(st, EquipSlot.Weapon) == "bow_normal", "equip best keeps the bow");
        g.Unequip(EquipSlot.Weapon);
        Check(g.EquipBest() == 1 && Gear.Worn(st, EquipSlot.Weapon) != null, "equip best arms empty hands");
        // Offline uses the same path.
        var off = NewGame(3);
        off.State.Bank.Add("staff_normal", 1);
        off.State.Bank.Add("glyph_air", 1000);
        off.Equip("staff_normal");
        off.StartCombat("chicken", out why);
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(4));
        OfflineProgress.Apply(loaded, 1800);
        Check(loaded.State.Skill(SkillIds.Magic).Xp > 0 && loaded.State.Skill(SkillIds.Melee).Xp == 0, "magic trains offline");

        // Weapons and style armour need their own style.
        var a = NewGame();
        a.State.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(20);
        foreach (var id in new[] { "iron_helmet", "iron_sword", "bow_willow", "staff_willow", "titanium_helmet" }) a.State.Bank.Add(id, 1);
        Check(CombatStyle.BestLevel(a.State) == 20 && CombatStyle.Level(a.State) == 8, "best style 20, combat level 8: " + CombatStyle.Level(a.State));
        Check(!a.Equip("iron_helmet", out why) && why == "Requires Melee level 20", "plate needs Melee: " + why);
        Check(!a.Equip("iron_sword", out why) && why == "Requires Melee level 20", "sword still needs Melee: " + why);
        Check(!a.Equip("staff_willow", out why) && why == "Requires Sorcery level 20", "staff needs Sorcery: " + why);
        Check(!a.Equip("titanium_helmet", out why) && why == "Requires Melee level 40", "plate names Melee: " + why);
        Check(a.Equip("bow_willow", out why), "bow with Archery 20");
        // Monsters roll against your combat level, whatever you hold.
        var m = content.Monster("skeleton");
        double taken = CombatFormulas.MonsterHitChance(content, a.State, m);
        a.Unequip(EquipSlot.Weapon);
        Check(Math.Abs(CombatFormulas.MonsterHitChance(content, a.State, m) - taken) < 1e-12, "evasion doesn't depend on the weapon");

        // The three styles deal about the same per second with the level 60 weapon of each.
        double melee = 0;
        foreach (var w in new[] { "starsteel_sword", "bow_yew", "staff_yew" })
        {
            var d = NewGame();
            foreach (var id in CombatStyle.Skills) d.State.Skill(id).Xp = XpTable.XpForLevel(60);
            d.State.Bank.Add(w, 1);
            Check(d.Equip(w, out why), "wear " + w + ": " + why);
            double dps = CombatFormulas.AverageHit(content, d.State) / CombatFormulas.AttackSeconds(content, d.State);
            if (melee == 0) melee = dps;
            Check(Math.Abs(dps / melee - 1) < 0.15, w + " damage per second near melee's: " + dps + " vs " + melee);
        }
        // Archery is the accurate one, magic the hard hitter.
        Check(content.Item("bow_yew").Equip.Accuracy > content.Item("starsteel_sword").Equip.Accuracy
            && content.Item("staff_yew").Equip.Strength > content.Item("starsteel_sword").Equip.Strength, "bows are accurate, staves hit hard");
    }

    static void GlyphSpells()
    {
        Check(content.SpellList.Count == 13 && content.SpellList[0].Id == "training_bolt" && content.SpellList[1].Id == "air_bolt" && content.SpellList[1].Level == 1, "13 spells from Training Bolt, then Air Bolt");
        foreach (var it in content.ItemList) if (it.Id.StartsWith("glyph_")) Check(content.IsMaterial(it.Id), it.Id + " is used by a spell");

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 }); // every attack hits for max
        g.DevOpenAllAreas();
        var st = g.State;
        var chicken = content.Monster("chicken");
        Check(g.SetSpell("water_bolt") != null && g.SetSpell("nope") != null, "can't pick a spell above your level");
        Check(g.SetSpell("air_bolt") == null && st.SpellId == "air_bolt", "pick Air Bolt");
        st.Bank.Add("glyph_air", 2);
        // No staff: not the Sorcery style, so the spell does nothing.
        Check(Spells.Casting(content, st) == null, "no staff, no spell");

        st.Bank.Add("staff_normal", 1);
        Check(g.Equip("staff_normal") && CombatStyle.Of(content, st) == SkillIds.Magic, "a staff makes you a mage");
        Check(Spells.Casting(content, st) != null, "staff + glyphs: casting");
        int withSpell = CombatFormulas.PlayerMaxHit(content, st);
        double aimSpell = CombatFormulas.PlayerHitChance(content, st, chicken);
        g.SetSpell(null);
        int plain = CombatFormulas.PlayerMaxHit(content, st);
        double aimPlain = CombatFormulas.PlayerHitChance(content, st, chicken);
        Check(withSpell > plain && aimSpell > aimPlain, "Air Bolt hits harder and truer");

        // Two casts' worth of glyphs: two attacks use them, then the fight stops and says why. A straw dummy drops no ammo, so the count is exact.
        g.SetSpell("air_bolt");
        string why, stopped = null;
        g.ActionChanged += r => { if (r != null) stopped = r; };
        Check(g.StartCombat("straw_dummy", out why), "fight: " + why);
        g.Tick(20);
        Check(st.Bank.Count("glyph_air") == 0 && st.Stats.Get(Stat.SpellsCast) == 2, "each attack used a glyph: " + st.Stats.Get(Stat.SpellsCast));
        Check(g.IsIdle && st.Stats.Get(Stat.Hits) + st.Stats.Get(Stat.Misses) == 2, "no glyphs, no attack: the fight stopped");
        Check(stopped != null && stopped.StartsWith("Out of glyphs for Air Bolt"), "and said why: " + stopped);
        Check(!g.StartCombat("straw_dummy", out why) && why.StartsWith("Out of glyphs"), "can't start a Sorcery fight without glyphs: " + why);

        // No spell picked: starting picks the best one the bank has glyphs for.
        g.SetSpell(null);
        Check(!g.StartCombat("straw_dummy", out why) && why.StartsWith("Sorcery needs a spell"), "no glyphs at all: " + why);
        st.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(8);
        st.Bank.Add("glyph_air", 5); st.Bank.Add("glyph_water", 5);
        Check(g.StartCombat("straw_dummy", out why) && st.SpellId == "water_bolt", "picked Water Bolt by itself: " + why + " " + st.SpellId);
        g.StopAction();
        // Melee needs nothing.
        st.Bank.Add("copper_sword", 1);
        Check(g.Equip("copper_sword") && Ammo.Problem(content, st) == null, "melee needs no ammo");
        g.Equip("staff_normal");
        g.SetSpell("air_bolt");

        // Saved; an edited save with a spell above your level casts nothing.
        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(saved.SpellId == "air_bolt", "spell saved");
        saved.SpellId = "soul_surge";
        saved.Bank.Add("glyph_fire", 10); saved.Bank.Add("glyph_soul", 10);
        Check(Spells.Picked(content, saved) == null && Spells.Casting(content, saved) == null, "a spell above your level does nothing");
        // Wiki: Sorcery lists the spells; a glyph says which spells use it.
        var w = new Wiki(content);
        bool spells = false;
        foreach (var sec in w.Page(w.Find(WikiKind.Skill, SkillIds.Magic), g).Sections) if (sec.Title.StartsWith("Spells")) spells = sec.Lines.Count == 13;
        Check(spells, "Sorcery wiki lists 13 spells");
    }

    /// <summary>Every monster tops up both ammo styles with arrows and glyphs it can use at its level.</summary>
    static void CombatSupplies()
    {
        foreach (var area in content.AreaList)
            foreach (var mId in area.MonsterIds)
            {
                var m = content.Monster(mId);
                if (area.Id == "training_yard") continue;
                ItemDef arrow = null, glyph = null;
                foreach (var d in m.Drops)
                {
                    var it = content.Item(d.ItemId);
                    if (it != null && it.Arrow != null) arrow = it;
                    if (d.ItemId != null && d.ItemId.StartsWith("glyph_")) glyph = it;
                }
                Check(arrow != null && glyph != null, m.Id + " drops arrows and glyphs");
                if (arrow == null || glyph == null) continue;
                Check(arrow.Arrow.Level <= m.AttackLevel + 5, m.Id + ": " + arrow.Id + " is usable around its level");
                bool castable = false;
                foreach (var sp in content.SpellList)
                    if (sp.Level <= m.AttackLevel + 5) foreach (var gl in sp.Glyphs) if (gl.ItemId == glyph.Id) castable = true;
                Check(castable, m.Id + ": " + glyph.Id + " feeds a spell around its level");
            }
    }

    static void TierZeroWeapons()
    {
        var ids = new[] { "slingshot", "simple_wand", "wooden_sword" };
        var styles = new[] { SkillIds.Ranged, SkillIds.Magic, SkillIds.Melee };
        for (int i = 0; i < ids.Length; i++)
        {
            var it = content.Item(ids[i]);
            Check(it != null && it.Unique && it.Equip.NoAmmo && it.Equip.Level == 1 && it.Equip.SkillId == styles[i], ids[i] + ": a Unique level 1 " + styles[i] + " weapon that needs no ammo");
            Check(content.IsMaterial(ids[i]), ids[i] + ": Sell all keeps it");
            bool made = false, dropped = false;
            foreach (var s in content.SkillList) foreach (var n in s.Nodes) foreach (var o in n.Outputs) if (o.ItemId == ids[i]) made = true;
            foreach (var m in content.MonsterList) foreach (var d in m.Drops) if (d.ItemId == ids[i]) dropped = m.Id.EndsWith("_dummy");
            Check(!made && dropped, ids[i] + ": never crafted, dropped by a Training Yard dummy");
        }

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 }); // every attack hits for max
        g.DevOpenAllAreas();
        var st = g.State;
        string why;
        g.GainItem("slingshot", 3);
        Check(st.Bank.Count("slingshot") == 1, "one of a kind: " + st.Bank.Count("slingshot"));
        // The slingshot fights with no arrows, and leaves any arrows in the bank alone.
        Check(g.Equip("slingshot") && CombatStyle.Of(content, st) == SkillIds.Ranged && Ammo.Problem(content, st) == null, "a slingshot needs no arrows");
        int sling = CombatFormulas.PlayerMaxHit(content, st);
        st.Bank.Add("arrow_wooden", 5);
        Check(Arrows.Firing(content, st) == null && CombatFormulas.PlayerMaxHit(content, st) == sling, "arrows add nothing to a slingshot");
        Check(g.StartCombat("straw_dummy", out why), "fight: " + why);
        g.Tick(20);
        Check(!g.IsIdle && st.Bank.Count("arrow_wooden") == 5 && st.Stats.Get(Stat.ArrowsFired) == 0 && st.Stats.Get(Stat.Hits) > 0, "shoots on without using arrows");
        g.StopAction();
        // A crude bow with an arrow hits harder.
        st.Bank.Add("crude_bow", 1);
        g.Equip("crude_bow");
        Check(CombatFormulas.PlayerMaxHit(content, st) > sling, "a crude bow with arrows out-hits the slingshot");

        // The simple wand casts with no glyphs, even with a spell picked and its glyphs in the bank.
        var sp = content.SpellList[0];
        foreach (var gl in sp.Glyphs) st.Bank.Add(gl.ItemId, gl.Count * 10);
        st.SpellId = sp.Id;
        g.GainItem("simple_wand", 1);
        Check(g.Equip("simple_wand") && Ammo.Problem(content, st) == null && Spells.Casting(content, st) == null, "a wand needs no glyphs");
        Check(g.StartCombat("straw_dummy", out why), "wand fight: " + why);
        g.Tick(20);
        Check(!g.IsIdle && st.Bank.HasAll(sp.Glyphs) && st.Stats.Get(Stat.SpellsCast) == 0, "casts on without using glyphs");
        g.StopAction();
        st.Bank.Add("crude_staff", 1);
        int wand = CombatFormulas.PlayerMaxHit(content, st);
        g.Equip("crude_staff");
        Check(CombatFormulas.PlayerMaxHit(content, st) > wand, "a crude staff with a spell out-hits the wand");

        // The wooden sword is weaker than bronze.
        Check(content.Item("wooden_sword").Equip.Accuracy < content.Item("copper_sword").Equip.Accuracy
            && content.Item("wooden_sword").Equip.Strength < content.Item("copper_sword").Equip.Strength, "a wooden sword is weaker than bronze");
    }

    static void BowArrows()
    {
        Check(content.ArrowList.Count == 12 && content.ArrowList[0].Id == "arrow_training" && content.ArrowList[1].Id == "arrow_wooden" && content.ArrowList[1].Arrow.Level == 1, "12 arrows from Training, then Wooden");
        foreach (var a in content.ArrowList)
        {
            Check(content.IsMaterial(a.Id), a.Id + " counts as a material (Sell all keeps it)");
            if (a.ShopPrice > 0) continue; // Training Arrows: shop-only (TrainingSupplies)
            var r = content.Node("fletching", "fletch_" + a.Id);
            Check(r != null && r.Outputs[0].Min >= 5, a.Id + ": made in Fletching, several per action");
            long inputs = 0;
            foreach (var i in r.Inputs) inputs += i.Count * content.Item(i.ItemId).SellValue;
            Check(a.SellValue * r.Outputs[0].Max <= inputs * 3, a.Id + ": selling arrows doesn't print coins");
        }

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 }); // every attack hits for max
        g.DevOpenAllAreas();
        var st = g.State;
        string why, stopped = null;
        g.ActionChanged += r => { if (r != null) stopped = r; };
        st.Bank.Add("bow_normal", 1);
        Check(g.Equip("bow_normal") && CombatStyle.Of(content, st) == SkillIds.Ranged, "a bow makes you an archer");
        bool started = g.StartCombat("straw_dummy", out why);
        Check(Arrows.Firing(content, st) == null && !started && why.StartsWith("Out of arrows"), "no arrows, no fight: " + why);

        // The best arrow your level allows is fired; it hits harder and truer.
        st.Bank.Add("arrow_wooden", 2);
        st.Bank.Add("arrow_iron", 5);
        Check(Arrows.Firing(content, st).Id == "arrow_wooden", "iron arrows need Archery 10");
        var chicken = content.Monster("chicken");
        int withArrow = CombatFormulas.PlayerMaxHit(content, st);
        double aimArrow = CombatFormulas.PlayerHitChance(content, st, chicken);
        st.Bank.TryRemove("arrow_wooden", 2);
        Check(CombatFormulas.PlayerMaxHit(content, st) < withArrow && CombatFormulas.PlayerHitChance(content, st, chicken) < aimArrow, "an arrow hits harder and truer");
        st.Bank.Add("arrow_wooden", 2);

        // Two arrows: two shots, then the fight stops and says why (a straw dummy drops no ammo).
        Check(g.StartCombat("straw_dummy", out why), "fight: " + why);
        g.Tick(20);
        Check(st.Bank.Count("arrow_wooden") == 0 && st.Stats.Get(Stat.ArrowsFired) == 2, "each shot used an arrow: " + st.Stats.Get(Stat.ArrowsFired));
        Check(g.IsIdle && stopped != null && stopped.StartsWith("Out of arrows"), "out of arrows: stopped and said why: " + stopped);
        Check(st.Bank.Count("arrow_iron") == 5, "arrows above your level are kept");
        st.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(10);
        Check(Arrows.Firing(content, st).Id == "arrow_iron", "Archery 10 fires iron");
        // A staff doesn't use arrows.
        st.Bank.Add("staff_normal", 1);
        g.Equip("staff_normal");
        Check(Arrows.Firing(content, st) == null, "arrows only for bows");

        // Offline uses the same path: the fight ends when the arrows do.
        var off = NewGame(3);
        off.DevOpenAllAreas();
        off.State.Bank.Add("bow_normal", 1);
        off.Equip("bow_normal");
        off.State.Bank.Add("arrow_wooden", 50);
        off.StartCombat("straw_dummy", out why);
        var loaded = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(4));
        OfflineProgress.Apply(loaded, 3600);
        Check(loaded.State.Bank.Count("arrow_wooden") == 0 && loaded.State.Stats.Get(Stat.ArrowsFired) == 50 && loaded.IsIdle, "offline fired all 50 and stopped");

        // Fletching wooden arrows from logs and feathers at level 1 trains Fletching.
        var h = NewGame(5);
        h.State.Bank.Add("log_normal", 1); h.State.Bank.Add("feather", 1);
        Check(h.StartSkill("fletching", "fletch_arrow_wooden", out why), "fletch wooden arrows: " + why);
        h.Tick(h.ActionSeconds(content.Node("fletching", "fletch_arrow_wooden")) + 0.01);
        Check(h.State.Bank.Count("arrow_wooden") >= 5 && h.State.Skill("fletching").Xp > 0, "made " + h.State.Bank.Count("arrow_wooden"));
        Check(content.Skill("fletching").Kind == SkillKind.Processing && content.Item("fletchers_bench") != null
            && content.IsRankWorkplace("fletchers_bench"), "Fletching is a trade: its practitioners claim a Fletcher's Bench");

        // v10 saves: bows and arrows were Crafting's. Action, queue, proficiency and node stats follow them to Fletching.
        var old = NewGame(6);
        old.State.Skill("crafting").ProficiencyXp["craft_bowstring"] = 50;
        var json = SaveSerializer.ToJson(old.State)
            .Replace("\"craft_bowstring\"", "\"craft_arrow_iron\"").Replace("\"proficiency\":", "\"mastery\":");
        var v10 = Json.ParseObject(json);
        v10["version"] = 10L;
        v10["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_arrow_bronze" }, { "timer", 1.0 } };
        v10["queue"] = new List<object> { new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_arrow_steel" }, { "limit", "UntilStops" }, { "minutes", 60L } } };
        var stats = Json.GetObject(v10, "stats");
        stats["node.actions.craft_arrow_iron"] = 7L;
        stats["node.actions.craft_bow_oak"] = 3L;
        stats["node.actions.craft_bone_totem_oak"] = 2L;
        var moved = SaveSerializer.FromJson(Json.Write(v10, false, null));
        Check(moved.CurrentAction != null && moved.CurrentAction.SkillId == "fletching" && moved.CurrentAction.NodeId == "fletch_arrow_bronze", "action moved to Fletching");
        Check(moved.Queue.Count == 1 && moved.Queue[0].SkillId == "fletching" && moved.Queue[0].NodeId == "fletch_arrow_steel", "queue step moved");
        Check(moved.Skill("fletching").ProficiencyXp.ContainsKey("fletch_arrow_iron") && !moved.Skill("crafting").ProficiencyXp.ContainsKey("craft_arrow_iron"), "proficiency moved");
        Check(moved.Stats.Get(Stat.NodeActions("fletch_arrow_iron")) == 7 && moved.Stats.Get(Stat.NodeActions("fletch_bow_oak")) == 3, "node stats moved (arrows and bows)");
        Check(moved.Stats.Get(Stat.NodeActions("craft_bone_totem_oak")) == 2, "Crafting's own recipes stay");

        // Wiki: Archery lists the arrows; an arrow's page says what it does.
        var w = new Wiki(content);
        bool listed = false;
        foreach (var sec in w.Page(w.Find(WikiKind.Skill, SkillIds.Ranged), g).Sections) if (sec.Title.StartsWith("Arrows")) listed = sec.Lines.Count == 12;
        Check(listed, "Archery wiki lists 12 arrows");
    }

    static void StyleWeapons()
    {
        foreach (var kind in new[] { "bow_", "staff_" })
        {
            string style = kind == "bow_" ? SkillIds.Ranged : SkillIds.Magic;
            int prev = 0, prevLevel = 0;
            foreach (var w in new[] { "normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood" })
            {
                var it = content.Item(kind + w);
                bool bow = kind == "bow_";
                // A bow is carved unstrung from logs (Crafting), then strung (Fletching); a staff is carved blank, then inscribed.
                var recipe = content.Node("crafting", "craft_" + (bow ? "unstrung_" : "blank_") + kind + w);
                Check(it != null && it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == style, kind + w + " is a " + style + " weapon");
                Check(recipe != null && recipe.Inputs[0].ItemId == "log_" + w, kind + w + " is crafted from its logs");
                var strung = content.Node("fletching", "fletch_" + kind + w);
                Check(bow ? strung != null && strung.Inputs.Exists(i => i.ItemId == "bowstring") : strung == null, kind + w + ": bows are strung with a bowstring, staves aren't");
                var inscribe = content.Node("inscription", "inscribe_" + kind + w);
                Check(bow ? inscribe == null : inscribe != null && inscribe.Group == "Staves" && inscribe.Inputs[0].ItemId == "blank_" + kind + w
                    && inscribe.Inputs.Count == 2 && inscribe.Inputs[1].ItemId.StartsWith("glyph_"), kind + w + ": staves are inscribed with glyphs, bows aren't");
                if (!bow && inscribe != null)
                {
                    // The glyph unlocks before the staff that needs it, and inscribing adds value.
                    var glyphNode = content.Node("inscription", "inscribe_" + inscribe.Inputs[1].ItemId.Substring("glyph_".Length));
                    Check(glyphNode != null && glyphNode.LevelRequired <= inscribe.LevelRequired, kind + w + ": its glyph comes first");
                    Check(content.Item("blank_" + kind + w).SellValue < it.SellValue, kind + w + ": inscribing adds value");
                }
                if (it == null) continue;
                Check(Gear.Score(it.Equip) > prev && it.Equip.Level > prevLevel, kind + w + " beats the wood before");
                prev = Gear.Score(it.Equip);
                prevLevel = it.Equip.Level;
            }
            Check(content.Item(kind + "normal").Equip.Level == 1, "the first " + kind + " needs level 1");
        }
        // Craft one and fight with it.
        var g = NewGame(2);
        g.State.Skill("fletching").Xp = XpTable.XpForLevel(10);
        g.State.Bank.Add("unstrung_bow_normal", 1); g.State.Bank.Add("bowstring", 1);
        string why;
        Check(g.StartSkill("fletching", "fletch_bow_normal", out why), "fletch a bow: " + why);
        g.Tick(4.5);
        Check(g.State.Bank.Count("bow_normal") >= 1 && g.Equip("bow_normal"), "made and worn");
        // Carve a blank staff (Crafting), inscribe it with Air glyphs (Inscription), wear it.
        var sg = NewGame(3);
        foreach (var id in new[] { "crafting", "inscription" }) sg.State.Skill(id).Xp = XpTable.XpForLevel(7);
        sg.State.Bank.Add("log_normal", 8); sg.State.Bank.Add("bones", 5); sg.State.Bank.Add("glyph_air", 10);
        Check(sg.StartSkill("crafting", "craft_blank_staff_normal", out why), "carve a blank staff: " + why);
        sg.Tick(sg.ActionSeconds(content.Node("crafting", "craft_blank_staff_normal")) + 0.01);
        sg.StopAction();
        Check(sg.StartSkill("inscription", "inscribe_staff_normal", out why), "inscribe the staff: " + why);
        sg.Tick(sg.ActionSeconds(content.Node("inscription", "inscribe_staff_normal")) + 0.01);
        sg.StopAction();
        Check(sg.State.Bank.Count("staff_normal") == 1 && sg.State.Bank.Count("glyph_air") == 0 && sg.State.Bank.Count("blank_staff_normal") == 0
            && sg.Equip("staff_normal"), "inscribed and worn");

        // v12 saves: craft_staff_X becomes craft_blank_staff_X (action, queue, proficiency, node stats).
        var oldSave = NewGame(4);
        oldSave.State.Skill("crafting").ProficiencyXp["craft_bowstring"] = 40;
        var v12 = Json.ParseObject(SaveSerializer.ToJson(oldSave.State).Replace("\"craft_bowstring\"", "\"craft_staff_oak\"").Replace("\"proficiency\":", "\"mastery\":"));
        v12["version"] = 12L;
        v12["action"] = new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_staff_willow" }, { "timer", 1.0 } };
        v12["queue"] = new List<object> { new Dictionary<string, object> { { "kind", "skill" }, { "skill", "crafting" }, { "node", "craft_staff_yew" }, { "limit", "UntilStops" }, { "minutes", 60L } } };
        var st12 = Json.GetObject(v12, "stats");
        st12["node.actions.craft_staff_oak"] = 4L;
        st12["node.actions.craft_crude_staff"] = 2L;
        var up = SaveSerializer.FromJson(Json.Write(v12, false, null));
        Check(up.CurrentAction != null && up.CurrentAction.SkillId == "crafting" && up.CurrentAction.NodeId == "craft_blank_staff_willow", "v12 action carves the blank");
        Check(up.Queue.Count == 1 && up.Queue[0].NodeId == "craft_blank_staff_yew", "v12 queue step carves the blank");
        Check(up.Skill("crafting").ProficiencyXp.ContainsKey("craft_blank_staff_oak") && !up.Skill("crafting").ProficiencyXp.ContainsKey("craft_staff_oak"), "v12 proficiency moved");
        Check(up.Stats.Get(Stat.NodeActions("craft_blank_staff_oak")) == 4 && up.Stats.Get(Stat.NodeActions("craft_crude_staff")) == 2, "v12 node stats moved, crude staff kept");
        // New skills came with pets, achievements and a wiki page listing the tree.
        foreach (var id in new[] { SkillIds.Ranged, SkillIds.Magic })
        {
            Check(content.PetForSkill(id) != null && content.Achievement("lvl_" + id + "_99") != null, id + " has a pet and achievements");
            var page = new Wiki(content).Page(new Wiki(content).Find(WikiKind.Skill, id), g);
            bool tree = false, weapons = false;
            foreach (var sec in page.Sections) { if (sec.Title.StartsWith("Skill tree")) tree = sec.Lines.Count == 10; if (sec.Title == "Weapons") weapons = sec.Lines.Count == 13; } // tier 0 + crude + one per wood + astral + 3 horn
            Check(tree && weapons, id + " wiki page lists its weapons and skill tree");
        }
        Check(Totems.KindFor(content, SkillIds.Magic) == TotemKind.Combat, "bone totems boost the new styles");
    }

    static void SkillTreeRules()
    {
        Check(Talents.PointsEarned(1) == 0 && Talents.PointsEarned(3) == 1 && Talents.PointsEarned(99) == 33, "a point every 3 levels");
        Check(Talents.NextPointLevel(1) == 3 && Talents.NextPointLevel(3) == 6 && Talents.NextPointLevel(99) == 0, "next point level");
        foreach (var id in CombatStyle.Skills)
        {
            var tree = content.TalentsFor(id);
            int ranks = 0;
            foreach (var t in tree) ranks += t.MaxRank;
            Check(tree.FindAll(t => t.Side == 0).Count == 9 && ranks > Talents.PointsEarned(99), id + " tree: 9 talents in its branches, more ranks than points (a choice)");
            Check(tree.FindAll(t => t.Side != 0).Count == (id == SkillIds.Melee ? 0 : 1), id + ": a side node for the styles that use ammo");
        }
        var g = NewGame();
        var st = g.State;
        string why;
        int changes = 0;
        g.TalentsChanged += () => changes++;
        Check(!g.LearnTalent("melee_might", out why) && why == "No skill points: the next one is at Melee level 3", "no points at level 1: " + why);
        Check(!g.LearnTalent("nope", out why), "unknown talent");
        st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        Check(Talents.PointsFree(content, st, SkillIds.Melee) == 10 && Talents.PointsFree(content, st, SkillIds.Magic) == 0, "points are per style");
        Check(!g.LearnTalent("melee_weapon_proficiency", out why) && why == "Needs Might rank 3", "needs the talent above: " + why);
        Check(!g.LearnTalent("magic_arcane_power", out why), "melee points don't buy magic talents");
        for (int i = 0; i < 5; i++) Check(g.LearnTalent("melee_might", out why), "might rank " + (i + 1) + ": " + why);
        Check(!g.LearnTalent("melee_might", out why) && why == "Already at rank 5", "max rank: " + why);
        for (int i = 0; i < 5; i++) Check(g.LearnTalent("melee_weapon_proficiency", out why), "weapon proficiency: " + why);
        Check(Talents.PointsFree(content, st, SkillIds.Melee) == 0 && Talents.PointsSpent(content, st, SkillIds.Melee) == 10 && changes == 10, "ten spent");
        Check(!g.LearnTalent("melee_iron_skin", out why) && why.StartsWith("No skill points"), "out of points: " + why);
        Check(st.Stats.Get(Stat.TalentRanks) == 10, "stat counts ranks");

        // Saved, and bad data is dropped or harmless.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Talents.Rank(back, "melee_might") == 5 && Talents.Rank(back, "melee_weapon_proficiency") == 5 && back.Talents.Count == 2, "talents saved");
        st.Talents["gone_talent"] = 4;
        st.Talents["melee_frenzy"] = -2;
        back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Talents.PointsSpent(content, back, SkillIds.Melee) == 10 && Talents.Rank(back, "melee_frenzy") == 0, "unknown ids and negative ranks don't count");
        st.Talents.Remove("gone_talent"); st.Talents.Remove("melee_frenzy");
        var old = SaveSerializer.FromJson(File.ReadAllText("Tools/CoreTests/Saves/v3.json"));
        Check(old.Talents.Count == 0, "old saves load with no talents");

        // Reset gives every point back.
        Check(g.ResetTalents(SkillIds.Magic) == 0 && changes == 10, "nothing to reset in another tree");
        Check(g.ResetTalents(SkillIds.Melee) == 10 && st.Talents.Count == 0 && Talents.PointsFree(content, st, SkillIds.Melee) == 10 && changes == 11, "reset refunds");
        Check(Talents.Describe(TalentEffect.Speed, 0.06) == "−6% attack time" && content.Talent("melee_might").Describe(0) == "+4% max hit", "descriptions");
    }

    static void SkillTreeSavesAmmo()
    {
        string why;
        foreach (var x in new[] {
            new { Style = SkillIds.Ranged, Node = "ranged_recover_arrows", Beside = "ranged_scavenger", Above = "ranged_marksman", Weapon = "bow_maple", Horn = "bow_starhorn", Says = "14% of shots use no arrow" },
            new { Style = SkillIds.Magic, Node = "magic_spare_glyphs", Beside = "magic_transmute", Above = "magic_scholar", Weapon = "staff_maple", Horn = "staff_starhorn", Says = "14% of casts use no glyphs" } })
        {
            var t = content.Talent(x.Node);
            Check(t.Side == 1 && t.Requires == x.Beside && t.Describe(1) == x.Says, x.Node + ": " + t.Describe(1));
            var g = ArmourGame(null, x.Weapon, "bandit");
            Check(!g.LearnTalent(x.Node, out why) && why == "Needs " + content.Talent(x.Beside).Name + " rank 3", why);
            foreach (var id in new[] { x.Above, x.Beside }) for (int i = 0; i < 3; i++) Check(g.LearnTalent(id, out why), id + ": " + why);
            Check(CombatLoadout.Of(content, g.State).FreeAmmo == 0, "nothing yet");
            Check(g.LearnTalent(x.Node, out why) && Math.Abs(CombatLoadout.Of(content, g.State).FreeAmmo - 0.14) < 1e-9, "14% a rank: " + why);
            for (int i = 0; i < 4; i++) Check(g.LearnTalent(x.Node, out why), why);
            Check(Math.Abs(CombatLoadout.Of(content, g.State).FreeAmmo - 0.70) < 1e-9, "70% at rank 5");
            int shots = 0;
            g.CombatHit += h => { if (h.ByPlayer && !h.Bleed) shots++; };
            for (int i = 0; i < 12000; i++) { g.State.PlayerHp = 900; g.Tick(0.1); }
            double free = g.State.Stats.Get(Stat.AmmoSaved);
            Check(shots > 300 && Math.Abs(free / shots - 0.70) < 0.05, "about 70% cost nothing: " + free + " of " + shots);
            // With the best horn weapon 90%, and never more (a full Staghorn set would make it 105% for Sorcery).
            g.StopAction("");
            g.State.Bank.Add(x.Horn, 1);
            Check(g.Equip(x.Horn, out why) && Math.Abs(CombatLoadout.Of(content, g.State).FreeAmmo - 0.90) < 1e-9, "90% with a " + x.Horn + ": " + why);
            if (x.Style == SkillIds.Magic)
            {
                foreach (var p in SetOf("staghorn").Pieces) { g.State.Bank.Add(p, 1); Check(g.Equip(p, out why), p + ": " + why); }
                Check(CombatLoadout.Of(content, g.State).FreeAmmo == GameRules.MaxFreeAmmo, "90% is the most");
            }
        }
        // Only the style in use: an archer's node saves a mage nothing.
        var other = ArmourGame(null, "staff_maple");
        foreach (var id in new[] { "ranged_marksman", "ranged_scavenger", "ranged_recover_arrows" }) for (int i = 0; i < 3; i++) Check(other.LearnTalent(id, out why), id + ": " + why);
        Check(CombatLoadout.Of(content, other.State).FreeAmmo == 0, "Archery's node doesn't save glyphs");
    }

    static void SkillTreeCombat()
    {
        var g = NewGame();
        var st = g.State;
        foreach (var id in CombatStyle.Skills) st.Skill(id).Xp = XpTable.XpForLevel(45); // 15 points each
        var m = content.Monster("skeleton");
        int hit0 = CombatFormulas.PlayerMaxHit(content, st);
        double acc0 = CombatFormulas.PlayerHitChance(content, st, m), eva0 = CombatFormulas.MonsterHitChance(content, st, m);
        double kill0 = CombatFormulas.SecondsPerKill(content, st, m);
        for (int i = 0; i < 5; i++) g.LearnTalent("melee_might");
        Check(CombatFormulas.PlayerMaxHit(content, st) == (int)Math.Floor(hit0 * 1.2 + 1e-9), "might: +20% max hit");
        for (int i = 0; i < 3; i++) g.LearnTalent("melee_weapon_proficiency");
        Check(CombatFormulas.PlayerHitChance(content, st, m) > acc0, "weapon proficiency: more hits");
        for (int i = 0; i < 4; i++) g.LearnTalent("melee_frenzy");
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - CombatStyle.AttackSeconds(SkillIds.Melee, st.Level(SkillIds.Melee)) * 0.92) < 1e-9, "frenzy: -8% attack time");
        for (int i = 0; i < 3; i++) g.LearnTalent("melee_iron_skin");
        Check(CombatFormulas.MonsterHitChance(content, st, m) < eva0, "iron skin: hit less");
        Check(CombatFormulas.SecondsPerKill(content, st, m) < kill0 && Talents.PointsFree(content, st, SkillIds.Melee) == 0, "faster kills");
        // Only the tree of the style in use applies.
        for (int i = 0; i < 5; i++) g.LearnTalent("ranged_steady_aim");
        Check(CombatFormulas.PlayerMaxHit(content, st) == (int)Math.Floor(hit0 * 1.2 + 1e-9), "ranged talents don't touch melee");
        st.Bank.Add("bow_normal", 1);
        g.Equip("bow_normal");
        int bowHit = (int)Math.Floor(CombatFormulas.PlayerMaxHit(st.Level(SkillIds.Ranged), content.Item("bow_normal").Equip.Strength) * GameRules.RangedDamage + 1e-9);
        Check(CombatFormulas.PlayerMaxHit(content, st) == bowHit, "with a bow the melee tree is off: " + CombatFormulas.PlayerMaxHit(content, st) + " vs " + bowHit);
        Check(Math.Abs(CombatFormulas.AttackSeconds(content, st) - CombatStyle.AttackSeconds(SkillIds.Ranged, st.Level(SkillIds.Ranged))) < 1e-9, "and so is frenzy");

        // XP talent: same rolls, 10% more style xp (hitpoints xp unchanged).
        var plain = NewGame(9);
        var wise = NewGame(9);
        string why;
        foreach (var x in new[] { plain, wise })
        {
            x.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(99); // maxed, so the extra xp can't change the rolls
            x.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(99);
            if (x == wise) for (int i = 0; i < 5; i++) Check(x.LearnTalent("melee_veteran", out why), "veteran: " + why);
            x.StartCombat("chicken", out why);
            x.Tick(600);
        }
        double start = XpTable.XpForLevel(99);
        Check(Math.Abs((wise.State.Skill(SkillIds.Melee).Xp - start) / (plain.State.Skill(SkillIds.Melee).Xp - start) - 1.1) < 1e-9, "veteran: +10% melee xp");
        Check(Math.Abs(wise.State.Skill(SkillIds.Hitpoints).Xp - plain.State.Skill(SkillIds.Hitpoints).Xp) < 1e-9, "hitpoints xp unchanged");

        // Crits, lifesteal and double loot, with every roll succeeding. Works offline too (same path).
        var l = new Game(content, GameState.CreateNew("p", "T", T0), new LuckyRng()); l.DevOpenAllAreas();
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Hitpoints }) l.State.Skill(id).Xp = XpTable.XpForLevel(60); // 20 points
        foreach (var t in new[] { "melee_veteran", "melee_veteran", "melee_veteran", "melee_plunder", "melee_plunder", "melee_plunder",
            "melee_brutality", "melee_brutality", "melee_iron_skin", "melee_iron_skin", "melee_iron_skin", "melee_bloodthirst", "melee_bloodthirst" })
            Check(l.LearnTalent(t, out why), t + ": " + why);
        Check(Math.Abs(CombatFormulas.CritChance(content, l.State) - 0.04) < 1e-9, "brutality: 4% crits");
        int crits = 0, biggest = 0;
        l.CombatHit += h => { if (h.ByPlayer && h.Crit) { crits++; if (h.AbilityId == null) biggest = Math.Max(biggest, h.Damage); } };
        // Starsteel plate: every monster swing lands here, and its hits roll their min hit, so armour keeps them small.
        foreach (var id in new[] { "starsteel_helmet", "starsteel_platebody", "starsteel_platelegs", "starsteel_gauntlets", "starsteel_boots", "starsteel_shield" }) l.State.Bank.Add(id, 1);
        l.EquipBest();
        PlayerHealth.Ensure(l.Content, l.State);
        PlayerHealth.Hurt(l.Content, l.State, PlayerHealth.Max(l.Content, l.State) / 2); // room for lifesteal to heal
        l.StartCombat("troll", out why);
        OfflineProgress.Apply(l, 600);
        double kills = l.State.Stats.Get(Stat.Kills("troll"));
        Check(kills > 0 && crits > 0 && l.State.Stats.Get(Stat.Crits) == crits, "crits land and are counted: " + crits + ", kills " + kills + ", deaths " + l.State.Stats.Get(Stat.Deaths) + ", hp " + l.State.PlayerHp);
        Check(biggest == CombatFormulas.CritHit(content, l.State) && biggest > CombatFormulas.PlayerMaxHit(content, l.State), "a crit deals 150% of max hit: " + biggest);
        Check(l.State.Stats.Get(Stat.DoubleLoot) == kills && l.State.Stats.Get(Stat.ItemGained("bones")) == kills * 2 * 2, "plunder doubles the loot: " + l.State.Stats.Get(Stat.ItemGained("bones")));
        Check(l.State.Stats.Get(Stat.HpLeeched) > 0, "bloodthirst heals");
        // No natural regen: a wounded fighter stays wounded; only a regen potion (Mint Mending) heals over time.
        var r = NewGame(1);
        r.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(60);
        PlayerHealth.Ensure(r.Content, r.State);
        PlayerHealth.Hurt(r.Content, r.State, 50);
        double hp = PlayerHealth.Current(r.Content, r.State);
        Check(r.StartCombat("chicken", out why), "fight: " + why);
        r.Tick(0.5);
        Check(PlayerHealth.Current(r.Content, r.State) == hp, "no HP regen in a fight without a potion");
        r.State.Bank.Add("mint_mending", 1);
        Check(r.UsePotion("mint_mending", out why), "drink: " + why);
        hp = PlayerHealth.Current(r.Content, r.State);
        r.Tick(0.5);
        double want = PlayerHealth.Max(r.Content, r.State) * 0.01 * 0.5;
        Check(Math.Abs(PlayerHealth.Current(r.Content, r.State) - hp - want) < 1e-6, "Mint Mending: 1% of max HP a second: " + (PlayerHealth.Current(r.Content, r.State) - hp) + " vs " + want);
        // Second Wind: more HP a bite while fighting with Melee.
        var fish = content.Item("trout");
        var w = NewGame(1);
        double plainHeal = PlayerHealth.FoodHeal(content, w.State, fish);
        w.State.Talents["melee_second_wind"] = 4;
        Check(Math.Abs(PlayerHealth.FoodHeal(content, w.State, fish) - plainHeal * 1.2) < 1e-9, "second wind 4: +20% food healing with Melee");
    }

    static string FightRun(string monster, double step, double total, bool food)
    {
        var g = NewGame(11);
        var s = g.State;
        s.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        s.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(20);
        if (food) { s.Bank.Add("wild_berries", 20); g.SetFood("wild_berries"); }
        string why;
        Check(g.StartCombat(monster, out why), "fight " + monster + ": " + why);
        for (double t = 0; t < total - 1e-9; t += step) g.Tick(step);
        return "kills " + s.Stats.Get(Stat.Kills(monster)) + " deaths " + s.Stats.Get(Stat.Deaths) + " eaten " + s.Stats.Get(Stat.FoodEaten)
            + " hp " + PlayerHealth.Current(g.Content, s).ToString("0.000") + " xp " + s.Skill(SkillIds.Melee).Xp.ToString("0.000");
    }

    static void CombatTickSize()
    {
        foreach (var m in new[] { "chicken", "goblin", "bandit" })
            foreach (var food in new[] { false, true })
            {
                string a = FightRun(m, 0.05, 600, food), b = FightRun(m, 60, 600, food), c = FightRun(m, 600, 600, food);
                Check(a == b && b == c, m + (food ? " with food" : "") + ": " + a + " | " + b + " | " + c);
            }
    }

    static void CombatClicksNoPetTime()
    {
        // The rng always rolls 1e-12: every hit lands and any non-zero pet chance drops the pet.
        Func<Game> fight = () =>
        {
            var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 1e-12 });
            g.DevOpenAllAreas();
            string why;
            Check(g.StartCombat(content.MonsterList[0].Id, out why), "fight: " + why);
            return g;
        };
        string melee = content.PetForSkill(SkillIds.Melee).Id, hp = content.PetForSkill(SkillIds.Hitpoints).Id;
        var clicked = fight();
        int clicks = (int)Math.Ceiling(1 / GameRules.ActiveClickFraction);
        for (int i = 0; i < clicks; i++) clicked.ActiveClick();
        var cs = clicked.State;
        Check(cs.Stats.Get(Stat.Hits) == 1, "the clicks made one attack");
        Check(!cs.Pets.ContainsKey(melee) && !cs.Pets.ContainsKey(hp) && cs.Stats.Get(Stat.WishOrbsFound) == 0, "an all-clicks attack earns no pet or orb time");
        Check(cs.Stats.Get(Stat.SkillSeconds(SkillIds.Melee)) == 0, "and no time trained");
        var idle = fight();
        idle.Tick(CombatFormulas.AttackSeconds(content, idle.State) + 1e-6);
        Check(idle.State.Pets.ContainsKey(melee) && idle.State.Pets.ContainsKey(hp), "a waited-out attack still rolls with its full time");
    }

    static void Die(Game g)
    {
        string why;
        Check(g.StartCombat("dragon", out why), "fight the dragon: " + why);
        g.Tick(60);
        Check(g.IsIdle, "died");
    }

    static void ReaperTakesGear()
    {
        var g = DeathGame();
        foreach (var id in new[] { "copper_sword", "copper_helmet", "copper_shield" }) { g.State.Bank.Add(id, 1); Check(g.Equip(id), "wear " + id); }
        ReaperVisit? came = null;
        g.ReaperCame += v => came = v;
        Die(g);
        Check(came == ReaperVisit.Awaits && Reaper.Awaits(g.State), "he came and waits");
        Check(g.ReaperChoices().Count == 3, "he'll take any of the 3 pieces worn: " + g.ReaperChoices().Count);
        string why;
        Check(!g.StartCombat("dragon", out why) && why.Contains("Reaper"), "no fighting while he waits: " + why);
        Check(g.CanStartSkill("woodcutting", "tree_normal") == null, "skilling still works");
        Check(g.GiveToReaper("copper_platebody") != null, "only what you wore");
        Check(g.GiveToReaper("copper_sword") == null, "give him the sword");
        Check(!Reaper.Awaits(g.State) && g.State.Reaper.Keep["copper_sword"] == 1, "the sword is in his Keep");
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == null && g.State.Bank.Count("copper_sword") == 0, "and gone from you");
        Check(Gear.Worn(g.State, EquipSlot.Head) == "copper_helmet", "the rest stays worn");
        Check(g.StartCombat("dragon", out why), "fighting opens again: " + why);
        Check(g.State.Stats.Get(Stat.ReaperTaken) == 1 && !Reaper.Marked(g.State), "counted, and no Mark");

        // An item taken off after death (into the bank) can still be given.
        var g2 = DeathGame();
        g2.State.Bank.Add("copper_helmet", 1);
        g2.Equip("copper_helmet");
        Die(g2);
        g2.Unequip(EquipSlot.Head);
        Check(g2.GiveToReaper("copper_helmet") == null && g2.State.Bank.Count("copper_helmet") == 0, "taken from the bank");

        // Starting a skill puts the combat gear away in its own set: he still wants it.
        var g3 = DeathGame();
        foreach (var id in new[] { "copper_sword", "copper_helmet" }) { g3.State.Bank.Add(id, 1); g3.Equip(id); }
        Die(g3);
        Check(g3.StartSkill("woodcutting", "tree_normal", out why) && Gear.Worn(g3.State, EquipSlot.Head) == null, "chopping, combat gear put away: " + why);
        Check(g3.ReaperChoices().Count == 2 && g3.AcceptReaperMark() != null, "he still wants a piece: " + g3.ReaperChoices().Count);
        Check(g3.GiveToReaper("copper_helmet") == null && g3.OwnedCount("copper_helmet") == 0 && g3.State.Reaper.Keep["copper_helmet"] == 1, "taken out of the loadout");
        Check(g3.OwnedCount("copper_sword") == 1, "the sword stays yours");
        Check(g3.StartCombat("dragon", out why) && Gear.Worn(g3.State, EquipSlot.Weapon) == "copper_sword" && Gear.Worn(g3.State, EquipSlot.Head) == null, "back in what's left: " + why);
    }

    /// <summary>A fight that can't start (no arrows) leaves the skill's gear on.</summary>
    static void FailedFightKeepsGear()
    {
        var g = NewGame();
        string why, bow = null, outfit = null;
        foreach (var it in content.ItemList)
        {
            if (it.Equip == null) continue;
            if (bow == null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == SkillIds.Ranged && it.Id != "slingshot") bow = it.Id;
            if (outfit == null && it.Equip.Covers != null && Outfits.WrongSet(content, it.Id, "woodcutting") == null && Outfits.WrongSet(content, it.Id, SkillIds.Melee) != null) outfit = it.Id;
        }
        g.DevSetAllLevels(99);
        g.State.CombatStyle = SkillIds.Ranged;
        g.State.Bank.Add(bow, 1);
        g.State.Bank.Add(outfit, 1);
        Check(g.EquipTo(SkillIds.Ranged, 0, bow, out why), "a bow in the Archery set: " + why);
        Check(g.StartSkill("woodcutting", "tree_normal", out why) && g.EquipTo("woodcutting", 0, outfit, out why), "chopping in " + outfit + ": " + why);
        string worn = g.WornGearSet;
        Check(!g.StartCombat(content.MonsterList[0].Id, out why) && why != null, "no arrows, no fight: " + why);
        Check(g.CurrentAction is SkillAction && g.WornGearSet == worn && Gear.Worn(g.State, content.Item(outfit).Equip.Slot) == outfit, "still chopping in the outfit");
        Check(g.OwnedCount(bow) == 1, "the bow is still in its set");
    }

    static void ReaperKeepToll()
    {
        var item = content.Item("copper_platebody");
        Check(Reaper.Toll(item) == Math.Max(GameRules.ReaperTollMin, (long)Math.Ceiling(item.SellValue * GameRules.ReaperTollShare)), "toll is a share of the value");
        Check(Reaper.Toll(content.Item("log_normal")) == GameRules.ReaperTollMin, "never below the minimum");
        var g = DeathGame();
        g.State.Bank.Add("copper_platebody", 1);
        g.Equip("copper_platebody");
        Die(g);
        g.GiveToReaper("copper_platebody");
        long toll = Reaper.Toll(item);
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        Check(g.ReclaimFromReaper("copper_platebody") != null, "no coins, no toll");
        g.State.Bank.Add(ItemIds.Coins, toll);
        double gained = g.State.Stats.Get(Stat.ItemGained("copper_platebody"));
        Check(g.ReclaimFromReaper("copper_platebody") == null, "pay the toll");
        Check(g.State.Coins == 0 && g.State.Bank.Count("copper_platebody") == 1 && g.State.Reaper.Keep.Count == 0, "coins for the item");
        Check(g.State.Stats.Get(Stat.ItemGained("copper_platebody")) == gained, "a return, not a new find");
        Check(g.State.Stats.Get(Stat.ReaperTolls) == 1 && g.State.Stats.Get(Stat.ReaperCoins) == toll, "counted");
        Check(g.ReclaimFromReaper("copper_platebody") != null, "nothing left to buy back");
    }

    static void ReaperMark()
    {
        var g = DeathGame();
        ReaperVisit? came = null;
        g.ReaperCame += v => came = v;
        Die(g);
        Check(came == ReaperVisit.Mark && !Reaper.Awaits(g.State), "nothing worn: no waiting, a Mark");
        Check(g.State.Reaper.MarkSeconds == GameRules.ReaperMarkSeconds, "for the full time");
        Check(Reaper.XpMultiplier(g.Content, g.State, SkillIds.Melee) == 1 - GameRules.ReaperMarkXpCut
            && Reaper.XpMultiplier(g.Content, g.State, SkillIds.Hitpoints) < 1, "combat XP is cut");
        Check(Reaper.XpMultiplier(g.Content, g.State, "woodcutting") == 1, "skilling XP isn't");
        double before = g.State.Skill(SkillIds.Melee).Xp;
        g.AddXp(SkillIds.Melee, 100);
        Check(Math.Abs(g.State.Skill(SkillIds.Melee).Xp - before - 100 * (1 - GameRules.ReaperMarkXpCut)) < 1e-6, "half the xp");
        Check(g.State.Stats.Get(Stat.ReaperXpLost) > 0, "the lost xp is counted");

        // Only fighting runs it down.
        string why;
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Tick(300);
        Check(g.State.Reaper.MarkSeconds == GameRules.ReaperMarkSeconds, "skilling doesn't run it down");
        var dummy = g.Content.MonsterList[0];
        Check(g.StartCombat(dummy.Id, out why), "fight: " + why);
        g.Tick(100);
        Check(Math.Abs(g.State.Reaper.MarkSeconds - (GameRules.ReaperMarkSeconds - 100)) < 1e-6, "fighting does: " + g.State.Reaper.MarkSeconds);
        g.Tick(GameRules.ReaperMarkSeconds);
        Check(!Reaper.Marked(g.State) && Reaper.XpMultiplier(g.Content, g.State, SkillIds.Melee) == 1, "it runs out");
    }

    static void ReaperOfferGone()
    {
        var g = DeathGame();
        g.State.Bank.Add("copper_sword", 1);
        g.Equip("copper_sword");
        Die(g);
        Check(g.AcceptReaperMark() != null, "no Mark while he can still take the sword");
        g.Unequip(EquipSlot.Weapon);
        g.State.Bank.Take("copper_sword", 1); // sold since
        Check(g.ReaperChoices().Count == 0, "nothing left to give");
        Check(g.AcceptReaperMark() == null && !Reaper.Awaits(g.State) && Reaper.Marked(g.State), "he settles for the Mark");
    }

    /// <summary>Hitpoints' Survival tree: points from Hitpoints levels, always on, and each of its nine effects.</summary>
    static void SurvivalTree()
    {
        var tree = content.TalentsFor(SkillIds.Hitpoints);
        Check(tree.Count == 9 && Talents.HasTree(SkillIds.Hitpoints) && !Talents.HasTree("mining"), "nine talents; Hitpoints has a tree, Mining doesn't");
        var g = NewGame();
        var st = g.State;
        g.DevSetLevel(SkillIds.Hitpoints, 9); // 3 points
        Check(Talents.PointsFree(content, st, SkillIds.Hitpoints) == 3 && g.CanLearnTalent("hitpoints_thick_hide") == null, "points from Hitpoints levels");
        Check(g.CanLearnTalent("hitpoints_hardy") != null, "Hardy needs Thick Hide 3 first");

        // Thick Hide: +3% max HP a rank, whatever the weapon.
        double baseMax = PlayerHealth.Max(content, st);
        for (int i = 0; i < 3; i++) Check(g.LearnTalent("hitpoints_thick_hide"), "learn Thick Hide " + (i + 1));
        Check(Math.Abs(PlayerHealth.Max(content, st) - baseMax * 1.09) < 1e-9, "Thick Hide 3: +9% max HP: " + PlayerHealth.Max(content, st));
        Check(g.CanLearnTalent("hitpoints_hardy") != null && g.CanLearnTalent("hitpoints_hardy").StartsWith("No skill points"), "Hardy open, but no points left");
        Check(g.ResetTalents(SkillIds.Hitpoints) == 3 && PlayerHealth.Max(content, st) == baseMax, "reset refunds and takes the HP back");

        // Hardy and Last Stand: less damage taken; Last Stand only under 25% HP; never more than half off.
        st.Talents["hitpoints_hardy"] = 5;
        st.PlayerHp = PlayerHealth.Max(content, st);
        Check(Math.Abs(PlayerHealth.DamageTaken(content, st) - 0.9) < 1e-9, "Hardy 5: 10% less damage");
        st.Talents["hitpoints_last_stand"] = 5;
        Check(Math.Abs(PlayerHealth.DamageTaken(content, st) - 0.9) < 1e-9, "Last Stand idle above 25% HP");
        st.PlayerHp = PlayerHealth.Max(content, st) * 0.2;
        Check(Math.Abs(PlayerHealth.DamageTaken(content, st) - 0.6) < 1e-9, "Last Stand 5 under 25% HP: 40% off in all");
        Check(Math.Abs(PlayerHealth.DamageTakenSteady(content, st) - 0.9) < 1e-9, "forecasts count Hardy only");

        // Hearty Appetite and Light Eater: more HP a bite; a saved bite leaves the food in the bank.
        var fish = content.Item("trout");
        st.Talents["hitpoints_hearty_appetite"] = 5;
        Check(Math.Abs(PlayerHealth.FoodHeal(content, st, fish) - fish.Heal * 1.3) < 1e-9, "Hearty Appetite 5: +30% healing");
        st.Talents["hitpoints_light_eater"] = 5;
        foreach (var roll in new[] { 0.0, 0.99 })
        {
            var x = new Game(content, GameState.CreateNew("le", "L", T0), new FixedRng { Value = roll });
            foreach (var kv in st.Talents) x.State.Talents[kv.Key] = kv.Value;
            x.State.Bank.Add("trout", 5);
            x.SetFood("trout");
            PlayerHealth.Ensure(content, x.State);
            x.State.PlayerHp = 1;
            Check(x.EatFood() == null, "eat");
            Check(x.State.Bank.Count("trout") == (roll < 0.2 ? 5 : 4) && x.State.Stats.Get(Stat.FoodSaved) == (roll < 0.2 ? 1 : 0),
                "Light Eater 5 (20%): roll " + roll + " leaves " + x.State.Bank.Count("trout"));
        }
        Check(Math.Abs(PlayerHealth.FoodValue(content, st, fish) - fish.Heal * 1.3 / 0.8) < 1e-9, "food forecasts count saved bites");

        // Watchful: the auto-eat line rises 3% a rank (capped); Shake It Off: 8s off the knock-out a rank.
        Check(PlayerHealth.AutoEatAt(content, st) == GameRules.AutoEatThreshold, "auto-eat line starts at 40%");
        st.Talents["hitpoints_watchful"] = 5;
        Check(Math.Abs(PlayerHealth.AutoEatAt(content, st) - 0.55) < 1e-9, "Watchful 5: eat below 55%");
        st.Talents["hitpoints_shake_it_off"] = 5;
        Check(PlayerHealth.KnockoutSeconds(content, st) == GameRules.KnockoutStunSeconds - 40, "Shake It Off 5: 40s off");

        // Hearty Appetite stacks with the style's own food talent (Second Wind for Melee).
        st.Talents["melee_second_wind"] = 1;
        Check(Math.Abs(PlayerHealth.FoodHealBonus(content, st) - 0.35) < 1e-9, "Hearty Appetite 5 + Second Wind 1: +35% food healing");
        st.Talents.Remove("melee_second_wind");

        // Steady Breath: after a kill, eat up to 8% a rank above the auto-eat line (capped), never wasting a bite.
        Check(PlayerHealth.RestEatAt(content, st) == 0, "no after-kill eating without Steady Breath");
        st.Talents["hitpoints_steady_breath"] = 2;
        Check(Math.Abs(PlayerHealth.RestEatAt(content, st) - 0.71) < 1e-9, "Steady Breath 2 with Watchful 5: eat after a kill below 71%");
        st.Talents["hitpoints_steady_breath"] = 5;
        Check(PlayerHealth.RestEatAt(content, st) == GameRules.MaxRestEatThreshold, "after-kill line capped at 90%");
    }

    /// <summary>Steady Breath: after a kill you eat back up towards its line (above the auto-eat line), whole bites only.</summary>
    static void SurvivalRestEat()
    {
        string why;
        foreach (bool talent in new[] { false, true })
        {
            var g = NewGame(3);
            var st = g.State;
            st.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(30);
            st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
            st.Bank.Add("trout", 100);
            g.SetFood("trout");
            if (talent) st.Talents["hitpoints_steady_breath"] = 5;
            PlayerHealth.Ensure(content, st);
            double max = PlayerHealth.Max(content, st), heal = PlayerHealth.FoodHeal(content, st, content.Item("trout"));
            st.PlayerHp = max * 0.5; // above the auto-eat line: only Steady Breath eats here
            Check(g.StartCombat("chicken", out why), "fight: " + why);
            while (st.Stats.Get(Stat.Kills("chicken")) == 0) g.Tick(0.1);
            double hp = PlayerHealth.Current(content, st);
            if (!talent) { Check(st.Stats.Get(Stat.FoodEaten) == 0, "without Steady Breath nothing is eaten above the line"); continue; }
            Check(st.Stats.Get(Stat.FoodEaten) == 1, "Steady Breath takes a bite after the kill (one: eating waits " + GameRules.EatSeconds + "s)");
            Check(hp <= max && Math.Abs(hp - (max * 0.5 + heal)) < 1e-6, "one whole bite: " + hp + " / " + max);
        }
    }

    /// <summary>Undying: a killing blow leaves you on 1 HP instead, once a fight; the next one kills.</summary>
    static void SurvivalUndying()
    {
        Func<bool, Game> fight = undying =>
        {
            var g = new Game(content, GameState.CreateNew("u", "U", T0), new FixedRng { Value = 0 }); // every hit lands, max damage
            g.DevOpenAllAreas();
            if (undying) g.State.Talents["hitpoints_undying"] = 1;
            string why;
            Check(g.StartCombat("elder_drake", out why), "fight: " + why);
            for (int i = 0; i < 400 && g.State.Stats.Get(Stat.Deaths) == 0; i++) g.Tick(0.25);
            return g;
        };
        var plain = fight(false);
        Check(plain.State.Stats.Get(Stat.Deaths) == 1 && plain.State.Stats.Get(Stat.Undying) == 0, "no Undying: the first hit kills");
        var saved = fight(true);
        Check(saved.State.Stats.Get(Stat.Deaths) == 1 && saved.State.Stats.Get(Stat.Undying) == 1, "Undying: up once on 1 HP, then the next hit kills");
    }

    /// <summary>The shop's training supplies: rations, training ammo and a training set per style, all below tier 1.</summary>
    static void TrainingSupplies()
    {
        var rations = new[] { "hardtack", "trail_biscuit", "trail_ration", "field_ration", "soldiers_ration" };
        for (int i = 0; i < rations.Length; i++)
        {
            var r = content.Item(rations[i]);
            Check(r != null && r.Category == ItemCategory.Food && r.Heal == 10 * (i + 1) && r.ShopSkill == SkillIds.Hitpoints && r.ShopPrice > r.SellValue,
                rations[i] + ": a Hitpoints shop ration healing " + 10 * (i + 1));
        }

        // Each training piece is shop-only, level 1, has no armour tier, and every bonus is under its tier 1 piece's.
        var pairs = new[,] {
            { "training_sword", "copper_sword" }, { "training_helmet", "copper_helmet" }, { "training_platebody", "copper_platebody" }, { "training_platelegs", "copper_platelegs" },
            { "training_coif", "leather_coif" }, { "training_body", "leather_body" }, { "training_chaps", "leather_chaps" },
            { "training_hat", "linen_hat" }, { "training_robe_top", "linen_robe_top" }, { "training_robe_bottom", "linen_robe_bottom" } };
        for (int i = 0; i < pairs.GetLength(0); i++)
        {
            var t = content.Item(pairs[i, 0]); var one = content.Item(pairs[i, 1]);
            Check(t != null && t.Equip != null && t.ShopPrice > t.SellValue && t.Equip.Level == 1 && t.Equip.ArmourTier == ArmourTiers.None
                && t.Equip.Slot == one.Equip.Slot && t.Equip.SkillId == one.Equip.SkillId, pairs[i, 0] + ": shop-only level 1 gear, no armour tier, same slot and style as " + pairs[i, 1]);
            Check(t.Equip.Accuracy + t.Equip.Strength + t.Equip.Defence > 0 && t.Equip.Accuracy <= one.Equip.Accuracy && t.Equip.Strength <= one.Equip.Strength
                && t.Equip.Defence <= one.Equip.Defence && t.Equip.Accuracy + t.Equip.Strength + t.Equip.Defence < one.Equip.Accuracy + one.Equip.Strength + one.Equip.Defence,
                pairs[i, 0] + ": between nothing and " + pairs[i, 1]);
        }
        var wooden = content.Item("wooden_sword").Equip; var sword = content.Item("training_sword").Equip;
        Check(sword.Accuracy > wooden.Accuracy && sword.Strength > wooden.Strength, "the training sword beats the tier 0 wooden sword");

        var g = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 });
        var st = g.State;
        string why;
        st.Bank.Add(ItemIds.Coins, 100);
        long coins = st.Coins;
        Check(g.BuySupply("training_sword", 1, out why) && st.Bank.Count("training_sword") == 1 && st.Coins == coins - content.Item("training_sword").ShopPrice, "buy a training sword: " + why);
        Check(g.Equip("training_sword") && CombatStyle.Of(content, st) == SkillIds.Melee, "it's a Melee weapon");
        Check(g.BuySupply("training_platebody", 1, out why) && g.Equip("training_platebody") && ArmourTiers.Of(content, st) == ArmourTiers.None, "training armour is worn at no tier: " + why);

        // Training ammo is the weakest: any crafted arrow or Air Bolt's glyphs win.
        st.Bank.Add("arrow_training", 5);
        st.Bank.Add("bow_normal", 1);
        g.Equip("bow_normal");
        Check(Arrows.Firing(content, st).Id == "arrow_training", "training arrows fire when they're all you have");
        st.Bank.Add("arrow_wooden", 5);
        Check(Arrows.Firing(content, st).Id == "arrow_wooden", "wooden arrows beat training arrows");
        st.Bank.Add("glyph_training", 5);
        Check(Spells.BestCastable(content, st).Id == "training_bolt", "training glyphs cast Training Bolt");
        st.Bank.Add("glyph_air", 5);
        Check(Spells.BestCastable(content, st).Id == "air_bolt", "Air Bolt beats Training Bolt");
        var tb = content.Spell("training_bolt"); var ab = content.Spell("air_bolt");
        var ta = content.Item("arrow_training").Arrow; var wa = content.Item("arrow_wooden").Arrow;
        Check(tb.MaxHit < ab.MaxHit && tb.Accuracy < ab.Accuracy && ta.MaxHit < wa.MaxHit && ta.Accuracy < wa.Accuracy, "training ammo hits weaker than the first crafted tier");
    }
}
