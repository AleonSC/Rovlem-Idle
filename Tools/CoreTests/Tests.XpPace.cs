using System;
using System.Collections.Generic;
using Lemrov;

// How long every skill takes to level 99, and what Archery and Sorcery cost to supply (owner, 2026-12-25).
// LEMROV_XP_HOURS=1 prints the tables.
static partial class Tests
{
    /// <summary>The work behind one item: seconds of your own actions from nothing, and the XP they gave on the way, by skill.</summary>
    sealed class Work
    {
        public double Seconds;
        public readonly Dictionary<string, double> Xp = new Dictionary<string, double>();

        public void Add(Work w, double times)
        {
            Seconds += w.Seconds * times;
            foreach (var x in w.Xp) AddXp(x.Key, x.Value * times);
        }

        public void AddXp(string skillId, double xp)
        {
            double had;
            Xp.TryGetValue(skillId, out had);
            Xp[skillId] = had + xp;
        }

        public double XpIn(string skillId) { double x; return Xp.TryGetValue(skillId, out x) ? x : 0; }
    }

    /// <summary>A node's action at base speed: seconds and XP. Thieving as you unlock each mark, with no stealth but your
    /// level's: failures give a quarter of the XP and stun you.</summary>
    static void BaseAction(NodeDef n, int level, out double seconds, out double xp, out double success)
    {
        success = n.Theft != null ? TheftDef.Chance(n, level) : 1;
        seconds = n.ActionSeconds + (n.Theft != null ? (1 - success) * n.Theft.StunSeconds : 0);
        xp = n.Xp * (success + (n.Theft != null ? (1 - success) * GameRules.TheftFailXp : 0));
    }

    /// <summary>The materials of one action, or null if one can't be had by working for it (only plots and pens give it).</summary>
    static Work InputWork(NodeDef n, Dictionary<string, Work> items)
    {
        var sum = new Work();
        for (int i = 0; i < n.Inputs.Count; i++)
        {
            if (i == 0 && n.Materials.Count > 0) // any one of them: the one that takes the least work per output
            {
                Work best = null;
                double yield = 1;
                foreach (var m in n.Materials)
                {
                    Work w;
                    if (items.TryGetValue(m.ItemId, out w) && (best == null || w.Seconds / m.Yield < best.Seconds / yield)) { best = w; yield = m.Yield; }
                }
                if (best == null) return null;
                sum.Add(best, n.Inputs[0].Count / yield);
                continue;
            }
            Work input;
            if (!items.TryGetValue(n.Inputs[i].ItemId, out input)) return null;
            sum.Add(input, n.Inputs[i].Count);
        }
        return sum;
    }

    static bool Worked(NodeDef n) { return !n.Plot && !n.Animal && n.QuestId == null && n.Butchers == null && !n.SiftsSeeds && n.Repair == 0; }

    /// <summary>The least work behind every item, from nodes, fights (KillsPerHour) and the shop (no time).</summary>
    static Dictionary<string, Work> ItemWork()
    {
        var items = new Dictionary<string, Work>();
        foreach (var it in content.ItemList) if (it.ShopPrice > 0) items[it.Id] = new Work();
        Action<string, Work> offer = (id, w) =>
        {
            Work had;
            if (!items.TryGetValue(id, out had) || w.Seconds < had.Seconds - 1e-9) items[id] = w;
        };
        foreach (var m in content.MonsterList)
        {
            double kill = 3600 / KillsPerHour(m);
            foreach (var d in Drop.Listed(m.Drops)) offer(d.ItemId, new Work { Seconds = kill / (d.Chance * (d.Min + d.Max) / 2.0) });
        }
        for (int round = 0; round < 12; round++) // the longest chain is well under 12 steps
            foreach (var s in content.SkillList)
                foreach (var n in s.Nodes)
                {
                    if (!Worked(n)) continue;
                    var input = InputWork(n, items);
                    if (input == null) continue;
                    double seconds, xp, success;
                    BaseAction(n, n.LevelRequired, out seconds, out xp, out success);
                    foreach (var d in Drop.Listed(n.Outputs))
                    {
                        double count = success * d.Chance * (d.Min + d.Max) / 2.0;
                        if (count <= 0) continue;
                        var w = new Work { Seconds = seconds / count };
                        w.Add(input, 1 / count);
                        w.AddXp(s.Id, xp / count);
                        offer(d.ItemId, w);
                    }
                }
        return items;
    }

