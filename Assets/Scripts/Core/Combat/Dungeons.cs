using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A place found through Cartography and cleared fight by fight: a run is <see cref="Fights"/> in order, then the boss
    /// (once your Slayer level lets you face it), then the chest. Runs repeat until you leave, offline too; leaving or being
    /// knocked out ends the run with no chest. Its monsters live nowhere else. Rules in <c>Game.Dungeons.cs</c>.
    /// </summary>
    public sealed class DungeonDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public string Flavour { get; set; }
        /// <summary>The point of interest (<see cref="PoiDef"/>) that opens it once explored.</summary>
        public string PoiId { get; set; }
        /// <summary>The armour tier it suggests, a label only (<see cref="ArmourTiers"/>).</summary>
        public int ArmourTier { get; set; }
        /// <summary>The ordinary fights of a run, in order (monster ids, repeated).</summary>
        public readonly List<string> Fights = new List<string>();
        /// <summary>The last fight, and the Slayer level it takes. Below it the run ends at <see cref="Fights"/>' last one, with
        /// the <see cref="SmallChest"/>.</summary>
        public string BossId { get; set; }
        public int BossSlayerLevel { get; set; }
        /// <summary>What the chest holds after the boss, and without it.</summary>
        public readonly List<Drop> Chest = new List<Drop>();
        public readonly List<Drop> SmallChest = new List<Drop>();
        /// <summary>Runs a Slayer task here asks for, give or take <see cref="GameRules.SlayerAmountSpread"/>.</summary>
        public int TaskRuns { get; set; }

        /// <summary>Its monsters, each once: the fights' in order of appearance, then the boss.</summary>
        public List<string> MonsterIds
        {
            get
            {
                var ids = new List<string>();
                foreach (var id in Fights) if (!ids.Contains(id)) ids.Add(id);
                if (BossId != null && !ids.Contains(BossId)) ids.Add(BossId);
                return ids;
            }
        }

        /// <summary>The monster of a fight (0 = the first; below it too); the one after the last ordinary fight is the boss.</summary>
        public string MonsterAt(int fight) { return fight < Fights.Count ? Fights[Math.Max(0, fight)] : BossId; }
    }

    /// <summary>What a finished run gave (<see cref="Game.DungeonCleared"/>).</summary>
    public sealed class DungeonRun
    {
        public DungeonDef Dungeon;
        /// <summary>The boss fell (the full chest); false for a run that ended before it.</summary>
        public bool Boss;
        public readonly List<ItemStack> Loot = new List<ItemStack>();
    }

    /// <summary>Dungeon rules that need no Game.</summary>
    public static class Dungeons
    {
        public static bool IsOpen(GameState s, DungeonDef d) { return d != null && s.PoisExplored.Contains(d.PoiId); }

        /// <summary>Null when it can be entered, else why not ("Troll Cave is locked: explore it on the Cartography map").</summary>
        public static string Locked(GameState s, DungeonDef d)
        {
            return IsOpen(s, d) ? null : d.Name + " is locked: explore it on the Cartography map";
        }

        /// <summary>Your Slayer level lets you face the boss.</summary>
        public static bool BossOpen(GameState s, DungeonDef d) { return d.BossId != null && s.Level(SkillIds.Slayer) >= d.BossSlayerLevel; }

        /// <summary>Fights in a run at your Slayer level.</summary>
        public static int FightsInRun(GameState s, DungeonDef d) { return d.Fights.Count + (BossOpen(s, d) ? 1 : 0); }

        /// <summary>The chest at the end of a run at your Slayer level.</summary>
        public static List<Drop> ChestFor(GameState s, DungeonDef d) { return BossOpen(s, d) ? d.Chest : d.SmallChest; }

        /// <summary>The monsters you meet in a run at your Slayer level, each once.</summary>
        static bool Meets(GameState s, DungeonDef d, string monsterId) { return monsterId != d.BossId || BossOpen(s, d); }

        /// <summary>Average seconds a run takes at your current stats.</summary>
        public static double RunSeconds(GameContent c, GameState s, DungeonDef d)
        {
            var lo = CombatLoadout.Of(c, s);
            double t = 0;
            foreach (var id in d.MonsterIds)
            {
                if (!Meets(s, d, id)) continue;
                int n = id == d.BossId ? 1 : 0;
                foreach (var f in d.Fights) if (f == id) n++;
                t += n * CombatFormulas.SecondsPerKill(c, s, c.Monster(id), lo);
            }
            return t;
        }

        /// <summary>The worst of the fights you meet there at your current stats.</summary>
        public static Threat ThreatOf(GameContent c, GameState s, DungeonDef d)
        {
            var worst = Threat.Trivial;
            var lo = CombatLoadout.Of(c, s);
            foreach (var id in d.MonsterIds)
            {
                if (!Meets(s, d, id)) continue;
                var t = CombatFormulas.ThreatOf(c, s, c.Monster(id), lo);
                if (t > worst) worst = t;
            }
            return worst;
        }

        /// <summary>The toughest ordinary fight's combat level (what its Slayer posters go by).</summary>
        public static int CombatLevel(GameContent c, DungeonDef d)
        {
            int best = 1;
            foreach (var id in d.Fights) best = Math.Max(best, c.Monster(id).CombatLevel);
            return best;
        }

        /// <summary>Everything a run can give at your Slayer level, one entry per item: its fights' drops and the chest
        /// (the queue's goals count these).</summary>
        public static List<Drop> RunDrops(GameContent c, GameState s, DungeonDef d)
        {
            var all = new List<Drop>();
            for (int i = 0; i < FightsInRun(s, d); i++) all.AddRange(Drop.Listed(c.Monster(d.MonsterAt(i)).Drops));
            all.AddRange(Drop.Listed(ChestFor(s, d)));
            var merged = new List<Drop>();
            foreach (var one in all)
            {
                if (merged.Exists(m => m.ItemId == one.ItemId)) continue;
                double none = 1, mean = 0;
                int min = int.MaxValue;
                foreach (var o in all)
                {
                    if (o.ItemId != one.ItemId) continue;
                    double p = Math.Min(1, o.Chance);
                    none *= 1 - p;
                    mean += p * (o.Min + o.Max) / 2.0;
                    min = Math.Min(min, o.Min);
                }
                double chance = 1 - none;
                merged.Add(new Drop(one.ItemId, min, Math.Max(min, (int)Math.Round(2 * mean / chance) - min), chance));
            }
            return merged;
        }
    }
}
