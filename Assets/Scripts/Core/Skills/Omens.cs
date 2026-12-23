using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What an omen does when it comes true (<see cref="OmenDef.Kind"/>).</summary>
    public enum OmenKind
    {
        /// <summary>The next Farming harvest gives <see cref="OmenDef.Power"/> times its crop.</summary>
        Plenty,
        /// <summary>The next gem mined is <see cref="OmenDef.Power"/> gems.</summary>
        Vein,
        /// <summary>Your next thefts can't be caught.</summary>
        Unseen,
        /// <summary>Your next catches are <see cref="OmenDef.Power"/> times as likely to bring the beast's rare find.</summary>
        Beast,
        /// <summary>The next monster is a giant: <see cref="OmenDef.Health"/> times the health, <see cref="OmenDef.Power"/> times the loot.</summary>
        Giant,
        /// <summary>The next dungeon chest opens <see cref="OmenDef.Power"/> times.</summary>
        Star,
    }

    /// <summary>
    /// Divination: a prediction charged by reading it (<see cref="NodeDef.Omen"/>). Each reading uses energy; after
    /// <see cref="Readings"/> of them it waits, and comes true the next time you do the matching thing. Rules in Game.Omens.cs.
    /// </summary>
    public sealed class OmenDef
    {
        public OmenKind Kind;
        /// <summary>Readings that charge it.</summary>
        public int Readings;
        /// <summary>Times it helps once it has come true (50 thefts, 100 catches; 1 for most).</summary>
        public int Uses = 1;
        public double Power = 1;
        /// <summary>The giant's health, as a multiple of the monster's.</summary>
        public double Health = 1;
        /// <summary>What will happen: "Your next farm harvest gives double".</summary>
        public string Does;
        /// <summary>What it waits for: "your next harvest".</summary>
        public string Waits;
        /// <summary>What it helps, for its uses left: "thefts".</summary>
        public string UsesWord;
    }

    /// <summary>
    /// Divination: energy drawn from wisps, the surge (<see cref="Surge"/>) and the omens it charges. The skill's id and the
    /// rules that need no Game.
    /// </summary>
    public static class Omens
    {
        public const string SkillId = "divination";
        /// <summary>The page's heading for the omens; the wisps are filed by energy.</summary>
        public const string Group = "Omens";
        /// <summary>Omens that can wait at once, one of each.</summary>
        public const int MaxWaiting = 3;

        /// <summary>Every omen's node, in level order.</summary>
        public static List<NodeDef> All(GameContent c)
        {
            var list = new List<NodeDef>();
            var s = c.Skill(SkillId);
            if (s != null) foreach (var n in s.Nodes) if (n.Omen != null) list.Add(n);
            return list;
        }

        /// <summary>The omen's name without "Omen of" ("Plenty", "The Vein"; "Ill Omen" stays), for tight rows.</summary>
        public static string ShortName(NodeDef n)
        {
            const string of = "Omen of ";
            if (!n.Name.StartsWith(of, StringComparison.Ordinal)) return n.Name;
            string rest = n.Name.Substring(of.Length);
            return char.ToUpperInvariant(rest[0]) + rest.Substring(1);
        }

        /// <summary>Forget omens the content no longer has, and keep numbers in range.</summary>
        public static void Normalize(GameContent c, GameState s)
        {
            var skill = c.Skill(SkillId);
            Func<string, OmenDef> omen = id => { var n = skill == null ? null : skill.Node(id); return n == null ? null : n.Omen; };
            foreach (var id in new List<string>(s.OmenReadings.Keys))
            {
                var o = omen(id);
                if (o == null || s.OmenReadings[id] <= 0 || s.OmenLeft.ContainsKey(id)) s.OmenReadings.Remove(id);
                else s.OmenReadings[id] = Math.Min(s.OmenReadings[id], o.Readings - 1);
            }
            foreach (var id in new List<string>(s.OmenLeft.Keys))
            {
                var o = omen(id);
                if (o == null || s.OmenLeft[id] <= 0) s.OmenLeft.Remove(id);
                else s.OmenLeft[id] = Math.Min(s.OmenLeft[id], o.Uses);
            }
            s.OmensHeld.RemoveWhere(id => !s.OmenLeft.ContainsKey(id));
            if (Array.IndexOf(Surge.Order, s.SurgeEnergy) < 0) { s.SurgeEnergy = Surge.Order[0]; s.SurgeLeft = GameRules.SurgeSeconds; }
            if (!(s.SurgeLeft > 0 && s.SurgeLeft <= GameRules.SurgeSeconds)) s.SurgeLeft = GameRules.SurgeSeconds;
        }

        /// <summary>
        /// Whether you'd beat a giant of this monster with nobody watching: it hits no harder, but the fight is
        /// <paramref name="health"/> times as long, so either your HP takes it or your food does.
        /// </summary>
        public static bool WouldWin(GameContent c, GameState s, MonsterDef m, double health)
        {
            var lo = CombatLoadout.Of(c, s);
            if (CombatFormulas.ThreatOf(c, s, m, lo) == Threat.Deadly) return false;
            if (CombatFormulas.HpLostPerKill(c, s, m, lo) * health < s.PlayerHp * 0.5) return true;
            return CombatFormulas.KillsOnFood(c, s, m) >= health * 1.5;
        }
    }

    /// <summary>
    /// Divination's surge: one energy at a time gives more, then the next takes its turn (<see cref="GameRules.SurgeSeconds"/>
    /// each). Astral joins once you can draw it. It runs on game time (Game.TickSurge), so it is the same away as at home.
    /// </summary>
    public static class Surge
    {
        public const string Vital = "energy_vital", Ember = "energy_ember", Shade = "energy_shade", Astral = "energy_astral";
        public static readonly string[] Order = { Vital, Ember, Shade, Astral };

        /// <summary>The energy a wisp gives, or null (not a wisp).</summary>
        public static string EnergyOf(NodeDef n)
        {
            return n != null && n.SkillId == Omens.SkillId && n.QuestId == null && n.Omen == null && n.Outputs.Count > 0 ? n.Outputs[0].ItemId : null;
        }

        /// <summary>The lowest level a wisp of this energy can be drawn at.</summary>
        public static int LevelOf(GameContent c, string energy)
        {
            int best = int.MaxValue;
            var s = c.Skill(Omens.SkillId);
            if (s != null) foreach (var n in s.Nodes) if (EnergyOf(n) == energy) best = Math.Min(best, n.LevelRequired);
            return best;
        }

        /// <summary>Whether this energy takes a turn at your level (all but Astral do from the start).</summary>
        public static bool Joins(GameContent c, GameState s, string energy)
        {
            return energy != Astral || s.Level(Omens.SkillId) >= LevelOf(c, Astral);
        }

        /// <summary>The energy that surges after this one.</summary>
        public static string Next(GameContent c, GameState s, string energy)
        {
            int at = Array.IndexOf(Order, energy);
            for (int i = 1; i <= Order.Length; i++)
            {
                string e = Order[(at + i) % Order.Length];
                if (Joins(c, s, e)) return e;
            }
            return Order[0];
        }

        /// <summary>Whether an item is one of the four energies.</summary>
        public static bool IsEnergy(string itemId) { return Array.IndexOf(Order, itemId) >= 0; }
    }
}