    /// <summary>Hours from level 1 to 99, always on the level's best XP an hour.</summary>
    static double HoursTo99(Func<int, double> xpPerHour)
    {
        double hours = 0;
        for (int l = 1; l < XpTable.MaxLevel; l++) hours += (XpTable.XpForLevel(l + 1) - XpTable.XpForLevel(l)) / xpPerHour(l);
        return hours;
    }

    /// <summary>The best XP an hour a skill's own actions give at a level, their materials gathered and made by you
    /// (<paramref name="items"/>), or already in the bank (null).</summary>
    static double BestXp(SkillDef s, int level, Dictionary<string, Work> items)
    {
        double best = 0;
        foreach (var n in s.Nodes)
        {
            if (!Worked(n) || n.LevelRequired > level) continue;
            double seconds, xp, success;
            BaseAction(n, level, out seconds, out xp, out success);
            if (items != null)
            {
                var input = InputWork(n, items);
                if (input == null) continue;
                seconds += input.Seconds;
                xp += input.XpIn(s.Id);
            }
            best = Math.Max(best, xp * 3600 / seconds);
        }
        return best;
    }

    /// <summary>XP an hour of chores (<paramref name="chore"/> XP an hour) with every plot or pen slot full of the best thing it can hold at
    /// a level, and pen animals tended to 100 before each harvest where that pays more than the chore.</summary>
    static double FullBedsXp(SkillDef s, int level, double chore)
    {
        double sum = chore;
        for (int tier = 0; tier < 3; tier++)
        {
            double best = 0;
            foreach (var n in s.Nodes)
                if ((n.Plot ? n.Group == ContentDb.FarmTierGroups[tier] : n.Animal && n.RareOf == null && n.PenTier == tier) && n.LevelRequired <= level)
                    best = Math.Max(best, n.Xp * 3600 / n.ActionSeconds);
            sum += best * (s.HasPens ? GameRules.PenSlotsPerTier : GameRules.FarmPlotsPerTier);
            if (!s.HasPens) continue;
            double tends = 0; // an hour, for this pen
            for (int k = 0; k < 3; k++)
                tends += GameRules.PenSlotsPerTier * 3600 / GameRules.PenHarvestSeconds * Math.Ceiling(100 * GameRules.PenHarvestSeconds / 3600 / GameRules.NeedEmptyHours[k] / GameRules.CareAmount((CareKind)k));
            double tendXp = best * GameRules.PenHarvestSeconds / 3600 * GameRules.TendXpShare;
            sum += Math.Max(0, tends * (tendXp - chore * GameRules.TendSeconds[tier] / 3600));
        }
        return sum;
    }

    static readonly int[] FightLevels = { 1, 8, 15, 25, 40, 52, 65, 70, 80, 90, 94, 98 };

    /// <summary>Someone of a level in a style, with Hitpoints to match and the best gear, arrows and spell made or dropped by then.</summary>
    static Game Fighter(string style, int level, Dictionary<string, Work> items)
    {
        var g = NewGame(1, false);
        g.State.Skill(style).Xp = XpTable.XpForLevel(level);
        g.State.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(Math.Max(10, level));
        g.State.CombatStyle = style;
        foreach (var it in content.ItemList)
        {
            if (it.Arrow != null || it.Id.StartsWith("glyph_")) g.State.Bank.Add(it.Id, 1000000);
            if (it.Equip == null || it.Equip.Level > level || it.Equip.NoAmmo || !items.ContainsKey(it.Id)) continue;
            if (it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId != style) continue;
            g.State.Bank.Add(it.Id, 1);
        }
        string weapon = null;
        foreach (var it in content.ItemList)
            if (it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && g.State.Bank.Count(it.Id) > 0
                && (weapon == null || it.Equip.Strength > content.Item(weapon).Equip.Strength)) weapon = it.Id;
        g.Equip(weapon);
        g.EquipBest();
        if (style == SkillIds.Magic) { var sp = Spells.BestCastable(content, g.State); if (sp != null) g.SetSpell(sp.Id); }
        return g;
    }

    /// <summary>A style's damage an hour at a level, on whichever monster of up to that level takes most (what its XP, Hitpoints
    /// and Slayer all come from).</summary>
    static double DamagePerHour(string style, int level, Dictionary<string, Work> items)
    {
        var g = Fighter(style, level, items);
        double best = 0;
        foreach (var m in content.MonsterList)
            if (m.CombatLevel <= Math.Max(3, level) && !m.Id.EndsWith("_dummy") && content.DungeonOf(m.Id) == null)
                best = Math.Max(best, 3600 / CombatFormulas.SecondsPerKill(content, g.State, m) * m.Hitpoints);
        return best;
    }

    /// <summary>Hours of gathering and making behind the arrows or glyphs of an hour's attacks, with the level's skill points
    /// in the side node that saves ammo (<paramref name="node"/>) or none spent.</summary>
    static double AmmoHours(string style, int level, Dictionary<string, Work> items, bool node = false)
    {
        var g = Fighter(style, level, items);
        if (node)
        {
            var saves = content.TalentsFor(style).Find(t => t.Effect == TalentEffect.FreeAmmo);
            var beside = content.Talent(saves.Requires);
            foreach (var id in new[] { beside.Requires, beside.Id }) for (int i = 0; i < saves.RequiresRank; i++) g.LearnTalent(id);
            while (g.LearnTalent(saves.Id)) { }
        }
        var lo = CombatLoadout.Of(content, g.State);
        double seconds = 0;
        if (lo.Spell != null) foreach (var glyph in lo.Spell.Glyphs) seconds += glyph.Count * items[glyph.ItemId].Seconds;
        if (lo.Arrow != null) seconds += items[lo.Arrow.Id].Seconds;
        Check(seconds > 0, style + " at " + level + " fires arrows or casts a spell");
        return seconds * (1 - lo.FreeAmmo) / CombatFormulas.AttackSeconds(content, g.State);
    }

    /// <summary>Sorcery costs about what Archery does to keep up: an hour's glyphs take at most half more work than an hour's
    /// arrows at the same level (only the first levels take more at all), and never over 3 hours.</summary>
    static void AmmoWork()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_XP_HOURS") == "1";
        var items = ItemWork();
        foreach (int level in FightLevels)
        {
            double arrows = AmmoHours(SkillIds.Ranged, level, items), glyphs = AmmoHours(SkillIds.Magic, level, items);
            if (print) Console.WriteLine(string.Format("  level {0,-3} an hour of arrows {1:0.00} h, of glyphs {2:0.00} h", level, arrows, glyphs));
            Check(glyphs <= arrows * 1.5 && glyphs <= 3, "level " + level + ": an hour of glyphs takes " + glyphs.ToString("0.00") + " hours, of arrows " + arrows.ToString("0.00"));
        }
    }

    /// <summary>The lowest level each item can be had at: made or gathered (its own ingredients too), dropped by a monster
    /// (its combat level), bought, or found inside another item (a bird nest). <paramref name="steady"/>: only what gives one
    /// at least every other time, not a lucky find.</summary>
    static Dictionary<string, int> ItemLevels(bool steady)
    {
        var at = new Dictionary<string, int>();
        Action<Drop, int> offer = (d, level) =>
        {
            int had;
            if (d.ItemId == null || steady && d.Chance * (d.Min + d.Max) / 2.0 < 0.5) return;
            if (!at.TryGetValue(d.ItemId, out had) || level < had) at[d.ItemId] = level;
        };
        foreach (var it in content.ItemList) if (it.ShopPrice > 0) offer(new Drop(it.Id), 1);
        foreach (var m in content.MonsterList) foreach (var d in Drop.Listed(m.Drops)) offer(d, Math.Max(1, m.CombatLevel));
        for (int round = 0; round < 14; round++)
        {
            foreach (var s in content.SkillList)
                foreach (var n in s.Nodes)
                {
                    int level = n.LevelRequired;
                    for (int i = 0; i < n.Inputs.Count; i++) level = Math.Max(level, InputLevel(n, i, at));
                    if (n.QuestId == null && level <= XpTable.MaxLevel) foreach (var d in Drop.Listed(n.Outputs)) offer(d, level);
                }
            foreach (var it in content.ItemList)
                if (it.Contents != null && at.ContainsKey(it.Id)) foreach (var d in Drop.Listed(it.Contents)) offer(d, at[it.Id]);
        }
        return at;
    }

    /// <summary>The lowest level a recipe's ingredient can be had at (any one of its materials for the first), over 99 if nothing gives it.</summary>
    static int InputLevel(NodeDef n, int input, Dictionary<string, int> at)
    {
        int level = XpTable.MaxLevel + 1, l;
        if (input == 0 && n.Materials.Count > 0) { foreach (var m in n.Materials) if (at.TryGetValue(m.ItemId, out l)) level = Math.Min(level, l); }
        else if (at.TryGetValue(n.Inputs[input].ItemId, out l)) level = l;
        return level;
    }

    /// <summary>
    /// A recipe opens at most 9 levels before you can have all its ingredients, and gear is made at most 12 levels after
    /// it can be worn, or, where its ingredients come later than that (not counting lucky finds), at most 5 after them (owner, 2026-12-25).
    /// </summary>
    static void LevelsLineUp()
    {
        Dictionary<string, int> at = ItemLevels(false), steady = ItemLevels(true);
        foreach (var s in content.SkillList)
            foreach (var n in s.Nodes)
            {
                if (n.QuestId != null) continue;
                int needs = 1;
                for (int i = 0; i < n.Inputs.Count; i++)
                {
                    int l = InputLevel(n, i, at);
                    needs = Math.Max(needs, InputLevel(n, i, steady));
                    Check(l <= n.LevelRequired + 9, n.Id + " opens at " + n.LevelRequired + ", but " + n.Inputs[i].ItemId + " comes at " + l);
                }
                var made = n.Inputs.Count > 0 && n.Outputs.Count > 0 ? content.Item(n.Outputs[0].ItemId) : null;
                if (made == null || made.Equip == null || made.Equip.Level <= 1) continue;
                int latest = Math.Max(made.Equip.Level + 12, needs + 5);
                Check(n.LevelRequired <= latest, made.Id + " is worn at " + made.Equip.Level + " and its ingredients come at " + needs + ", but it is made at " + n.LevelRequired);
            }
    }

    static double Between(double[] at, int level)
    {
        for (int i = 1; i < FightLevels.Length; i++)
            if (level <= FightLevels[i])
                return at[i - 1] + (at[i] - at[i - 1]) * (level - FightLevels[i - 1]) / (FightLevels[i] - FightLevels[i - 1]);
        return at[at.Length - 1];
    }

    /// <summary>
    /// Every skill takes 250 to 500 hours to 99 (GameRules.HoursTo99Min, HoursTo99Max) at base speed: no upgrades, crew, pets,
    /// proficiency or boosts, starting from nothing, with every material gathered and made by you. Combat counts the fighting alone;
    /// Archery and Sorcery also with the making of their own ammo, once the skill tree's side node saves some.
    /// Farming and Husbandry: chores alone are under the top, chores with every plot or pen full over the bottom.
    /// </summary>
    static void HoursToNinetyNine()
    {
        bool print = Environment.GetEnvironmentVariable("LEMROV_XP_HOURS") == "1";
        Action<string, double, string> hours = (what, h, note) =>
        {
            if (print) Console.WriteLine(string.Format("  {0,-28} {1,5:0} h  {2}", what, h, note));
            Check(h >= GameRules.HoursTo99Min && h <= GameRules.HoursTo99Max, what + ": " + Math.Round(h) + " hours to 99 (want "
                + GameRules.HoursTo99Min + " to " + GameRules.HoursTo99Max + ")");
        };
        var items = ItemWork();
        foreach (var s in content.SkillList)
        {
            if (s.Kind == SkillKind.Combat || BestXp(s, 1, items) <= 0) continue; // combat below; Questing has no actions of its own
            var skill = s;
            double all = HoursTo99(l => BestXp(skill, l, items));
            hours(s.Id, all, string.Format("({0:0} h with the materials in the bank)", HoursTo99(l => BestXp(skill, l, null))));
            if (s.HasPlots || s.HasPens) hours(s.Id + (s.HasPens ? " with full, tended pens" : " with full plots"), HoursTo99(l => FullBedsXp(skill, l, BestXp(skill, l, items))), "");
        }
        foreach (var style in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic })
        {
            var at = new double[FightLevels.Length];
            for (int i = 0; i < at.Length; i++) at[i] = DamagePerHour(style, FightLevels[i], items);
            hours(style, HoursTo99(l => Between(at, l) * CombatFormulas.StyleXpPerDamage), "(fighting only)");
            if (style != SkillIds.Melee)
            {
                var ammo = new double[FightLevels.Length];
                for (int i = 0; i < ammo.Length; i++) ammo[i] = AmmoHours(style, FightLevels[i], items, true);
                hours(style + ", making its ammo", HoursTo99(l => Between(at, l) * CombatFormulas.StyleXpPerDamage / (1 + Between(ammo, l))), "(with the side node that saves ammo)");
            }
            hours("hitpoints, by " + style, HoursTo99(l => Between(at, l) * CombatFormulas.HitpointsXpPerDamage), "");
            hours("slayer, by " + style, HoursTo99(l => Between(at, l) * GameRules.SlayerXpPerHp), "(a poster always up)");
        }
    }
}
